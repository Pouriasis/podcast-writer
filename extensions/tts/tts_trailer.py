#!/usr/bin/env python3
"""Voice the trailer's new narration with a text-to-speech API.

Reads 06-trailer.md (written by the trailer-writer), takes the lines marked
`(new VO)` (or, with --whole, every spoken line including [CLIP] text as a
scratch read), sends each to a TTS provider and writes one mp3 per line plus a
cue sheet (cues.csv and cues.md) for the editor.

Provider, chosen by environment variable (or --provider):
  OPENAI_API_KEY      -> OpenAI  POST https://api.openai.com/v1/audio/speech
  ELEVENLABS_API_KEY  -> ElevenLabs POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}
                         (voice id from --voice or ELEVENLABS_VOICE_ID)

  py tts_trailer.py episodes/2026-12-15-topic/06-trailer.md --dry-run
  py tts_trailer.py 06-trailer.md --section "Episode trailer" --voice coral --yes

These are PAID API calls. Nothing is sent without --yes; --dry-run prints
exactly what would be sent (API keys are never printed or logged). Only use
voices you have the rights to, and label the result as an AI voice.
Exit codes: 0 ok, 1 problem (no key, API error, nothing to voice), 2 usage error.
"""
import argparse
import csv
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OPENAI_URL = "https://api.openai.com/v1/audio/speech"
ELEVEN_URL = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
DEFAULTS = {
    "openai": {"model": "gpt-4o-mini-tts", "voice": "coral"},
    "elevenlabs": {"model": "eleven_multilingual_v2", "voice": None},
}
MAX_CHARS = {"openai": 4096, "elevenlabs": 5000}

HEADING = re.compile(r"^#{2,4}\s+(.+?)\s*$")
ROW = re.compile(r"^\|(.+)\|\s*$")
SEP = re.compile(r"^\|?\s*:?-{2,}")
QUOTED = re.compile(r"«([^»]+)»|“([^”]+)”|\"([^\"]+)\"")
CUE = re.compile(r"\[(?:MUSIC|SFX|SOUND|CLIP|PAUSE|BEAT|SILENCE|AMBIENCE|FX)[^\]]*\]", re.I)
TIME = re.compile(r"\d{1,2}:\d{2}(?:\s*[–-]\s*\d{1,2}:\d{2})?")


def parse_trailer(text, whole=False, section=None):
    """Return a list of cue dicts from the tables in 06-trailer.md."""
    cues, heading = [], ""
    for raw in text.splitlines():
        line = raw.strip()
        h = HEADING.match(line)
        if h:
            heading = h.group(1)
            continue
        if section and section.lower() not in heading.lower():
            continue
        m = ROW.match(line)
        if not m or SEP.match(line):
            continue
        cells = [c.strip() for c in m.group(1).split("|")]
        if len(cells) < 2 or not TIME.search(cells[0]):
            continue
        time, audio = cells[0], cells[1]
        notes = cells[2] if len(cells) > 2 else ""
        is_vo = "(new vo)" in audio.lower()
        is_clip = "[clip" in audio.lower()
        if not is_vo and not (whole and is_clip):
            continue
        spoken = extract_spoken(audio)
        if not spoken:
            continue
        speaker = extract_speaker(audio)
        cues.append({"section": heading, "time": time, "speaker": speaker, "text": spoken,
                     "kind": "new_vo" if is_vo else "clip_scratch", "notes": notes})
    return cues


def extract_spoken(audio):
    quoted = [next(g for g in m.groups() if g) for m in QUOTED.finditer(audio)]
    if quoted:
        return " ".join(q.strip() for q in quoted)
    rest = CUE.sub("", audio).replace("(new VO)", "").replace("(new vo)", "")
    if ":" in rest:
        rest = rest.split(":", 1)[1]
    rest = rest.strip(" -–—")
    return rest if re.search(r"\w", rest) else ""


def extract_speaker(audio):
    rest = CUE.sub("", audio)
    rest = re.sub(r"\(new vo\)", "", rest, flags=re.I).strip()
    if ":" in rest:
        name = rest.split(":", 1)[0].strip(" *")
        if 0 < len(name) <= 40 and not QUOTED.search(name):
            return name
    return ""


def pick_provider(requested, env):
    if requested != "auto":
        key = "OPENAI_API_KEY" if requested == "openai" else "ELEVENLABS_API_KEY"
        return requested if env.get(key) else None
    if env.get("OPENAI_API_KEY"):
        return "openai"
    if env.get("ELEVENLABS_API_KEY"):
        return "elevenlabs"
    return None


def build_request(provider, text, voice, model, instructions=None, speed=None):
    """Return (url, headers_without_auth, body_dict)."""
    if provider == "openai":
        body = {"model": model, "voice": voice, "input": text, "response_format": "mp3"}
        if instructions and not model.startswith("tts-1"):
            body["instructions"] = instructions
        if speed:
            body["speed"] = speed
        return OPENAI_URL, {"Content-Type": "application/json"}, body
    url = ELEVEN_URL.format(voice_id=urllib.parse.quote(voice or "", safe="")) + "?output_format=mp3_44100_128"
    body = {"text": text, "model_id": model}
    return url, {"Content-Type": "application/json", "Accept": "audio/mpeg"}, body


def auth_header(provider, env):
    if provider == "openai":
        return {"Authorization": "Bearer " + env["OPENAI_API_KEY"]}
    return {"xi-api-key": env["ELEVENLABS_API_KEY"]}


def send(url, headers, body, timeout=120):
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (s or "trailer")[:30]


def write_cue_sheet(out_dir, rows, provider, voice, model):
    with open(out_dir / "cues.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["file", "section", "time", "speaker", "kind", "text", "voice"])
        for r in rows:
            w.writerow([r["file"], r["section"], r["time"], r["speaker"], r["kind"], r["text"],
                        f"AI voice ({provider}, {voice}, {model})"])
    lines = ["# Trailer TTS cue sheet", "",
             f"AI voice: {provider}, voice `{voice}`, model `{model}`. Label this audio as AI-generated.", "",
             "| File | Section | Time | Speaker | Text |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['file']} | {r['section']} | {r['time']} | {r['speaker']} | {r['text']} |")
    (out_dir / "cues.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trailer", help="path to 06-trailer.md")
    ap.add_argument("--section", help="only tables under headings containing this text, e.g. 'Episode trailer'")
    ap.add_argument("--whole", action="store_true", help="also voice [CLIP] lines (scratch read for timing only)")
    ap.add_argument("--provider", choices=["auto", "openai", "elevenlabs"], default="auto")
    ap.add_argument("--voice", help="OpenAI voice name (default coral) or ElevenLabs voice id (or ELEVENLABS_VOICE_ID)")
    ap.add_argument("--model", help="model id (default gpt-4o-mini-tts / eleven_multilingual_v2)")
    ap.add_argument("--instructions", help="OpenAI only: delivery guidance, e.g. 'warm, calm, Persian'")
    ap.add_argument("--speed", type=float, help="OpenAI only: 0.25 to 4.0")
    ap.add_argument("--out-dir", help="output folder (default: tts/ next to the trailer file)")
    ap.add_argument("--dry-run", action="store_true", help="print what would be sent; send nothing")
    ap.add_argument("--yes", action="store_true", help="confirm the paid API calls")
    ap.add_argument("--json", action="store_true")
    return ap


def main(argv=None, env=None):
    env = dict(os.environ if env is None else env)
    ap = build_parser()
    args = ap.parse_args(argv)
    path = Path(args.trailer)
    if not path.is_file():
        print(f"error: file not found: {path}", file=sys.stderr)
        return 2
    if args.speed is not None and not 0.25 <= args.speed <= 4.0:
        ap.error("--speed must be between 0.25 and 4.0")

    cues = parse_trailer(path.read_text(encoding="utf-8"), whole=args.whole, section=args.section)
    if not cues:
        print("Nothing to voice: no '(new VO)' lines found" + (" in that section" if args.section else "")
              + ". Use --whole for a scratch read of every line.", file=sys.stderr)
        return 1

    provider = pick_provider(args.provider, env)
    shown = provider or (args.provider if args.provider != "auto" else "openai")
    model = args.model or DEFAULTS[shown]["model"]
    voice = args.voice or (env.get("ELEVENLABS_VOICE_ID") if shown == "elevenlabs" else None) or DEFAULTS[shown]["voice"]
    out_dir = Path(args.out_dir) if args.out_dir else path.parent / "tts"

    plan = []
    for i, c in enumerate(cues, 1):
        url, headers, body = build_request(shown, c["text"], voice, model, args.instructions, args.speed)
        too_long = len(c["text"]) > MAX_CHARS[shown]
        plan.append({**c, "file": f"{i:02d}-{slug(c['section'])}.mp3", "url": url,
                     "headers": {**headers, "auth": "<from env, not shown>"}, "body": body, "too_long": too_long})

    total_chars = sum(len(c["text"]) for c in cues)
    summary = {"provider": provider or f"none (set OPENAI_API_KEY or ELEVENLABS_API_KEY; preview uses {shown})",
               "model": model, "voice": voice, "lines": len(plan), "characters": total_chars,
               "out_dir": str(out_dir), "requests": plan}

    if args.dry_run or not args.yes:
        if args.json:
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        else:
            print(f"Provider: {summary['provider']}  model: {model}  voice: {voice}")
            print(f"{len(plan)} line(s), {total_chars} characters -> {out_dir}")
            for p in plan:
                flag = "  [TOO LONG]" if p["too_long"] else ""
                print(f"  {p['file']}  {p['time']}  {p['speaker']}: {p['text']}{flag}")
        if not args.dry_run:
            print("\nNot sent. These are paid API calls: re-run with --yes after the user confirms.", file=sys.stderr)
            return 1
        return 0

    if not provider:
        print("error: no API key. Set OPENAI_API_KEY or ELEVENLABS_API_KEY in your environment.", file=sys.stderr)
        return 1
    if provider == "elevenlabs" and not voice:
        print("error: ElevenLabs needs a voice id: --voice <id> or ELEVENLABS_VOICE_ID.", file=sys.stderr)
        return 2
    if any(p["too_long"] for p in plan):
        print(f"error: a line exceeds {MAX_CHARS[provider]} characters; split it.", file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    done = []
    for p in plan:
        headers = {k: v for k, v in p["headers"].items() if k != "auth"}
        headers.update(auth_header(provider, env))
        try:
            audio = send(p["url"], headers, p["body"])
        except urllib.error.HTTPError as e:
            detail = e.read()[:500].decode("utf-8", "replace")
            print(f"error: {provider} returned HTTP {e.code} for {p['file']}: {detail}", file=sys.stderr)
            return 1
        except urllib.error.URLError as e:
            print(f"error: could not reach {provider}: {e.reason}", file=sys.stderr)
            return 1
        (out_dir / p["file"]).write_bytes(audio)
        done.append(p)
        print(f"wrote {out_dir / p['file']}")
    write_cue_sheet(out_dir, done, provider, voice, model)
    print(f"wrote {out_dir / 'cues.csv'} and cues.md. Label this audio as an AI voice when you publish.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
