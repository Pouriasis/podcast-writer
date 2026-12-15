#!/usr/bin/env python3
"""Shared counting for podcast-writer, so every agent gets the same numbers.

  python textstats.py runtime 03-script.md [--wpm 120] [--music 60]
      Spoken words and runtime per script section, then totals.
  python textstats.py chars 07-social.md
      Characters of every fenced post (``` blocks) in a file, with X's weighted count.
  python textstats.py chars --text "a post to check"

Counting rules (also in references/formats.md and deliverables.md):
  * Spoken words: only what the host says. Cues ([MUSIC: …]), speaker labels, hidden tags
    (<!-- F3 -->), timing marks, delivery notes ((beat)), headings and working notes don't count.
    A half-space (ZWNJ) joins a word: «می‌خوایم» is one word.
  * Runtime = spoken words / wpm + music. Default wpm: 120 Persian, 140 English.
  * Characters: Unicode code points, spaces, ZWNJ and emoji included.
  * X (Twitter) weighting: most Latin, Persian and Arabic letters weigh 1; emoji and CJK weigh 2;
    every URL or [LINK] placeholder counts as 23.
Standard library only.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_doc as ed  # noqa: E402  (shares the script parser with the exporter)

FA = re.compile(r"[؀-ۿ]")
URL = re.compile(r"https?://\S+|\[LINK\]")
FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def words(text):
    text = re.sub(r"\([^()]{1,30}\)", " ", text)          # delivery cues inside lines
    text = re.sub(r"\[[^\]]*\]", " ", text)                # inline [VERIFY …] etc.
    return [w for w in re.split(r"[\s‏‎]+", text) if re.search(r"[\w؀-ۿ]", w)]


def mmss(sec):
    sec = int(round(sec))
    return f"{sec // 60}:{sec % 60:02d}"


def runtime(path, wpm, music, drop):
    md = Path(path).read_text(encoding="utf-8")
    blocks = ed.parse(md, drop)
    lang_fa = bool(FA.search(md))
    wpm = wpm or (120 if lang_fa else 140)
    rows, cur = [], None
    for b in blocks:
        if b[0] == "section":
            cur = [b[1], 0]
            rows.append(cur)
        elif b[0] == "speech":
            if cur is None:
                cur = ["(before first section)", 0]
                rows.append(cur)
            cur[1] += len(words(ed.tokens_text(b[2])))
    total = sum(r[1] for r in rows)
    width = max([len(r[0]) for r in rows] + [7])
    print(f"{'section'.ljust(width)}  words  time   running")
    run = 0
    for name, n in rows:
        run += n / wpm * 60
        print(f"{name.ljust(width)}  {n:5d}  {mmss(n / wpm * 60):>5}  {mmss(run):>6}")
    spoken = total / wpm * 60
    print(f"\nspoken words: {total}  at {wpm} wpm = {mmss(spoken)}")
    print(f"with music/pauses (+{music}s): {mmss(spoken + music)}")


def x_weight(text):
    n = 0
    stripped = URL.sub("", text)
    n += 23 * len(URL.findall(text))
    for ch in stripped:
        cp = ord(ch)
        light = cp <= 0x10FF or 0x2000 <= cp <= 0x200D or 0x2010 <= cp <= 0x201F or 0x2032 <= cp <= 0x2037
        n += 1 if light else 2
    return n


def chars_report(label, text):
    hashtags = len(re.findall(r"(?:^|\s)#[\w؀-ۿ_]+", text))
    first = text.strip().splitlines()[0] if text.strip() else ""
    print(f"{label}\n  chars {len(text)} | first line {len(first)} | X weighted {x_weight(text)} | "
          f"words {len(words(text))} | hashtags {hashtags}")


def chars(path, text):
    if text is not None:
        chars_report("text", text)
        return
    label, i = "", 0
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    while i < len(lines):
        ln = lines[i]
        h = re.match(r"^#{2,4}\s+(.*)", ln)
        if h:
            label = h.group(1).strip()
        b = re.match(r"^\*\*(.{1,40}?)\*\*\s*$", ln.strip())
        if b:
            label = label.split(" · ")[0] + " · " + b.group(1)
        if ln.strip().startswith("```"):
            buf, i = [], i + 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            chars_report(label or "(post)", "\n".join(buf))
        i += 1


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("runtime", help="spoken words and runtime of a script")
    r.add_argument("file")
    r.add_argument("--wpm", type=int, help="words per minute (default 120 Persian, 140 English)")
    r.add_argument("--music", type=int, default=60, help="seconds of music and pauses to add (default 60)")
    r.add_argument("--drop-section", action="append", default=["Writer's notes"])
    c = sub.add_parser("chars", help="character counts of fenced posts, or of --text")
    c.add_argument("file", nargs="?")
    c.add_argument("--text")
    a = ap.parse_args()
    if a.cmd == "runtime":
        runtime(a.file, a.wpm, a.music, a.drop_section)
    else:
        if not a.file and a.text is None:
            ap.error("chars needs a file or --text")
        chars(a.file, a.text)


if __name__ == "__main__":
    main()
