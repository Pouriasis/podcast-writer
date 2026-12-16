#!/usr/bin/env python3
"""Check and fix Persian orthography in podcast-writer Markdown files.

  python fa_text.py check FILE [FILE ...] [--json]
      List problems as FILE:LINE:COL  kind  found -> suggestion. Exit 1 when any are found.
  python fa_text.py fix FILE [FILE ...] [--write]
      Without --write: show what would change (dry run, exit 1 if anything would).
      With --write: rewrite the files in place (UTF-8) and exit 0.

What it checks (conservative: a missed fix is better than a wrong one):
  * Arabic letters: ي -> ی, ك -> ک, Arabic-Indic digits ٠-٩ -> ۰-۹.
  * Half-space (ZWNJ) after the verb prefixes می / نمی:
      "می خوام" -> «می‌خوام» (any following word except a few function words), and
      "میخوام"  -> «می‌خوام» only when the rest is a known verb stem + personal ending
      (exception list: میز، میدان، میوه، میش…).
  * Half-space before suffixes: "کتاب ها" / "کتاب های" -> «کتاب‌ها»، «کتاب‌های»; "بزرگ ترین" ->
    «بزرگ‌ترین»; "بزرگ تر" / "بزرگتر" only for a short list of common adjectives;
    "خانه ای" / "خانه ام" -> «خانه‌ای»، «خانه‌ام» after words ending in ه.
  * Latin digits in Persian lines -> Persian digits, except: timecodes and timing marks
    (~6:13 (7:35), 0:00, 01:02:03), URLs, inline and fenced code (fences tagged text/md are
    prose and are checked), hashtags, cue keywords ([MUSIC: …], [LINK]), HTML comments,
    words with Latin letters (F3, mp3, 03-script.md), Markdown list numbers and YAML frontmatter.
Exit codes: 0 clean, 1 problems found, 2 usage error. Standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ZWNJ = "\u200c"
FA_LETTER = "\u0621-\u065F\u066E-\u06D3\u06D5\u06FA-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFC"  # letters and marks only
FA = re.compile(f"[{FA_LETTER}]")
FA_WORD = f"[{FA_LETTER}]+"
LAT2FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
ARABIC_CHARS = {"ي": "ی", "ك": "ک", "٠": "۰", "١": "۱", "٢": "۲", "٣": "۳", "٤": "۴",
                "٥": "۵", "٦": "۶", "٧": "۷", "٨": "۸", "٩": "۹"}

# words after a detached «می» that are not verbs («می و معشوق»)
MI_NEXT_EXCEPTIONS = {"و", "که", "از", "به", "را", "رو", "با", "در", "تا", "یا", "هم", "را،", "است", "ناب"}
# whole words that start with می/نمی but are not prefixed verbs
MI_WORD_EXCEPTIONS = {
    "میز", "میزان", "میزبان", "میوه", "میدان", "میدون", "میراث", "میرزا", "میل", "میلیون", "میلیارد",
    "میان", "میانه", "میهن", "میش", "میخ", "میکروب", "میگو", "میمون", "مینا", "میلاد", "میکده",
    "میکرو", "میتینگ", "میرا", "میترا", "میثاق", "میعاد", "میقات", "نمیر", "میر", "میرد",
}
VERB_STEMS = [
    "خواه", "خوا", "خواست", "خواس", "دان", "دون", "دونست", "دانست", "کن", "کرد", "گفت", "گ", "گوی",
    "رفت", "شد", "ش", "شو", "تون", "توان", "تونست", "توانست", "بین", "دید", "ده", "داد", "زن",
    "زد", "آی", "آ", "اومد", "آمد", "گیر", "گرفت", "نویس", "نوشت", "خون", "خوان", "خوند", "خواند",
    "پرس", "پرسید", "رس", "رسید", "کش", "کشید", "ساز", "ساخت", "فهم", "فهمید", "ذار", "ذاشت",
    "گذار", "گذاشت", "مون", "موند", "ماند", "مان", "خور", "خورد", "دو", "دوید", "بر", "برد",
    "پوش", "پوشید", "آر", "آورد", "یار", "شنو", "شن", "شنید", "فرست", "فرستاد", "ترس", "ترسید",
    "خند", "خندید", "نشین", "نشست", "افت", "افتاد", "گرد", "گشت", "گرد", "چرخ", "چرخید",
    "رقص", "رقصید", "بند", "بست", "پز", "پخت", "شناس", "شناخت", "کار", "کاشت",
]
ENDINGS = ["", "م", "ی", "ه", "د", "یم", "ین", "ید", "ن", "ند", "ست"]
_STEM_ALT = "|".join(sorted(set(VERB_STEMS), key=len, reverse=True))
_END_ALT = "|".join(sorted(ENDINGS, key=len, reverse=True))
ATTACHED_MI = re.compile(rf"^(ن?می)((?:{_STEM_ALT})(?:{_END_ALT}))$")

ADJECTIVES = {
    "بزرگ", "کوچک", "کوچیک", "بیش", "کم", "مهم", "سخت", "آسان", "آسون", "راحت", "ساده", "قوی",
    "ضعیف", "زیاد", "بالا", "پایین", "جدید", "قدیمی", "سریع", "کند", "دور", "نزدیک", "ارزان",
    "ارزون", "گران", "گرون", "بلند", "کوتاه", "تازه", "خوب", "بد", "زیبا", "قشنگ", "جالب", "مشهور",
    "معروف", "رایج", "کامل", "دقیق", "روشن", "تاریک", "گرم", "سرد", "بیشتر",
}
SHORT_WORDS_ENDING_H = {"که", "چه", "نه", "به", "وه", "آره", "اگه", "همه"}

TIMECODE = r"~?\s*\(?\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d{1,3})?\)?"
MASKS = [
    re.compile(r"<!--.*?-->"),
    re.compile(r"`[^`]*`"),
    re.compile(r"https?://\S+|www\.\S+"),
    re.compile(r"\]\([^)]*\)"),                       # Markdown link targets
    re.compile(r"\[[A-Z][A-Z0-9 _\-]*(?::[^\]]*)?\]"),  # [MUSIC: …] [LINK] [VERIFY: …]
    re.compile(r"(?<![\w])#[^\s#]+"),                 # hashtags
    re.compile(TIMECODE),
    re.compile(r"\S*[A-Za-z]\S*"),                    # tokens with Latin letters (F3, mp3, 9:16p)
    re.compile(r"^\s*\d+[.)](?=\s)"),                # Markdown ordered-list numbers
]
PROSE_FENCES = {"", "text", "txt", "md", "markdown", "plain"}


ATTACHED_OK = {"بیشتر", "بیشترین", "کمتر", "کمترین", "بهتر", "بهترین"}  # accepted joined spellings
NON_JOINING = set("اآأدذرزژو")  # no visible join after these, so no half-space is needed
_LETTER = re.compile(f"[A-Za-z{FA_LETTER}]")


def _latin_context(line, a, b):
    """True when the nearest letter on either side of line[a:b] is Latin (an English phrase)."""
    left = _LETTER.findall(line[:a])
    right = _LETTER.search(line[b:])
    return bool((left and left[-1].isascii()) or (right and right.group(0).isascii()))


def _masked(line):
    spans = []
    for rx in MASKS:
        spans.extend(m.span() for m in rx.finditer(line))
    return spans


def _overlaps(span, spans):
    a, b = span
    return any(a < d and c < b for c, d in spans)


def _finding(n, col, kind, found, sugg, start, end):
    return {"line": n, "col": col, "kind": kind, "found": found, "suggestion": sugg,
            "start": start, "end": end}


def check_line(line, n, check_digits=True):
    """Return findings for one line (without newline). Spans are 0-based code-point indexes."""
    out = []
    spans = _masked(line)
    for i, ch in enumerate(line):
        if ch in ARABIC_CHARS and not _overlaps((i, i + 1), spans):
            out.append(_finding(n, i + 1, "arabic-char", ch, ARABIC_CHARS[ch], i, i + 1))
    if not FA.search(line):
        return out
    # detached prefix: «می خوام»
    for m in re.finditer(rf"(?<![{FA_LETTER}\u200c])(ن?می) ({FA_WORD})", line):
        if m.group(2) in MI_NEXT_EXCEPTIONS or _overlaps(m.span(), spans):
            continue
        out.append(_finding(n, m.start() + 1, "zwnj-prefix", m.group(0),
                            m.group(1) + ZWNJ + m.group(2), m.start(), m.end()))
    # attached prefix: «میخوام»
    for m in re.finditer(rf"(?<![{FA_LETTER}\u200c])({FA_WORD})(?![\u200c{FA_LETTER}])", line):
        w = m.group(1)
        if w in MI_WORD_EXCEPTIONS or _overlaps(m.span(), spans):
            continue
        a = ATTACHED_MI.match(w)
        if a:
            out.append(_finding(n, m.start() + 1, "zwnj-prefix", w, a.group(1) + ZWNJ + a.group(2),
                                m.start(), m.end()))
    # detached suffixes: «کتاب ها» «بزرگ ترین» «بزرگ تر» «خانه ای»
    for m in re.finditer(rf"({FA_WORD}) (ها|های|هایی|هایم|هایت|هایش|هامون|هاتون|هاشون|ترین|تر|ای|ام|اید|ایم)(?![{FA_LETTER}\u200c])", line):
        word, suf = m.group(1), m.group(2)
        if _overlaps(m.span(), spans):
            continue
        if suf == "تر" and word not in ADJECTIVES:
            continue
        if suf in ("ای", "ام", "اید", "ایم") and (not word.endswith("ه") or word in SHORT_WORDS_ENDING_H
                                                  or len(word) < 3):
            continue
        out.append(_finding(n, m.start() + 1, "zwnj-suffix", m.group(0), word + ZWNJ + suf,
                            m.start(), m.end()))
    # attached comparative: «بزرگتر» «بزرگترین»
    for m in re.finditer(rf"(?<![{FA_LETTER}\u200c])({FA_WORD}?)(ترین|تر)(?![{FA_LETTER}\u200c])", line):
        adj = m.group(1)
        if (adj in ADJECTIVES and m.group(0) not in ATTACHED_OK and adj[-1] not in NON_JOINING
                and not _overlaps(m.span(), spans)):
            out.append(_finding(n, m.start() + 1, "zwnj-suffix", m.group(0),
                                m.group(1) + ZWNJ + m.group(2), m.start(), m.end()))
    if check_digits:
        for m in re.finditer(r"[0-9]+(?:[.,/][0-9]+)*", line):
            if _overlaps(m.span(), spans) or _latin_context(line, m.start(), m.end()):
                continue
            out.append(_finding(n, m.start() + 1, "latin-digits", m.group(0),
                                m.group(0).translate(LAT2FA), m.start(), m.end()))
    return out


def check_text(text):
    findings = []
    lines = text.split("\n")
    in_front = bool(lines) and lines[0].lstrip("\ufeff").strip() == "---"
    fence, prose_fence = None, True
    for idx, raw in enumerate(lines):
        line = raw.rstrip("\r")
        n = idx + 1
        if in_front:
            if idx > 0 and line.strip() == "---":
                in_front = False
            continue
        s = line.strip()
        fm = re.match(r"^(`{3,}|~{3,})\s*([\w+-]*)", s)
        if fm:
            if fence is None:
                fence, prose_fence = fm.group(1), fm.group(2).lower() in PROSE_FENCES
            elif s.startswith(fence):
                fence = None
            continue
        if fence is not None and not prose_fence:
            continue
        findings.extend(check_line(line, n))
    return _dedupe(findings)


def _dedupe(findings):
    findings.sort(key=lambda f: (f["line"], f["start"], -(f["end"] - f["start"])))
    out, last = [], {}
    for f in findings:
        prev = last.get(f["line"])
        if prev is not None and f["start"] < prev:
            continue  # overlaps an earlier finding on the same line
        out.append(f)
        last[f["line"]] = max(f["end"], prev or 0)
    return out


def fix_text(text):
    findings = check_text(text)
    lines = text.split("\n")
    for f in sorted(findings, key=lambda f: (f["line"], f["start"]), reverse=True):
        ln = lines[f["line"] - 1]
        lines[f["line"] - 1] = ln[:f["start"]] + f["suggestion"] + ln[f["end"]:]
    return "\n".join(lines), findings


def check_file(path):
    return check_text(Path(path).read_text(encoding="utf-8-sig"))


def show(f):
    return f["found"].replace(ZWNJ, "<ZWNJ>"), f["suggestion"].replace(ZWNJ, "<ZWNJ>")


def format_findings(path, findings):
    rows = []
    for f in findings:
        a, b = show(f)
        rows.append(f"{path}:{f['line']}:{f['col']}  {f['kind']}  {a} -> {b}")
    return rows


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="report problems")
    c.add_argument("files", nargs="+")
    c.add_argument("--json", action="store_true")
    f = sub.add_parser("fix", help="fix problems (dry run unless --write)")
    f.add_argument("files", nargs="+")
    f.add_argument("--write", action="store_true", help="rewrite the files in place")
    f.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    total, report = 0, {}
    for p in a.files:
        path = Path(p)
        if not path.is_file():
            print(f"error: no such file: {p}", file=sys.stderr)
            return 2
        text = path.read_text(encoding="utf-8-sig")
        if a.cmd == "check":
            findings = check_text(text)
        else:
            fixed, findings = fix_text(text)
            if a.write and findings:
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(fixed)
        total += len(findings)
        report[p] = findings
        if not a.json:
            for row in format_findings(p, findings):
                print(row)
    if a.json:
        print(json.dumps({"files": report, "total": total}, ensure_ascii=False, indent=2))
    elif a.cmd == "fix" and a.write:
        print(f"fixed {total} problem(s) in {len(a.files)} file(s)")
    else:
        print(f"{total} problem(s)" + (" (dry run; add --write to fix)" if a.cmd == "fix" and total else ""))
    if a.cmd == "fix" and a.write:
        return 0
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
