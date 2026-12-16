#!/usr/bin/env python3
"""Subtitles and transcripts for podcast-writer: normalize, find a quote's time, build chapters.

  python subtitles.py normalize INPUT.(srt|vtt|txt) --out transcript.md [--gap 5] [--max-turn 90]
      Merge subtitle cues into speaker turns, one paragraph each, starting with [hh:mm:ss].
      Speakers come from "Name: " prefixes, VTT <v Name> tags or ">>" turn marks; a cue without
      a name continues the current speaker. A new paragraph starts on a speaker change, a silence
      of --gap seconds or more, or after --max-turn seconds. Handles UTF-8 BOM and CRLF.
      Text input: lines starting with a time ([00:01:02], 00:01:02, (1:02), 1:02 -) begin a cue.
  python subtitles.py find TRANSCRIPT --quote "..." [--json] [--min-score 0.75]
      Locate a quote (fuzzy: ignores spaces, half-spaces, punctuation, case, Arabic diacritics,
      ي/ك vs ی/ک, Persian vs Latin digits). Prints start and end time. With SRT/VTT input the
      times are cue boundaries ("cue"); in a normalized transcript.md they are interpolated
      inside the paragraph ("estimated"). Exit 1 when not found.
  python subtitles.py chapters [TRANSCRIPT] --at "0:00=Intro" --at "2:30=Topic" ... [--json]
      YouTube chapters: Latin digits, first at 0:00, at least 3, each at least 10 s, in order.
      With a transcript, the last chapter must start 10 s before its end. Exit 1 when invalid.
Exit codes: 0 ok, 1 problem (not found / invalid chapters), 2 usage error. Standard library only.
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path

TIME_ARROW = re.compile(
    r"^\s*((?:\d+:)?\d{1,2}:\d{2}(?:[.,]\d{1,3})?)\s*-->\s*((?:\d+:)?\d{1,2}:\d{2}(?:[.,]\d{1,3})?)")
TXT_TIME = re.compile(r"^\s*[\[(]?((?:\d+:)?\d{1,2}:\d{2}(?:[.,]\d{1,3})?)[\])]?\s*(?:[-–—|]\s*)?(.*)$")
SPEAKER = re.compile(r"^\s*(?:-\s*)?([^\s:\[\]()<>]{1,24}(?: [^\s:\[\]()<>]{1,24}){0,2})\s*:\s+(.*)$")
VOICE = re.compile(r"<v(?:\.[^ >]*)?\s+([^>]+)>")
TAG = re.compile(r"<[^>]+>")
MD_TURN = re.compile(r"^\[(\d+:\d{2}:\d{2}(?:\.\d+)?)\]\s*(?:\*\*)?(?:([^:*\]]{1,40}?)(?:\*\*)?:\s+)?(.*)$")
FA2LAT = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
NOT_SPEAKERS = {"http", "https", "note", "music", "sfx", "www"}


# ---------------------------------------------------------------- time helpers

def parse_time(s):
    s = s.strip().translate(FA2LAT).replace(",", ".")
    parts = s.split(":")
    if not 2 <= len(parts) <= 3 or not all(re.fullmatch(r"\d+(\.\d+)?", p) for p in parts):
        raise ValueError(f"bad time: {s!r}")
    sec = 0.0
    for p in parts:
        sec = sec * 60 + float(p)
    return sec


def hms(sec):
    sec = int(sec + 1e-6)
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def yt(sec):
    """YouTube chapter time: m:ss, or h:mm:ss from one hour."""
    sec = int(sec + 1e-6)
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def read_text(path):
    data = Path(path).read_bytes()
    text = data.decode("utf-8-sig", errors="replace")
    return text.replace("\r\n", "\n").replace("\r", "\n")


# ---------------------------------------------------------------- parsing

def parse_cues(text, kind):
    """Return a list of cues: dict(start, end, text)."""
    cues = []
    if kind in ("srt", "vtt"):
        blocks = re.split(r"\n\s*\n", text.strip())
        for block in blocks:
            lines = [ln for ln in block.split("\n")]
            idx = next((i for i, ln in enumerate(lines) if TIME_ARROW.match(ln)), None)
            if idx is None:
                continue  # WEBVTT header, NOTE, STYLE, numbering only
            m = TIME_ARROW.match(lines[idx])
            body = " ".join(ln.strip() for ln in lines[idx + 1:] if ln.strip())
            cues.append({"start": parse_time(m.group(1)), "end": parse_time(m.group(2)), "text": body})
    else:
        for ln in text.split("\n"):
            if not ln.strip():
                continue
            m = TXT_TIME.match(ln)
            if m:
                try:
                    t = parse_time(m.group(1))
                except ValueError:
                    t = None
                if t is not None:
                    cues.append({"start": t, "end": None, "text": m.group(2).strip()})
                    continue
            if cues:
                cues[-1]["text"] += " " + ln.strip()
            else:
                cues.append({"start": 0.0, "end": None, "text": ln.strip()})
        for a, b in zip(cues, cues[1:]):
            a["end"] = b["start"]
        if cues and cues[-1]["end"] is None:
            cues[-1]["end"] = cues[-1]["start"] + max(2.0, len(cues[-1]["text"]) / 15)
    return cues


def split_speaker(text):
    v = VOICE.search(text)
    if v:
        return v.group(1).strip(), TAG.sub("", text).strip()
    text = TAG.sub("", text).strip()
    if text.startswith(">>"):
        rest = text.lstrip("> ").strip()
        m = SPEAKER.match(rest)
        if m and m.group(1).lower() not in NOT_SPEAKERS:
            return m.group(1), m.group(2)
        return ">>", rest
    m = SPEAKER.match(text)
    if m and m.group(1).lower() not in NOT_SPEAKERS and not re.fullmatch(r"[\d:.]+", m.group(1)):
        return m.group(1), m.group(2)
    return None, text


def detect_kind(path, text):
    ext = Path(path).suffix.lower()
    if ext in (".srt", ".vtt"):
        return ext[1:]
    if text.lstrip().startswith("WEBVTT"):
        return "vtt"
    if TIME_ARROW.search(text if "-->" in text else ""):
        return "srt"
    return "txt"


def load_cues(path):
    text = read_text(path)
    return parse_cues(text, detect_kind(path, text))


def turns_from_cues(cues, gap=5.0, max_turn=90.0):
    turns, speaker = [], None
    for c in cues:
        who, body = split_speaker(c["text"])
        if not body:
            continue
        if who == ">>":  # speaker change, name unknown
            new_speaker, speaker = True, None
        else:
            new_speaker = who is not None and who != speaker
            if who is not None:
                speaker = who
        cur = turns[-1] if turns else None
        if (cur is None or new_speaker or c["start"] - cur["end"] >= gap
                or c["start"] - cur["start"] >= max_turn):
            turns.append({"start": c["start"], "end": c["end"], "speaker": speaker, "text": body})
        else:
            cur["text"] += " " + body
            cur["end"] = max(cur["end"], c["end"])
    return turns


def normalize(path, gap=5.0, max_turn=90.0):
    turns = turns_from_cues(load_cues(path), gap, max_turn)
    out = ["# Transcript", "",
           f"<!-- normalized by subtitles.py from {Path(path).name}; one paragraph per turn, "
           f"[hh:mm:ss] = start time -->", ""]
    for t in turns:
        who = f"{t['speaker']}: " if t["speaker"] else ""
        body = re.sub(r"\s+", " ", t["text"]).strip()
        out.append(f"[{hms(t['start'])}] {who}{body}")
        out.append("")
    if turns:
        out.append(f"<!-- end {hms(turns[-1]['end'] + 0.999)} -->")
    return "\n".join(out) + "\n", turns


def load_transcript_segments(path):
    """Segments (start, end, text, exact) from SRT/VTT/txt or a normalized transcript.md."""
    text = read_text(path)
    if Path(path).suffix.lower() == ".md" or re.search(r"^\[\d+:\d{2}:\d{2}\]", text, re.M):
        segs = []
        end_m = re.search(r"<!--\s*end\s+(\d+:\d{2}:\d{2})\s*-->", text)
        for ln in text.split("\n"):
            m = MD_TURN.match(ln.strip())
            if m:
                segs.append({"start": parse_time(m.group(1)), "end": None, "text": m.group(3)})
            elif segs and ln.strip() and not ln.strip().startswith(("<!--", "#")):
                segs[-1]["text"] += " " + ln.strip()
        for a, b in zip(segs, segs[1:]):
            # a turn ends at the next one, or earlier after a long silence (about 10 characters a second)
            a["end"] = min(b["start"], a["start"] + max(3.0, len(a["text"]) / 10))
        if segs:
            last = segs[-1]
            last["end"] = parse_time(end_m.group(1)) if end_m else last["start"] + max(2.0, len(last["text"]) / 15)
        return segs, False
    cues = load_cues(path)
    for c in cues:
        c["text"] = split_speaker(c["text"])[1]
    return cues, detect_kind(path, text) != "txt"


# ---------------------------------------------------------------- find

DIACRITICS = re.compile(r"[\u064B-\u065F\u0670\u0640\u06D6-\u06ED]")


def norm_char(ch):
    ch = ch.translate(FA2LAT)
    ch = {"ي": "ی", "ى": "ی", "ك": "ک", "ة": "ه", "أ": "ا", "إ": "ا", "ۀ": "ه", "ؤ": "و"}.get(ch, ch)
    return ch.casefold()


def normalized_with_map(segments):
    """Concatenate segment texts keeping only letters/digits; return (string, [(seg, frac)])."""
    chars, where = [], []
    for si, seg in enumerate(segments):
        t = seg["text"]
        n = max(1, len(t))
        for i, ch in enumerate(t):
            if DIACRITICS.match(ch) or not (ch.isalnum()):
                continue
            for c in norm_char(ch):
                chars.append(c)
                where.append((si, i / n, (i + 1) / n))
    return "".join(chars), where


def norm_query(q):
    return "".join(norm_char(ch) for ch in q if ch.isalnum() and not DIACRITICS.match(ch))


def find(segments, quote, min_score=0.75):
    hay, where = normalized_with_map(segments)
    needle = norm_query(quote)
    if not needle or not hay:
        return None
    pos, score, length = hay.find(needle), 1.0, len(needle)
    if pos < 0:
        k = max(4, min(10, len(needle) // 4))
        cands = set()
        for off in range(0, max(1, len(needle) - k + 1), max(1, k // 2)):
            gram = needle[off:off + k]
            start = hay.find(gram)
            while start >= 0 and len(cands) < 2000:
                cands.add(max(0, start - off))
                start = hay.find(gram, start + 1)
        best = (0.0, -1, 0)
        for c in cands:
            for L in {len(needle), int(len(needle) * 0.9), int(len(needle) * 1.1)}:
                window = hay[c:c + L]
                r = difflib.SequenceMatcher(None, needle, window, autojunk=False).ratio()
                if r > best[0]:
                    best = (r, c, L)
        score, pos, length = best
        if score < min_score or pos < 0:
            return None
    a_seg, a_frac, _ = where[pos]
    b_seg, _, b_frac = where[min(pos + length, len(where)) - 1]
    sa, sb = segments[a_seg], segments[b_seg]
    return {
        "start": sa["start"] + (sa["end"] - sa["start"]) * a_frac,
        "end": sb["start"] + (sb["end"] - sb["start"]) * b_frac,
        "cue_start": sa["start"], "cue_end": sb["end"], "score": round(score, 3),
        "text": " … ".join(s["text"] for s in segments[a_seg:b_seg + 1])[:300],
    }


# ---------------------------------------------------------------- chapters

def build_chapters(at, total=None):
    chapters, errors = [], []
    for item in at:
        m = re.match(r"^\s*([0-9۰-۹:.,]+)\s*(?:=|\s)\s*(.+)$", item)
        if not m:
            errors.append(f"cannot read {item!r}: use \"m:ss=Title\"")
            continue
        try:
            chapters.append((parse_time(m.group(1)), m.group(2).strip()))
        except ValueError as e:
            errors.append(str(e))
    if not chapters:
        return [], errors or ["no chapters given"]
    if chapters[0][0] != 0:
        errors.append(f"the first chapter must start at 0:00 (it starts at {yt(chapters[0][0])})")
    if len(chapters) < 3:
        errors.append(f"YouTube needs at least 3 chapters ({len(chapters)} given)")
    for (t1, n1), (t2, _) in zip(chapters, chapters[1:]):
        if t2 <= t1:
            errors.append(f"chapters out of order: {yt(t2)} comes after {yt(t1)}")
        elif t2 - t1 < 10:
            errors.append(f"chapter \"{n1}\" ({yt(t1)}) is shorter than 10 s")
    if total is not None:
        if chapters[-1][0] >= total:
            errors.append(f"chapter at {yt(chapters[-1][0])} starts after the end ({yt(total)})")
        elif total - chapters[-1][0] < 10:
            errors.append(f"last chapter \"{chapters[-1][1]}\" is shorter than 10 s")
    return [(yt(t), name) for t, name in chapters], errors


# ---------------------------------------------------------------- CLI

def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("normalize", help="SRT/VTT/timestamped text -> transcript.md")
    n.add_argument("input")
    n.add_argument("--out", help="output file (default: print)")
    n.add_argument("--gap", type=float, default=5.0)
    n.add_argument("--max-turn", type=float, default=90.0)
    f = sub.add_parser("find", help="find a quote's start and end time")
    f.add_argument("transcript")
    f.add_argument("--quote", required=True)
    f.add_argument("--min-score", type=float, default=0.75)
    f.add_argument("--json", action="store_true")
    c = sub.add_parser("chapters", help="build and validate YouTube chapters")
    c.add_argument("transcript", nargs="?")
    c.add_argument("--at", action="append", required=True, metavar="TIME=TITLE")
    c.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    for p in [getattr(a, "input", None), getattr(a, "transcript", None)]:
        if p and not Path(p).is_file():
            print(f"error: no such file: {p}", file=sys.stderr)
            return 2

    if a.cmd == "normalize":
        md, turns = normalize(a.input, a.gap, a.max_turn)
        if a.out:
            Path(a.out).write_text(md, encoding="utf-8")
            print(f"{len(turns)} turn(s) -> {a.out}")
        else:
            print(md, end="")
        return 0

    if a.cmd == "find":
        segs, exact = load_transcript_segments(a.transcript)
        hit = find(segs, a.quote, a.min_score)
        if a.json:
            out = {"found": bool(hit)}
            if hit:
                out.update({"start": hms(hit["start"]), "end": hms(hit["end"] + 0.999),
                            "start_seconds": round(hit["start"], 2), "end_seconds": round(hit["end"], 2),
                            "precision": "cue" if exact else "estimated", "score": hit["score"],
                            "context": hit["text"]})
            print(json.dumps(out, ensure_ascii=False, indent=2))
        elif hit:
            if exact:
                print(f"start {hms(hit['cue_start'])}  end {hms(hit['cue_end'] + 0.999)}  (cue bounds, "
                      f"match {hit['score']:.0%})")
            else:
                print(f"start {hms(hit['start'])}  end {hms(hit['end'] + 0.999)}  (estimated inside the "
                      f"paragraph, match {hit['score']:.0%}; check against the audio)")
            print(f"context: {hit['text']}")
        else:
            print("not found")
        return 0 if hit else 1

    total = None
    if a.transcript:
        segs, _ = load_transcript_segments(a.transcript)
        total = segs[-1]["end"] if segs else None
    chapters, errors = build_chapters(a.at, total)
    if a.json:
        print(json.dumps({"chapters": [{"time": t, "title": n} for t, n in chapters], "errors": errors},
                         ensure_ascii=False, indent=2))
    else:
        for t, name in chapters:
            print(f"{t} {name}")
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
