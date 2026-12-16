#!/usr/bin/env python3
"""Episode benchmarks for a show: spoken words, runtime and segments per episode.

  python benchmarks.py [PROJECT_DIR] [--wpm N] [--json]
      Reads PROJECT_DIR/episodes/*/03-script.md (default PROJECT_DIR: current folder) and prints one row
      per episode plus the median. Paste the medians into the Show Bible's "## Benchmarks".
  python benchmarks.py compare SCRIPT.md [--project DIR] [--wpm N] [--json]
      Compares one script with the median of the other episodes and flags any value more than 20%
      away (--tolerance). Exit 1 when something is flagged. With fewer than 2 other episodes it uses the
      Show Bible's "## Benchmarks" values (lines such as "- Typical runtime: 20 min",
      "- Spoken words: 2300", "- Segments: 5"), if there are any.

Counting is textstats.py's (spoken words only; runtime = words / wpm, without music). Segments = the
section headers of the script ([COLD OPEN], [INTRO], [SEGMENT 1: …], [OUTRO] …). Words per minute:
--wpm, else a number before "wpm" or "words per minute" in show-profile/voice.md, else 120 for
Persian and 140 for English. Exit codes: 0 ok, 1 flagged, 2 usage error. Standard library only.
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_doc as ed  # noqa: E402
import textstats as ts  # noqa: E402

FA_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")


def show_wpm(project):
    voice = Path(project) / "show-profile" / "voice.md"
    if voice.is_file():
        text = voice.read_text(encoding="utf-8-sig").translate(FA_DIGITS)
        m = re.search(r"(\d{2,3})\s*(?:wpm|words per minute|کلمه در دقیقه)", text, re.I)
        if m:
            return int(m.group(1))
    return None


def script_stats(path, wpm=None):
    md = Path(path).read_text(encoding="utf-8-sig")
    blocks = ed.parse(md, ["Writer's notes"])
    words = sum(len(ts.words(ed.tokens_text(b[2]))) for b in blocks if b[0] == "speech")
    segments = sum(1 for b in blocks if b[0] == "section")
    rate = wpm or (120 if ts.FA.search(md) else 140)
    return {"words": words, "segments": segments, "wpm": rate, "minutes": round(words / rate, 1)}


def find_project(start):
    p = Path(start).resolve()
    for d in [p] + list(p.parents):
        if (d / "episodes").is_dir() or (d / "show-bible.md").is_file():
            return d
    return Path(start).resolve()


def collect(project, wpm=None, exclude=None):
    rows = []
    wpm = wpm or show_wpm(project)
    for script in sorted(Path(project).glob("episodes/*/03-script.md")):
        if exclude and script.resolve() == Path(exclude).resolve():
            continue
        st = script_stats(script, wpm)
        st["episode"] = script.parent.name
        rows.append(st)
    return rows


def medians(rows):
    if not rows:
        return {}
    return {k: statistics.median(r[k] for r in rows) for k in ("words", "minutes", "segments")}


def bible_benchmarks(project):
    bible = Path(project) / "show-bible.md"
    if not bible.is_file():
        return {}
    text = bible.read_text(encoding="utf-8-sig").translate(FA_DIGITS)
    m = re.search(r"^##\s+Benchmarks\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if not m:
        return {}
    sec, out = m.group(1), {}
    for key, rx in (("minutes", r"runtime[^0-9\n]*?([\d.]+)"), ("words", r"words[^0-9\n]*?([\d,]+)"),
                    ("segments", r"segments[^0-9\n]*?(\d+)")):
        mm = re.search(rx, sec, re.I)
        if mm:
            out[key] = float(mm.group(1).replace(",", ""))
    return out


def compare(stats, base, tolerance=0.2):
    flags = []
    for key, ref in base.items():
        if not ref:
            continue
        dev = (stats[key] - ref) / ref
        if abs(dev) > tolerance:
            flags.append({"metric": key, "value": stats[key], "benchmark": ref, "deviation": round(dev, 3)})
    return flags


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    if argv and argv[0] == "compare":
        ap.add_argument("cmd")
        ap.add_argument("script")
        ap.add_argument("--project")
        ap.add_argument("--tolerance", type=float, default=0.2)
    else:
        ap.add_argument("project", nargs="?", default=".")
    ap.add_argument("--wpm", type=int)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    if not argv or argv[0] != "compare":
        if not Path(a.project).is_dir():
            print(f"error: no such folder: {a.project}", file=sys.stderr)
            return 2
        rows = collect(a.project, a.wpm)
        med = medians(rows)
        if a.json:
            print(json.dumps({"episodes": rows, "median": med}, ensure_ascii=False, indent=2))
            return 0
        if not rows:
            print("no episodes/*/03-script.md found")
            return 0
        width = max(len(r["episode"]) for r in rows + [{"episode": "episode"}])
        print(f"{'episode'.ljust(width)}  words  minutes  segments")
        for r in rows:
            print(f"{r['episode'].ljust(width)}  {r['words']:5d}  {r['minutes']:7.1f}  {r['segments']:8d}")
        print(f"{'median'.ljust(width)}  {med['words']:5.0f}  {med['minutes']:7.1f}  {med['segments']:8.1f}")
        return 0

    if not Path(a.script).is_file():
        print(f"error: no such file: {a.script}", file=sys.stderr)
        return 2
    project = Path(a.project) if a.project else find_project(Path(a.script).resolve().parent)
    wpm = a.wpm or show_wpm(project)
    stats = script_stats(a.script, wpm)
    rows = collect(project, wpm, exclude=a.script)
    if len(rows) >= 2:
        base, source = medians(rows), f"median of {len(rows)} episodes"
    else:
        base, source = bible_benchmarks(project), "Show Bible benchmarks"
    if not base:
        msg = "not enough episodes to compare (need 2 others, or a Show Bible '## Benchmarks' section)"
        print(json.dumps({"script": stats, "flags": [], "note": msg}) if a.json else msg)
        return 0
    flags = compare(stats, base, a.tolerance)
    if a.json:
        print(json.dumps({"script": stats, "benchmark": base, "source": source, "flags": flags},
                         ensure_ascii=False, indent=2))
    else:
        print(f"script: {stats['words']} words, {stats['minutes']} min at {stats['wpm']} wpm, "
              f"{stats['segments']} segments")
        print(f"benchmark ({source}): " + ", ".join(f"{k} {v:g}" for k, v in base.items()))
        for f in flags:
            print(f"FLAG {f['metric']}: {f['value']:g} vs {f['benchmark']:g} ({f['deviation']:+.0%})")
        if not flags:
            print(f"within ±{a.tolerance:.0%} of the benchmark")
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
