#!/usr/bin/env python3
"""Check the posts in 07-social.md against platform limits (references/deliverables.md).

  python social_limits.py 07-social.md [--json]

Every fenced block (```text … ```) is one piece. Its platform comes from the nearest label:
a bold label line just above the block («**Shorts title:**», «- **کپشن پست (اینستاگرام / تیک‌تاک):**»),
else the nearest ####, ### then ## heading. English and Persian platform names are recognised.
A label naming several platforms is checked against each. Pieces with no platform, stories and
video scripts are skipped (listed with --verbose).

Hard limits (exit 1 when over):
  X 280 weighted (textstats rules: links and [LINK] = 23, emoji 2) · Instagram caption 2,200 ·
  LinkedIn 3,000 · Telegram 4,096 · Threads 500 · Bluesky 300 · YouTube title 100 ·
  YouTube description 5,000 · YouTube Shorts title 100 · TikTok caption 2,200
Warnings (reported, exit 0): Instagram first line over 125 (cut at "more"), Instagram [LINK] or URL
(not clickable), carousel slide over ~120, YouTube community post over ~1,000, too many hashtags
(X 2, Instagram 8, LinkedIn 5, Threads/Bluesky 1, TikTok 5).
Exit codes: 0 within limits, 1 over a hard limit, 2 usage error. Standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textstats as ts  # noqa: E402

HASHTAG = re.compile(r"(?:^|\s)#[\w؀-ۿ‌_]+")

# name: (hard limit, counter, soft max hashtags)
PLATFORMS = {
    "x": (280, "x", 2),
    "instagram": (2200, "chars", 8),
    "carousel": (None, "chars", None),
    "linkedin": (3000, "chars", 5),
    "telegram": (4096, "chars", None),
    "threads": (500, "chars", 1),
    "bluesky": (300, "chars", 1),
    "youtube-title": (100, "chars", None),
    "youtube-description": (5000, "chars", None),
    "youtube-shorts-title": (100, "chars", None),
    "youtube-community": (None, "chars", None),
    "tiktok": (2200, "chars", 5),
}
LABELS = {
    "x": "X/Twitter", "instagram": "Instagram caption", "carousel": "Instagram carousel slide",
    "linkedin": "LinkedIn", "telegram": "Telegram", "threads": "Threads", "bluesky": "Bluesky",
    "youtube-title": "YouTube title", "youtube-description": "YouTube description",
    "youtube-shorts-title": "YouTube Shorts title", "youtube-community": "YouTube community post",
    "tiktok": "TikTok caption",
}

R = lambda p: re.compile(p, re.I)  # noqa: E731
P_SKIP = R(r"\bstor(y|ies)\b|استوری|\bscript\b|اسکریپت|فیلم‌?نامه")
P_TITLE = R(r"\btitle\b|عنوان|تیتر")
P_SHORTS = R(r"\bshorts\b|شورتس")
P_YOUTUBE = R(r"youtube|یوتیوب|یوتوب")
P_COMMUNITY = R(r"community|کامیونیتی|انجمن")
P_DESC = R(r"description|توضیحات")
P_CAROUSEL = R(r"carousel|کاروسل|\bslide\b|اسلاید")
P_CAPTION = R(r"caption|کپشن")
SIMPLE = [
    ("instagram", R(r"instagram|اینستاگرام|اینستا|\breels?\b|ریلز")),
    ("x", R(r"(?<![A-Za-z])X(?![A-Za-z])|twitter|توییتر|تویتر|ایکس")),
    ("threads", R(r"\bthreads\b|تردز|ثردز")),
    ("bluesky", R(r"bluesky|بلواسکای")),
    ("linkedin", R(r"linkedin|لینکدین|لینکداین")),
    ("telegram", R(r"telegram|تلگرام")),
    ("tiktok", R(r"tiktok|tik tok|تیک‌?تاک|تیک تاک")),
]


def platforms_in(label):
    """Platforms named in one label or heading; None when it names none; [] when it says skip."""
    if not label:
        return None
    if P_YOUTUBE.search(label) or P_SHORTS.search(label):
        if P_SHORTS.search(label) and P_TITLE.search(label):
            return ["youtube-shorts-title"]
        if P_YOUTUBE.search(label):
            if P_COMMUNITY.search(label):
                return ["youtube-community"]
            if P_TITLE.search(label):
                return ["youtube-title"]
            if P_DESC.search(label):
                return ["youtube-description"]
    if P_SKIP.search(label):
        return []
    if P_CAROUSEL.search(label) and not P_CAPTION.search(label):
        return ["carousel"]
    found = [name for name, rx in SIMPLE if rx.search(label)]
    if not found and P_YOUTUBE.search(label):
        found = ["youtube-description"]
    return found or None


def pieces(text):
    """Yield (line number, label chain, body) for every fenced block."""
    lines = text.splitlines()
    heads = {2: "", 3: "", 4: ""}
    label, i = "", 0
    while i < len(lines):
        s = lines[i].strip()
        h = re.match(r"^(#{2,4})\s+(.*)", s)
        if h:
            lvl = len(h.group(1))
            heads[lvl] = h.group(2)
            for deeper in range(lvl + 1, 5):
                heads[deeper] = ""
            label = ""
        else:
            b = re.match(r"^(?:[-*]\s+)?\*\*(.+?)\*\*", s)
            if b:
                label = b.group(1)
        if s.startswith("```"):
            start, buf, i = i + 1, [], i + 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            yield start, [label, heads[4], heads[3], heads[2]], "\n".join(buf)
            label = ""
        i += 1


def check_piece(platform, body):
    limit, counter, max_tags = PLATFORMS[platform]
    n = ts.x_weight(body) if counter == "x" else len(body)
    hard, soft = [], []
    if limit is not None and n > limit:
        hard.append(f"{n}/{limit}" + (" (X weighted)" if counter == "x" else " characters"))
    tags = len(HASHTAG.findall(body))
    if max_tags is not None and tags > max_tags:
        soft.append(f"{tags} hashtags (max {max_tags})")
    if platform == "instagram":
        first = body.strip().splitlines()[0] if body.strip() else ""
        if len(first) > 125:
            soft.append(f"first line {len(first)} characters: cut at 125 before \"more\"")
        if ts.URL.search(body):
            soft.append("links are not clickable in Instagram captions: write \"link in bio\"")
    if platform == "carousel" and n > 120:
        soft.append(f"{n} characters (slide: about 120)")
    if platform == "youtube-community" and n > 1000:
        soft.append(f"{n} characters (about 1,000 shown)")
    return n, hard, soft


def check_text(text):
    results = []
    for line, chain, body in pieces(text):
        plats = None
        for label in chain:
            plats = platforms_in(label)
            if plats is not None:
                break
        if not plats:
            results.append({"line": line, "platform": None, "label": next((c for c in chain if c), ""),
                            "skipped": True})
            continue
        for p in plats:
            n, hard, soft = check_piece(p, body)
            results.append({"line": line, "platform": p, "label": next((c for c in chain if c), ""),
                            "count": n, "limit": PLATFORMS[p][0], "over": hard, "warnings": soft,
                            "skipped": False})
    return results


def check_file(path):
    return check_text(Path(path).read_text(encoding="utf-8-sig"))


def problems(results):
    """Short human-readable lines for over-limit pieces and warnings."""
    out = []
    for r in results:
        if r["skipped"]:
            continue
        for h in r["over"]:
            out.append(f"line {r['line']}: {LABELS[r['platform']]} OVER LIMIT {h}")
        for w in r["warnings"]:
            out.append(f"line {r['line']}: {LABELS[r['platform']]} warning: {w}")
    return out


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="07-social.md")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--verbose", action="store_true", help="also list pieces within limits and skipped ones")
    a = ap.parse_args(argv)
    if not Path(a.file).is_file():
        print(f"error: no such file: {a.file}", file=sys.stderr)
        return 2
    results = check_file(a.file)
    over = any(r.get("over") for r in results)
    if a.json:
        print(json.dumps({"file": a.file, "pieces": results, "over_limit": over}, ensure_ascii=False, indent=2))
    else:
        if a.verbose:
            for r in results:
                if r["skipped"]:
                    print(f"line {r['line']}: skipped (no platform) — {r['label']}")
                else:
                    lim = f"/{r['limit']}" if r["limit"] else ""
                    print(f"line {r['line']}: {LABELS[r['platform']]} {r['count']}{lim}")
        for row in problems(results):
            print(row)
        checked = sum(1 for r in results if not r["skipped"])
        print(f"{checked} piece(s) checked, " + ("some OVER the limit" if over else "all within hard limits"))
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
