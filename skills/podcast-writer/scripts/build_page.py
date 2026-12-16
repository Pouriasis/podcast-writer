#!/usr/bin/env python3
"""Build the visual episode page (episode.html) from an episode folder.

  python build_page.py EPISODE_DIR [--out FILE] [--bible show-bible.md] [--lang fa|en]
                       [--wpm N] [--music SECONDS] [--embed-fonts]

Reads whichever episode files exist (00-brief ... 07-social, 08-video-plan.json, 09-blog,
10-ad-read, clips, review-report, guest-dossier, exports/) and writes one self-contained
HTML page: progress row, research charts, outline and run-of-show, script reader, runtime,
edit report, release package, trailer, social posts with character counts, downloads.
Every section is optional: missing or unusual files are skipped, never fatal.
Everything on the page comes from the episode files; all input text is HTML-escaped.

Exit codes: 0 page written, 1 no episode files found, 2 usage error.
Standard library only.
"""
import argparse
import base64
import html
import json
import os
import re
import sys
import traceback
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import export_doc as ed  # noqa: E402  (script parser shared with the exporter)
import textstats as ts  # noqa: E402  (word and character counting shared with the agents)

ASSETS = HERE.parent / "assets"
PAGE_ASSETS = ASSETS / "page"
FONT_DIR = ASSETS / "fonts"

TO_LAT = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫", "01234567890123456789.")
TO_FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
FA_CHARS = re.compile(r"[؀-ۿ]")

STAGES = [
    ("00-brief.md", "brief"), ("01-research.md", "research"), ("02-outline.md", "outline"),
    ("03-script.md", "script"), ("04-edit-report.md", "edit"), ("05-release.md", "release"),
    ("06-trailer.md", "trailer"), ("07-social.md", "social"),
]

LABELS = {
    "en": {
        "brief": "Brief", "research": "Research", "outline": "Outline", "script": "Script", "edit": "Edit",
        "release": "Release", "trailer": "Trailer", "social": "Social",
        "done": "done", "next": "next", "todo": "to do", "awaiting": "awaiting approval", "approved": "approved",
        "progress": "Production steps", "sections": "Sections", "copy": "Copy", "copied": "Copied",
        "auto": "Auto", "light": "Light", "dark": "Dark",
        "facts": "sourced facts", "sources": "sources", "open": "open questions", "runtime_fig": "runtime",
        "target_fig": "target", "posts": "posts", "minutes": "min",
        "summary": "Summary", "timeline": "Timeline", "timeline_note": "Dated items from the key facts, in order.",
        "confidence": "Fact confidence", "conf_title": "How solid are the facts?",
        "hi": "high", "md": "medium", "lo": "low", "na": "not rated",
        "srctype": "Where the facts come from", "facts_n": "facts",
        "official": "Official data", "academic": "Academic", "reference": "Encyclopedias", "news": "News and media",
        "book": "Books and primary texts", "web": "Other web",
        "datatable": "Data table", "all": "All", "search": "Search the facts",
        "keyfacts": "All key facts", "col_fact": "Fact", "col_source": "Source", "col_conf": "Confidence",
        "angles": "Angles", "rec_angle": "Recommended", "stories": "Story material", "quotes": "Quotable lines",
        "debates": "Debates and counterpoints", "gaps": "Gaps and uncertain claims", "src_list": "Sources",
        "outline_t": "Outline", "gate_wait": "Gate B: this outline is waiting for your approval. Nothing is scripted until you approve or ask for changes.",
        "gate_ok": "Gate B: outline approved.", "runshow": "Run of show", "hooks": "Hook options",
        "segments": "Segments", "leftout": "Left out, and why", "segment": "Segment", "length": "Length",
        "script_t": "Script", "speakers": "Speakers", "words": "words", "spoken": "spoken",
        "runtime_t": "Runtime vs target", "runtime_l": "Estimated runtime", "target_l": "Target",
        "within": "within ±10% of the target", "over": "over the target", "under": "under the target",
        "runtime_note": "{w} spoken words at {wpm} words per minute, plus {m} s of music and pauses.",
        "edit_t": "Edit report", "verdict": "Verdict", "factcheck": "Fact-check", "claims": "claims",
        "blocking": "Blocking issues", "more_edit": "Changes, timing and suggestions",
        "release_t": "Release package", "titles": "Title options", "recommended": "Recommended",
        "trailer_t": "Trailer and teaser", "social_t": "Social posts", "limits": "Characters against each platform's limit",
        "chars": "characters", "xw": "X weighted", "limit": "limit", "first_line": "first line",
        "schedule": "Release week", "post": "Post",
        "downloads": "Word and PDF", "downloads_note": "Exported files in the episode's exports folder.",
        "video": "Video plan", "blog": "Blog article", "ad": "Ad read", "clips": "Clip picks",
        "review": "Review report", "guest": "Guest dossier", "extras": "More deliverables",
        "built": "Built by podcast-writer from the episode files. Nothing on this page is added beyond them.",
        "time_col": "Time", "status": "Status", "count": "Count", "value": "Value", "share": "Share",
        "year": "Year", "item": "Item", "century": "{n} century", "day": "Day",
    },
    "fa": {
        "brief": "بریف", "research": "پژوهش", "outline": "طرح", "script": "اسکریپت", "edit": "ویرایش",
        "release": "انتشار", "trailer": "تریلر", "social": "شبکه‌ها",
        "done": "انجام شد", "next": "بعدی", "todo": "مانده", "awaiting": "در انتظار تأیید", "approved": "تأییدشده",
        "progress": "مراحل تولید", "sections": "بخش‌ها", "copy": "کپی", "copied": "کپی شد",
        "auto": "خودکار", "light": "روشن", "dark": "تیره",
        "facts": "فکت با منبع", "sources": "منبع", "open": "مورد نامطمئن", "runtime_fig": "مدت",
        "target_fig": "مدت هدف", "posts": "پست", "minutes": "دقیقه",
        "summary": "خلاصه", "timeline": "خط زمان", "timeline_note": "مواردِ تاریخ‌دار از فکت‌های کلیدی، به ترتیب زمان.",
        "confidence": "اطمینان فکت‌ها", "conf_title": "فکت‌ها چقدر محکم‌اند؟",
        "hi": "بالا", "md": "متوسط", "lo": "پایین", "na": "بدون درجه",
        "srctype": "فکت‌ها از کجا آمده‌اند", "facts_n": "فکت",
        "official": "آمار رسمی", "academic": "علمی و دانشگاهی", "reference": "دانشنامه‌ها", "news": "رسانه و خبر",
        "book": "کتاب و متن دست اول", "web": "وب و سایر",
        "datatable": "جدول داده", "all": "همه", "search": "جست‌وجو در فکت‌ها",
        "keyfacts": "همه‌ی فکت‌های کلیدی", "col_fact": "فکت", "col_source": "منبع", "col_conf": "اطمینان",
        "angles": "زاویه‌ها", "rec_angle": "پیشنهادی", "stories": "مواد داستانی", "quotes": "جمله‌های نقل‌قول‌پذیر",
        "debates": "بحث‌ها و نظرهای مخالف", "gaps": "شکاف‌ها و موارد نامطمئن", "src_list": "منابع",
        "outline_t": "طرح اپیزود", "gate_wait": "دروازه‌ی B: این طرح منتظر تأیید شماست. تا تأیید یا درخواست تغییر، اسکریپتی نوشته نمی‌شود.",
        "gate_ok": "دروازه‌ی B: طرح تأیید شده است.", "runshow": "جدول اجرا", "hooks": "گزینه‌های قلاب",
        "segments": "بخش‌ها", "leftout": "کنار گذاشته شد، و چرا", "segment": "بخش", "length": "مدت",
        "script_t": "اسکریپت", "speakers": "گوینده‌ها", "words": "کلمه", "spoken": "گفتاری",
        "runtime_t": "مدت در برابر هدف", "runtime_l": "مدت تخمینی", "target_l": "هدف",
        "within": "در بازه‌ی ±۱۰٪ هدف", "over": "بیشتر از هدف", "under": "کمتر از هدف",
        "runtime_note": "{w} کلمه‌ی گفتاری با {wpm} کلمه در دقیقه، به‌اضافه‌ی {m} ثانیه موسیقی و مکث.",
        "edit_t": "گزارش ویرایش", "verdict": "نتیجه", "factcheck": "بررسی واقعیت‌ها", "claims": "ادعا",
        "blocking": "مشکلات مسدودکننده", "more_edit": "تغییرها، زمان‌بندی و پیشنهادها",
        "release_t": "بسته‌ی انتشار", "titles": "گزینه‌های عنوان", "recommended": "پیشنهادی",
        "trailer_t": "تریلر و تیزر", "social_t": "شبکه‌های اجتماعی", "limits": "نویسه‌ها در برابر سقف هر پلتفرم",
        "chars": "نویسه", "xw": "وزنی X", "limit": "سقف", "first_line": "خط اول",
        "schedule": "برنامه‌ی هفته‌ی انتشار", "post": "پست",
        "downloads": "Word و PDF", "downloads_note": "فایل‌های خروجی در پوشه‌ی exports اپیزود.",
        "video": "طرح ویدیو", "blog": "مقاله‌ی وبلاگ", "ad": "متن آگهی", "clips": "کلیپ‌های انتخابی",
        "review": "گزارش بازبینی", "guest": "پرونده‌ی مهمان", "extras": "خروجی‌های دیگر",
        "built": "ساخته‌شده با podcast-writer از روی فایل‌های اپیزود. چیزی بیرون از آن فایل‌ها به این صفحه اضافه نشده است.",
        "time_col": "زمان", "status": "وضعیت", "count": "تعداد", "value": "مقدار", "share": "سهم",
        "year": "سال", "item": "مورد", "century": "قرن {n} میلادی", "day": "روز",
    },
}

# heading keywords (English template headings first, then Persian equivalents seen in real files)
K = {
    "summary": ["summary", "خلاصه"],
    "facts": ["key facts", "facts", "واقعیت", "فکت"],
    "stories": ["story", "stories", "داستان", "قصه"],
    "quotes": ["quot", "نقل"],
    "angles": ["angle", "زاویه"],
    "debates": ["counterpoint", "debate", "مخالف", "بحث"],
    "gaps": ["gap", "uncertain", "شکاف", "نامطمئن"],
    "sources": ["source", "منابع", "منبع"],
    "hooks": ["hook", "قلاب"],
    "runshow": ["run of show", "run-of-show", "structure", "segments", "جدول اجرا", "اجرا", "ساختار"],
    "details": ["detail", "segment by segment", "جزئیات"],
    "leftout": ["left out", "cut", "kept out", "کنار گذاشته"],
    "blocking": ["blocking", "مسدود"],
    "factcheck": ["fact", "واقعیت"],
    "titles": ["title", "عنوان"],
    "schedule": ["schedule", "release week", "posting plan", "برنامه‌ی انتشار", "هفته"],
}


# ---------------------------------------------------------------- small helpers

def esc(s):
    return html.escape(str(s), quote=True)


def to_lat(s):
    return str(s).translate(TO_LAT)


def read(folder, name):
    p = Path(folder) / name
    try:
        if p.is_file():
            return p.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        pass
    return None


class Ctx:
    """Language, labels, ids and collected data for one page."""

    def __init__(self, lang):
        self.lang = lang
        self.L = LABELS[lang]
        self.ids = 0
        self.nav = []

    def num(self, n, nd=0):
        if isinstance(n, float):
            s = f"{n:.{nd}f}" if nd else str(int(round(n)))
        else:
            s = str(n)
        if self.lang == "fa":
            s = s.translate(TO_FA).replace(".", "٫")
        return s

    def digits(self, s):
        return str(s).translate(TO_FA) if self.lang == "fa" else str(s)

    def pct(self, n):
        return self.num(int(round(n))) + ("٪" if self.lang == "fa" else "%")

    def mmss(self, sec):
        sec = max(0, int(round(sec)))
        return self.digits(f"{sec // 60}:{sec % 60:02d}")

    def uid(self, prefix="x"):
        self.ids += 1
        return f"{prefix}{self.ids}"


def clean_title(t):
    t = ed.COMMENT.sub("", t or "")
    t = re.sub(r"[*_`]", "", t).strip()
    t = re.sub(r"^[0-9۰-۹]+[.)\-–]\s*", "", t)
    return t.strip()


def split_sections(md, level=2):
    """-> (preamble, [(title, body)]) at the given heading level, ignoring headings inside code fences."""
    pre, secs, cur, fence = [], [], None, False
    marker = "#" * level + " "
    for ln in (md or "").splitlines():
        if ln.strip().startswith("```"):
            fence = not fence
        if not fence and ln.startswith(marker):
            cur = [ln[len(marker):].strip(), []]
            secs.append(cur)
            continue
        (cur[1] if cur else pre).append(ln)
    def trim(lines):  # drop the trailing rule writers put between sections
        txt = "\n".join(lines).rstrip()
        return re.sub(r"\n\s*(-{3,}|\*{3,}|_{3,})$", "", txt).rstrip()
    return "\n".join(pre), [(t, trim(b)) for t, b in secs]


def find_section(secs, keys, exclude=()):
    for t, b in secs:
        low = clean_title(t).lower()
        if any(k in low for k in keys) and not any(x in low for x in exclude):
            return t, b
    return None


def md_tables(md):
    """All pipe tables in md: list of rows (list of raw cell strings); separator rows dropped."""
    out, cur = [], None
    for ln in (md or "").splitlines():
        s = ln.strip()
        if s.startswith("|"):
            if cur is None:
                cur = []
                out.append(cur)
            inner = s.strip("|")
            if re.fullmatch(r"[\s:|\-]+", inner or "-"):
                continue
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", inner)]
            cur.append(cells)
        else:
            cur = None
    return [t for t in out if t]


def col(header, keys, default=None):
    for i, h in enumerate(header):
        low = clean_title(h).lower()
        if any(k in low for k in keys):
            return i
    return default


def cell(row, i):
    return row[i] if i is not None and 0 <= i < len(row) else ""


def list_items(md):
    """Top-level list items (bulleted or numbered, Latin or Persian digits) with their continuation lines."""
    items, cur = [], None
    for ln in (md or "").splitlines():
        if not ln.strip():
            continue
        m = re.match(r"^([-*•]|[0-9۰-۹]+[.)])\s+(.*)$", ln)
        if m and not ln.startswith((" ", "\t")):
            cur = [m.group(2)]
            items.append(cur)
        elif cur is not None and ln.startswith((" ", "\t")):
            cur.append(ln.strip())
        elif cur is not None and not ln.lstrip().startswith(("#", "|", ">")):
            cur.append(ln.strip())
    return items


def plain(md):
    """Markdown -> plain text for Copy buttons."""
    md = ed.COMMENT.sub("", md or "")
    md = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 \2", md)
    md = re.sub(r"^#{1,6}\s+", "", md, flags=re.M)
    md = re.sub(r"^```.*$", "", md, flags=re.M)
    md = md.replace("**", "").replace("`", "")
    md = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*", r"\1", md)
    md = re.sub(r"^\s*>\s?", "", md, flags=re.M)
    md = re.sub(r"^\s*(-{3,}|\*{3,})\s*$", "", md, flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", md).strip()


def first_sentence(s, n=220):
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + "…"


# ---------------------------------------------------------------- inline and block Markdown

INL = re.compile(
    r"(\[[^\]\n]+\]\(https?://[^)\s]+\)"
    r"|https?://[^\s<>()\[\]«»،]*[^\s<>()\[\]«»،.,;:!?؛]"
    r"|\*\*[^*\n]+\*\*"
    r"|`[^`\n]+`"
    r"|\[(?:VERIFY|TODO)[^\]\n]*\]"
    r"|(?<![\w*])\*[^*\s\n][^*\n]*\*(?![\w*]))")


def inline(s):
    s = ed.COMMENT.sub("", s or "")
    out = []
    for part in INL.split(s):
        if not part:
            continue
        m = re.fullmatch(r"\[([^\]\n]+)\]\((https?://[^)\s]+)\)", part)
        if m:
            out.append(f'<a href="{esc(m.group(2))}" rel="noopener noreferrer">{inline(m.group(1))}</a>')
        elif re.fullmatch(r"https?://\S+", part):
            out.append(f'<a href="{esc(part)}" rel="noopener noreferrer">{esc(part)}</a>')
        elif part.startswith("**") and part.endswith("**") and len(part) > 4:
            out.append(f"<b>{inline(part[2:-2])}</b>")
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            out.append(f"<code>{esc(part[1:-1])}</code>")
        elif part.startswith("[VERIFY") or part.startswith("[TODO"):
            out.append(f"<mark>{esc(part)}</mark>")
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append(f"<i>{inline(part[1:-1])}</i>")
        else:
            out.append(esc(part))
    return "".join(out)


def table_html(rows, cls="stack", row_attrs=None, cell_fn=None):
    if not rows:
        return ""
    head = rows[0]
    ncol = max(len(r) for r in rows)
    th = "".join(f"<th>{inline(c)}</th>" for c in head + [""] * (ncol - len(head)))
    body = []
    for ri, r in enumerate(rows[1:]):
        tds = []
        for i, c in enumerate(r + [""] * (ncol - len(r))):
            lab = clean_title(head[i]) if i < len(head) else ""
            inner = cell_fn(i, c) if cell_fn else inline(c)
            tds.append(f'<td data-l="{esc(lab)}">{inner}</td>' if lab else f"<td>{inner}</td>")
        attrs = row_attrs(ri, r) if row_attrs else ""
        body.append(f"<tr{attrs}>{''.join(tds)}</tr>")
    return f'<div class="scroll"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


def md_html(md, code_hook=None, shift=1, heading=""):
    """Generic Markdown block renderer. code_hook(text, label) renders fenced blocks (posts)."""
    md = ed.COMMENT.sub("", md or "")
    lines = md.splitlines()
    out, i, label = [], 0, ""
    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        if not s:
            i += 1
            continue
        if s.startswith("```"):
            buf, i = [], i + 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            text = "\n".join(buf).strip("\n")
            if code_hook:
                out.append(code_hook(text, label or heading))
            else:
                out.append(f'<pre class="code">{esc(text)}</pre>')
            continue
        h = re.match(r"^(#{1,6})\s+(.*)$", s)
        if h:
            lv = min(4, max(3, len(h.group(1)) + shift))
            heading, label = clean_title(h.group(2)), ""
            out.append(f"<h{lv}>{inline(h.group(2))}</h{lv}>")
            i += 1
            continue
        if s.startswith("|"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                buf.append(lines[i])
                i += 1
            t = md_tables("\n".join(buf))
            if t:
                out.append(table_html(t[0]))
            continue
        if re.fullmatch(r"-{3,}|\*{3,}|_{3,}", s):
            out.append("<hr>")
            i += 1
            continue
        if s.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote>{md_html(chr(10).join(buf), code_hook, shift)}</blockquote>")
            continue
        if re.match(r"^([-*•+]|[0-9۰-۹]+[.)])\s+", s):
            buf = []
            while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith("```") and (
                    re.match(r"^\s*([-*•+]|[0-9۰-۹]+[.)])\s+", lines[i]) or lines[i].startswith(("  ", "\t"))):
                buf.append(lines[i])
                i += 1
            out.append(list_html(buf))
            lb = re.match(r"^\s*([-*•+]|[0-9۰-۹]+[.)])\s+\*\*(.{1,60}?)\*\*:?\s*$", buf[-1]) if buf else None
            if lb:  # "- **Shorts title:**" right before a fenced post names that post
                label = (heading.split(" · ")[0] + " · " if heading else "") + clean_title(lb.group(2))
            continue
        b = re.fullmatch(r"\*\*(.{1,60}?)\*\*:?", s)
        if b:
            label = heading.split(" · ")[0] + " · " + clean_title(b.group(1)) if heading else clean_title(b.group(1))
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^\s*(```|#{1,6}\s|\||>|[-*•+]\s|[0-9۰-۹]+[.)]\s)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        if not buf:
            buf, i = [s], i + 1
        txt = "<br>".join(inline(x) for x in buf)
        note = len(buf) == 1 and re.fullmatch(r"\*[^*].*[^*]\*", buf[0])
        out.append(f'<p class="note">{txt}</p>' if note else f"<p>{txt}</p>")
    return "\n".join(out)


def list_html(lines):
    """Nested list from raw lines, by indentation."""
    items = []  # (indent, ordered, text)
    for ln in lines:
        m = re.match(r"^(\s*)([-*•+]|[0-9۰-۹]+[.)])\s+(.*)$", ln)
        if m:
            ind = len(m.group(1).replace("\t", "    "))
            items.append([ind, not m.group(2)[0] in "-*•+", m.group(3)])
        elif items:
            items[-1][2] += " " + ln.strip()
    out, stack = [], []
    for ind, ordered, text in items:
        while stack and ind < stack[-1][0]:
            out.append("</li></%s>" % stack.pop()[1])
        if not stack or ind > stack[-1][0]:
            tag = "ol" if ordered else "ul"
            stack.append((ind, tag))
            out.append(f"<{tag}><li>{inline(text)}")
        else:
            out.append(f"</li><li>{inline(text)}")
    while stack:
        out.append("</li></%s>" % stack.pop()[1])
    return "".join(out)


# ---------------------------------------------------------------- colors

def hex2rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(v)))) for v in c)


def mix(a, b, t):
    a, b = hex2rgb(a), hex2rgb(b)
    return rgb2hex([a[i] + (b[i] - a[i]) * t for i in range(3)])


def lum(h):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = hex2rgb(h)
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def readable(c, against, target=4.5, toward="#000000"):
    for k in range(0, 21):
        cc = mix(c, toward, k * 0.05)
        if contrast(cc, against) >= target:
            return cc
    return toward


def palette_css(primary, accent, bg):
    pri_l = readable(primary, "#ffffff")
    pri_d = readable(primary, "#15181c", toward="#ffffff")
    acc_l = readable(accent, "#ffffff", 3.0)
    acc_d = readable(accent, "#15181c", 3.0, "#ffffff")
    hero = mix(primary, "#0b0d10", 0.72)
    solid = [readable(primary, "#ffffff", 4.5), readable(accent, "#ffffff", 4.5),
             readable(mix(primary, accent, 0.5), "#ffffff", 4.5), readable(mix(primary, "#000000", 0.35), "#ffffff", 4.5),
             readable(mix(accent, "#000000", 0.35), "#ffffff", 4.5), readable(mix(primary, "#7a7a7a", 0.5), "#ffffff", 4.5)]
    v = {
        "--bg": f"light-dark({bg},#131619)", "--ink": "light-dark(#1d2329,#eceae6)",
        "--mute": "light-dark(#59626b,#a9b0b7)", "--card": "light-dark(#ffffff,#1b1f24)",
        "--line": f"light-dark({mix(bg, '#1d2329', 0.13)},#30363d)", "--soft": f"light-dark({mix(bg, '#1d2329', 0.06)},#252a30)",
        "--pri": f"light-dark({pri_l},{pri_d})", "--acc": f"light-dark({acc_l},{acc_d})",
        "--hi": f"light-dark({pri_l},{mix(pri_d, '#000000', 0.25)})", "--md": f"light-dark({mix(primary, '#ffffff', 0.62)},{mix(primary, '#000000', 0.35)})",
        "--good": "light-dark(#2e7d4f,#3f9f6a)", "--bad": "light-dark(#b3261e,#d9443b)",
        "--hero": hero, "--hero-ink": "#f7f5f2", "--hero-mute": mix("#f7f5f2", hero, 0.25),
        "--hero-step": mix(hero, "#ffffff", 0.1), "--pri-hero": readable(mix(primary, "#ffffff", 0.05), "#ffffff", 4.5),
        "--acc-hero": readable(accent, hero, 4.5, "#ffffff"),
    }
    for i, c in enumerate(solid):
        v[f"--c{i + 1}"] = c
    return ":root{" + ";".join(f"{k}:{val}" for k, val in v.items()) + "}"


# ---------------------------------------------------------------- bible

def find_bible(folder, given):
    if given:
        return Path(given) if Path(given).is_file() else None
    p = Path(folder).resolve()
    for d in [p, *list(p.parents)[:3]]:
        if (d / "show-bible.md").is_file():
            return d / "show-bible.md"
    return None


def field(md, name):
    m = re.search(r"\*\*" + name + r":?\*\*:?\s*(.+)", md or "", re.I)
    if not m:
        return ""
    v = ed.COMMENT.sub("", m.group(1)).strip()
    return "" if v.startswith("(") and v.endswith(")") else v


def bible_info(path):
    info = {"show": "", "lang": "", "colors": [], "logo": None}
    if not path:
        return info
    try:
        md = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return info
    info["show"] = field(md, "Show name")
    lang = field(md, "Language").lower()
    info["lang"] = "fa" if lang.startswith(("fa", "persian", "فارسی")) else ("en" if lang.startswith(("en", "english")) else "")
    _, secs = split_sections(md)
    vis = find_section(secs, ["visual identity", "هویت بصری"])
    if vis:
        body = "\n".join(ln for ln in vis[1].splitlines() if not ln.strip().startswith(">"))
        cl = re.search(r"colou?rs?[^:\n]*:\**\s*(.+)", body, re.I)
        src = cl.group(1) if cl else body
        info["colors"] = re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", src)
        lm = re.search(r"\*\*Logo:?\*\*:?\s*(.+)", body, re.I)
        if lm:
            cand = lm.group(1).strip().strip("`")
            if not cand.startswith("("):
                for base in (Path(path).parent, Path(path).parent.parent):
                    f = base / cand
                    if f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg", ".svg", ".webp") and f.stat().st_size < 1_500_000:
                        info["logo"] = f
                        break
    return info


# ---------------------------------------------------------------- page parts

def bar_rows(ctx, rows, maxv=None, unit="", ticks=None):
    """rows: (label, value, tip, over?) -> horizontal bars."""
    maxv = maxv or max([r[1] for r in rows] + [1])
    out = []
    for r in rows:
        lab, v, tip = r[0], r[1], r[2]
        over = len(r) > 3 and r[3]
        shown = r[4] if len(r) > 4 else (ctx.num(v) if isinstance(v, int) else str(v))
        w = min(100.0, v / maxv * 100) if maxv else 0
        tick = ""
        if ticks and lab in ticks:
            tick = f'<span class="tick" style="inset-inline-start:{min(99.0, ticks[lab] / maxv * 100):.1f}%"></span>'
        out.append(f'<div class="bar"><span title="{esc(lab)}">{esc(lab)}</span><div class="tr" data-tip="{esc(tip)}" title="{esc(tip)}">'
                   f'<div class="f{" over" if over else ""}" style="width:{w:.1f}%"></div>{tick}</div><b>{esc(shown)}{esc(unit)}</b></div>')
    return f'<div class="bars">{"".join(out)}</div>'


def data_table(ctx, header, rows):
    th = "".join(f"<th>{esc(h)}</th>" for h in header)
    trs = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return (f'<details class="data"><summary>{esc(ctx.L["datatable"])}</summary><div class="scroll">'
            f"<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div></details>")


def copy_block(ctx, text, label=None):
    i = ctx.uid("cp")
    return (f'<textarea class="copysrc" id="{i}" aria-hidden="true" tabindex="-1">{esc(text)}</textarea>'
            f'<button type="button" class="cp" data-copy="{i}">{esc(label or ctx.L["copy"])}</button>')


def section(ctx, sid, title, inner, alt=False):
    ctx.nav.append((sid, title))
    return (f'<section class="band{" alt" if alt else ""}" id="{sid}"><div class="wrap">'
            f"<h2>{esc(title)}</h2>{inner}</div></section>")


def conf_key(s):
    low = clean_title(s).lower()
    if any(k in low for k in ("high", "بالا", "زیاد", "قوی")):
        return "hi"
    if any(k in low for k in ("med", "متوسط", "میانه")):
        return "md"
    if any(k in low for k in ("low", "پایین", "کم", "ضعیف")):
        return "lo"
    return "na"


SRC_TYPES = [
    ("official", ["customs", "ministry", "government", ".gov", "statistic", "census", "central bank", "unesco", "united nations", "world bank", "fao",
                  "گمرک", "وزارت", "سازمان", "مرکز آمار", "یونسکو", "بانک مرکزی"]),
    ("academic", ["journal", "university", "press", "doi", "muqarnas", "studies", "proceedings", "thesis", ".edu", "ac.ir", "ac.uk", "scholar",
                  "jstor", "مجله‌ی علمی", "دانشگاه", "فصلنامه", "پژوهشنامه"]),
    ("reference", ["encyclop", "iranica", "wikipedia", "britannica", "دانشنامه", "ویکی", "دایره‌المعارف"]),
    ("news", ["news", "times", "tasnim", "bbc", "reuters", "guardian", "trt", "cnn", "magazine", "newspaper", "post", "new lines", "journal of commerce",
              "خبر", "تسنیم", "ایسنا", "ایرنا", "همشهری", "روزنامه", "مهر", "فارس"]),
    ("book", ["book", "travels", "voyage", "chronicle", "کتاب", "سفرنامه", "تذکره"]),
]


def src_type(s):
    low = s.lower()
    for key, words in SRC_TYPES:
        if any(w in low for w in words):
            return key
    if "*" in s:
        return "book"
    return "web"


HIJRI_AFTER = re.compile(r"^\s*(ق|ش|ه\.?\s?ق|ه\.?\s?ش|هـ|AH|SH)\b")
BCE_AFTER = re.compile(r"^\s*(BCE?\b|B\.C\.|ق\.\s?م|پیش از میلاد|قبل از میلاد)")
GREG_AFTER = re.compile(r"^(\s*[–\-]\s*\d{2,4})?\s*(م(?![\u0600-\u06FF])|میلادی|CE\b|AD\b)")
FA_MONTHS = ("فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند")


def fact_year(text, lang):
    """A Gregorian year for a fact, or None. Hijri years (ق / ش / AH) are skipped."""
    t = to_lat(ed.COMMENT.sub("", text))
    nums = [(m.start(), m.end(), int(m.group())) for m in re.finditer(r"(?<![\d.,/])\d{4}(?![\d.,])", t)]
    def cited(s):  # "(Author, 2005)": a publication year, not an event
        seg = t[:s].rsplit("(", 1)
        return len(seg) == 2 and ")" not in seg[1] and re.search(r"[،,]\s*$", seg[1])
    for s, e, n in nums:
        if BCE_AFTER.match(t[e:]):
            continue
        if GREG_AFTER.match(t[e:]) and 500 <= n <= 2100:
            return n
    for s, e, n in nums:
        if not 1000 <= n <= 2100:
            continue
        after, before = t[e:], t[max(0, s - 12):s]
        if HIJRI_AFTER.match(after) or BCE_AFTER.match(after):
            continue
        if re.match(r"^\s*[–\-]\s*\d{2,4}\s*(ق|ش|AH|SH)\b", after):
            continue
        if cited(s):
            continue
        if re.match(r"^(\s*[–\-]\s*\d{2,4})?\s*\([^)]*\d{4}", after):  # a Solar Hijri year with its Gregorian equivalent in parentheses
            continue
        if any(mo in before for mo in FA_MONTHS):
            continue
        if lang == "fa" and 1300 <= n <= 1450 and re.search(r"\d{4}\s*(ش|ه\.?\s?ش)", t):
            continue
        return n
    return None


def research_parts(ctx, md, info):
    out = []
    pre, secs = split_sections(md)
    L = ctx.L
    facts = []
    fs = find_section(secs, K["facts"])
    if fs:
        tabs = md_tables(fs[1])
        if tabs:
            head = tabs[0][0]
            ci = col(head, ["#", "id", "شماره"], 0)
            cf = col(head, ["fact", "claim", "واقعیت", "فکت", "ادعا"], 1)
            cs = col(head, ["source", "منبع"], 2)
            cc = col(head, ["confidence", "اطمینان", "conf"], None)
            ctype = col(head, ["type", "نوع"], None)
            for r in tabs[0][1:]:
                if not any(r):
                    continue
                facts.append({"id": cell(r, ci), "fact": cell(r, cf), "src": cell(r, cs),
                              "c": conf_key(cell(r, cc)) if cc is not None else "na", "type": cell(r, ctype)})
    info["facts"] = facts
    src_sec = find_section(secs, ["source", "منابع"], exclude=["type"])
    info["sources"] = len(list_items(src_sec[1])) if src_sec else 0
    gaps = find_section(secs, K["gaps"])
    info["gaps"] = len(list_items(gaps[1])) if gaps else 0

    summ = find_section(secs, K["summary"])
    if summ and summ[1].strip():
        info.setdefault("summary", plain(summ[1]).splitlines()[0] if plain(summ[1]) else "")
        out.append(("summary", L["summary"], f'<div class="card lead">{md_html(summ[1])}</div>', False))

    # timeline
    dated = []
    for f in facts:
        y = fact_year(f["fact"], ctx.lang)
        if y:
            dated.append((y, f))
    if len(dated) >= 3:
        dated.sort(key=lambda x: x[0])
        cents = []
        for y, _ in dated:
            c = y // 100 + 1
            if c not in cents:
                cents.append(c)
        colors = {c: f"var(--c{i % 6 + 1})" for i, c in enumerate(cents)}
        def _ord(c):
            if ctx.lang != "en":
                return ctx.num(c)
            suf = "th" if 10 <= c % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(c % 10, "th")
            return f"{c}{suf}"
        cent_lab = {c: L["century"].format(n=_ord(c)) for c in cents}
        legend = "".join(f'<span><i style="background:{colors[c]}"></i>{esc(cent_lab[c])}</span>' for c in cents)
        lis = []
        for y, f in dated:
            c = y // 100 + 1
            pill = f' <span class="pill c-{f["c"]}">{esc(L[f["c"]])}</span>' if f["c"] in ("md", "lo") else ""
            lis.append(f'<li><span class="yr">{esc(ctx.num(y))}</span><span class="dot" style="background:{colors[c]}"></span>'
                       f'<span>{inline(first_sentence(f["fact"]))}{pill}<br><span class="era">{esc(cent_lab[c])}</span></span></li>')
        out.append(("timeline", L["timeline"], f'<p class="note">{esc(L["timeline_note"])}</p><div class="legend">{legend}</div><ol class="tl">{"".join(lis)}</ol>', True))

    # confidence + source types
    if facts:
        counts = {k: sum(1 for f in facts if f["c"] == k) for k in ("hi", "md", "lo", "na")}
        total = len(facts)
        styles = {"hi": "background:var(--hi);color:#fff", "md": "background:var(--md);color:var(--ink)",
                  "lo": "background:var(--bad);color:#fff", "na": "background:var(--line);color:var(--ink)"}
        segs = "".join(f'<div style="flex:{n};{styles[k]}" data-tip="{esc(ctx.num(n))} {esc(L["facts_n"])} · {esc(L[k])}" title="{esc(L[k])}: {esc(ctx.num(n))}">{esc(ctx.num(n))}</div>'
                       for k, n in counts.items() if n)
        legend = "".join(f'<span><i style="{styles[k].split(";")[0]}"></i>{esc(L[k])} ({esc(ctx.num(n))})</span>' for k, n in counts.items() if n)
        conf_html = (f'<div class="card"><h3>{esc(L["confidence"])} ({esc(ctx.num(total))})</h3>'
                     f'<div class="sbar" role="img" aria-label="{esc(L["confidence"])}">{segs}</div><div class="legend">{legend}</div>'
                     + data_table(ctx, [L["col_conf"], L["count"], L["share"]],
                                  [[L[k], ctx.num(n), ctx.pct(n / total * 100)] for k, n in counts.items() if n]) + "</div>")
        types = {}
        for f in facts:
            t = clean_title(f["type"]) if f["type"] else L[src_type(f["src"])]
            types[t] = types.get(t, 0) + 1
        trows = sorted(types.items(), key=lambda x: -x[1])
        src_html = (f'<div class="card"><h3>{esc(L["srctype"])}</h3>'
                    + bar_rows(ctx, [(t, n, f"{ctx.num(n)} {L['facts_n']}") for t, n in trows])
                    + data_table(ctx, [L["col_source"], L["count"]], [[t, ctx.num(n)] for t, n in trows]) + "</div>")
        out.append(("confidence", L["conf_title"], f'<div class="grid2">{conf_html}{src_html}</div>', False))

        # fact table
        btns = [f'<button type="button" data-conf="all" aria-pressed="true">{esc(L["all"])} ({esc(ctx.num(total))})</button>']
        for k in ("hi", "md", "lo"):
            if counts[k]:
                btns.append(f'<button type="button" data-conf="{k}" aria-pressed="false">{esc(L[k])} ({esc(ctx.num(counts[k]))})</button>')
        rows = []
        for f in facts:
            rows.append(f'<tr data-c="{f["c"]}"><td class="n" data-l="#">{inline(f["id"])}</td><td data-l="{esc(L["col_fact"])}">{inline(f["fact"])}</td>'
                        f'<td data-l="{esc(L["col_source"])}">{inline(f["src"])}</td>'
                        f'<td data-l="{esc(L["col_conf"])}"><span class="pill c-{f["c"]}">{esc(L[f["c"]])}</span></td></tr>')
        table = (f'<div class="tools">{"".join(btns)}<input id="factSearch" type="search" placeholder="{esc(L["search"])}" aria-label="{esc(L["search"])}"></div>'
                 f'<div class="scroll"><table class="stack" id="factTable"><thead><tr><th>#</th><th>{esc(L["col_fact"])}</th><th>{esc(L["col_source"])}</th>'
                 f'<th>{esc(L["col_conf"])}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
        out.append(("facts", L["keyfacts"], table, True))

    ang = find_section(secs, K["angles"])
    if ang:
        cards = []
        for it in list_items(ang[1]):
            head = it[0]
            m = re.match(r"\*\*(.+?)\*\*:?\s*(.*)", head)
            title, rest = (m.group(1).rstrip(":"), m.group(2)) if m else ("", head)
            rec = re.search(r"recommend|پیشنهاد", " ".join(it), re.I)
            sub = "".join("<li>" + inline(re.sub(r"^[-*•]\s+", "", x)) + "</li>" for x in it[1:])
            cards.append(f'<div class="card{" rec" if rec else ""}">' + (f'<div class="rec-tag">{esc(L["rec_angle"])}</div>' if rec else "")
                         + (f"<h3>{inline(title)}</h3>" if title else "") + f"<p>{inline(rest)}</p>"
                         + (f'<ul class="note">{sub}</ul>' if sub else "") + "</div>")
        if cards:
            out.append(("angles", L["angles"], f'<div class="cards">{"".join(cards)}</div>', False))

    story_html = ""
    st = find_section(secs, K["stories"])
    if st:
        cards = []
        for it in list_items(st[1]):
            m = re.match(r"\*\*(.+?)\*\*:?\s*(.*)", " ".join(it))
            title, rest = (m.group(1).rstrip(":"), m.group(2)) if m else ("", " ".join(it))
            cards.append('<div class="card">' + (f"<h3>{inline(title)}</h3>" if title else "") + f"<p>{inline(rest)}</p></div>")
        story_html = f'<div class="cards">{"".join(cards)}</div>' if cards else ""
    qs = find_section(secs, K["quotes"])
    quote_html = ""
    if qs:
        bq = []
        for it in list_items(qs[1]):
            txt = " ".join(it)
            parts = re.split(r"\s+[—–]\s+", txt, maxsplit=1)
            foot = f"<footer class='note'>{inline(parts[1])}</footer>" if len(parts) > 1 else ""
            bq.append(f"<blockquote><p>{inline(parts[0])}</p>{foot}</blockquote>")
        quote_html = "".join(bq)
    if story_html or quote_html:
        inner = story_html + \
                (f'<h3 style="margin-top:22px">{esc(L["quotes"])}</h3>{quote_html}' if quote_html else "")
        out.append(("stories", L["stories"] if story_html else L["quotes"], inner, True))
    db = find_section(secs, K["debates"])
    gp = find_section(secs, K["gaps"])
    if db or gp:
        inner = '<div class="grid2">'
        if db:
            inner += f'<div><h3>{esc(L["debates"])}</h3>{md_html(db[1])}</div>'
        if gp:
            inner += f'<div><h3>{esc(L["gaps"])}</h3>{md_html(gp[1])}</div>'
        out.append(("debates", L["debates"] if db else L["gaps"], inner + "</div>", False))
    if src_sec and src_sec[1].strip():
        out.append(("sources", L["src_list"], f'<div class="card" style="font-size:14px">{md_html(src_sec[1])}</div>', True))
    return out


def seg_minutes(c):
    c = to_lat(c)
    m = re.search(r"(\d+):(\d{2})\s*[–—\-]+\s*~?\s*(\d+):(\d{2})", c)
    if m:
        a = int(m.group(1)) * 60 + int(m.group(2))
        b = int(m.group(3)) * 60 + int(m.group(4))
        return max(0.0, (b - a) / 60)
    m = re.search(r"(\d+):(\d{2})", c)
    if m:
        return int(m.group(1)) + int(m.group(2)) / 60
    m = re.search(r"(\d+(?:\.\d+)?)\s*(min|m\b|دقیقه|')", c, re.I)
    if m:
        return float(m.group(1))
    m = re.fullmatch(r"\s*~?\s*(\d+(?:\.\d+)?)\s*", c)
    return float(m.group(1)) if m else None


def outline_part(ctx, md, has_script):
    L = ctx.L
    pre, secs = split_sections(md)
    parts = []
    h1 = re.search(r"^#\s+(.+)$", md, re.M)
    title = clean_title(h1.group(1)) if h1 else L["outline_t"]
    if "—" in title:
        title = title.split("—", 1)[1].strip() or title
    approved = has_script or bool(re.search(r"gate\s*b[^\n]{0,40}approved|approved[^\n]{0,30}gate\s*b", md, re.I))
    gate = (f'<div class="gate ok"><span class="badge ok">✓ {esc(L["approved"])}</span><span>{esc(L["gate_ok"])}</span></div>' if approved else
            f'<div class="gate"><span class="badge">{esc(L["awaiting"])}</span><span>{esc(L["gate_wait"])}</span></div>')
    parts.append(gate)
    am = re.search(r"^\*\*[^*\n]{1,30}\*\*:?\s*(.+)$", pre, re.M)
    if am:
        parts.append(f'<p class="lead">{inline(am.group(0))}</p>')
    # run of show
    segs = []
    rs = find_section(secs, K["runshow"])
    tabs = md_tables(rs[1]) if rs else []
    if not tabs:
        tabs = [t for t in md_tables(md) if col(t[0], ["time", "زمان", "duration", "مدت", "length"]) is not None]
    if tabs:
        t = tabs[0]
        ct = col(t[0], ["time", "زمان", "duration", "مدت", "length", "min", "دقیقه"])
        cn = col(t[0], ["segment", "section", "part", "بخش", "title", "عنوان"], 1 if len(t[0]) > 1 else 0)
        for r in t[1:]:
            mins = seg_minutes(cell(r, ct)) if ct is not None else None
            name = clean_title(cell(r, cn))
            if name and mins is not None:
                segs.append((name, mins, cell(r, ct)))
    det = find_section(secs, K["details"])
    subs = split_sections(det[1], 3)[1] if det else []
    if not segs and subs:
        for st, sb in subs:
            m = re.search(r"~\s*([0-9۰-۹]+:[0-9۰-۹]{2})", st)
            if m:
                segs.append((clean_title(re.sub(r"\(.*", "", st)), seg_minutes(m.group(1)), m.group(1)))
    if segs and sum(s[1] for s in segs) > 0:
        total = sum(s[1] for s in segs)
        blocks = []
        for i, (n, mn, raw) in enumerate(segs):
            tip = f"{n} · {ctx.mmss(mn * 60)}"
            blocks.append(f'<div style="flex:{max(mn, 0.01):.3f};background:var(--c{i % 6 + 1})" data-tip="{esc(tip)}" title="{esc(tip)}">'
                          f'{esc(ctx.num(i + 1)) if mn / total > 0.03 else ""}</div>')
        lab = f'<div class="runlab"><span>{esc(ctx.mmss(0))}</span><span>{esc(ctx.mmss(total * 60))}</span></div>'
        legend = "".join(f'<span><i style="background:var(--c{i % 6 + 1})"></i>{esc(ctx.num(i + 1))}. {esc(n)}</span>' for i, (n, _, _) in enumerate(segs))
        parts.append(f'<div class="card"><h3>{esc(L["runshow"])} · {esc(ctx.mmss(total * 60))}</h3>'
                     f'<div class="run" role="img" aria-label="{esc(L["runshow"])}">{"".join(blocks)}</div>{lab}<div class="legend">{legend}</div>'
                     + data_table(ctx, ["#", L["segment"], L["length"]], [[ctx.num(i + 1), n, ctx.mmss(mn * 60)] for i, (n, mn, _) in enumerate(segs)])
                     + "</div>")
    hk = find_section(secs, K["hooks"])
    if hk:
        cards = []
        for i, it in enumerate(list_items(hk[1])):
            txt = " ".join(it)
            rec = re.search(r"recommend|پیشنهاد", txt, re.I)
            cards.append(f'<div class="card{" rec" if rec else ""}">' + (f'<div class="rec-tag">{esc(L["recommended"])}</div>' if rec else "")
                         + f"<p>{inline(txt)}</p></div>")
        if cards:
            parts.append(f'<h3 style="margin-top:22px">{esc(L["hooks"])}</h3><div class="cards">{"".join(cards)}</div>')
    if subs:
        cards = []
        for st, sb in subs:
            m = re.search(r"\(([^)]*)\)", st)
            chip = f'<div class="t">{inline(m.group(1))}</div>' if m else ""
            cards.append(f'<div class="card seg"><h3>{inline(clean_title(re.sub(r"[(].*?[)]", "", st)))}</h3>{chip}{md_html(sb)}</div>')
        parts.append(f'<h3 style="margin-top:22px">{esc(L["segments"])}</h3><div class="cards">{"".join(cards)}</div>')
    elif tabs:
        parts.append(table_html(tabs[0]))
    lo = find_section(secs, K["leftout"])
    if lo:
        parts.append(f'<h3 style="margin-top:22px">{esc(L["leftout"])}</h3>{md_html(lo[1])}')
    return title, approved, "".join(parts), segs


def brief_target(brief, outline):
    for src in (brief, outline):
        v = field(src or "", "Target length") or field(src or "", "مدت هدف")
        if v:
            m = re.search(r"(\d+(?:\.\d+)?)", to_lat(v))
            if m:
                return float(m.group(1))
    if outline:
        m = re.search(r"(?:target|مدت هدف)[^\n]{0,20}?([0-9۰-۹]+)\s*(?:min|دقیقه)", outline, re.I)
        if m:
            return float(to_lat(m.group(1)))
    return None


def script_part(ctx, md, wpm, music):
    L = ctx.L
    blocks = ed.parse(md, ["Writer's notes", "یادداشت‌های نویسنده"])
    fa = bool(FA_CHARS.search(md))
    wpm = wpm or (120 if fa else 140)
    segs, cur, speakers = [], None, []
    for b in blocks:
        if b[0] == "section":
            cur = {"name": b[1], "blocks": [], "words": 0, "timing": ""}
            segs.append(cur)
            continue
        if cur is None:
            if b[0] in ("h1", "h2", "p", "quote", "hr"):
                continue
            cur = {"name": "", "blocks": [], "words": 0, "timing": ""}
            segs.append(cur)
        if b[0] == "timing":
            cur["timing"] = b[1]
            continue
        if b[0] == "speech" and not b[1]:
            # a label used fewer than three times (often the guest) arrives as a continuation line
            m = re.match(r"^\**([A-Z][A-Z0-9 .'\-]{0,23}|[^\s:*\[\]()]{1,24})\**:\**\s+(.+)$", ed.tokens_text(b[2]))
            if m and (m.group(1).isupper() or m.group(1) in speakers):
                b = ("speech", m.group(1), ed.inline_tokens(m.group(2), True))
        if b[0] == "speech":
            cur["words"] += len(ts.words(ed.tokens_text(b[2])))
            if b[1] and b[1] not in speakers:
                speakers.append(b[1])
        cur["blocks"].append(b)
    if not segs:
        return None
    colors = ["var(--c1)", "var(--c2)", "var(--c3)", "var(--c4)", "var(--c5)", "var(--c6)"]
    spk_color = {s: colors[i % len(colors)] for i, s in enumerate(speakers)}
    html_segs, run = [], 0.0
    for i, s in enumerate(segs):
        sec = s["words"] / wpm * 60
        run += sec
        chip = f'⏱ {ctx.digits(s["timing"])}' if s["timing"] else f'⏱ {ctx.mmss(sec)} · {ctx.num(s["words"])} {L["words"]}'
        body = []
        for b in s["blocks"]:
            k = b[0]
            if k == "speech":
                who = f'<b class="who" style="color:{spk_color.get(b[1], "var(--pri)")}">{esc(b[1])}:</b> ' if b[1] else ""
                body.append(f'<p class="sp">{who}{ed.h_inline(b[2])}</p>')
            elif k == "cue":
                body.append(f'<div class="cue">[{esc(b[1])}]</div>')
            elif k == "section":
                body.append(f'<div class="sec">{esc(b[1])}</div>')
            elif k in ("p", "quote"):
                body.append(f"<p>{ed.h_inline(b[1])}</p>")
            elif k in ("li", "ol"):
                body.append(f'<p style="margin-inline-start:{1 + b[2]}em">{"• " if k == "li" else ""}{ed.h_inline(b[1])}</p>')
            elif k in ("h1", "h2", "h3", "h4"):
                body.append(f"<h4>{ed.h_inline(b[1])}</h4>")
            elif k == "table":
                rows = [[ed.tokens_text(c) for c in r] for r in b[1]]
                body.append(table_html(rows))
            elif k == "code":
                body.append(f'<pre class="code">{esc(b[1])}</pre>')
        name = s["name"] or "—"
        html_segs.append(f'<details class="sseg"{" open" if i == 0 else ""}><summary><span>{esc(name)}</span><span class="chip">{esc(chip)}</span></summary>'
                         f'<div class="sbody">{"".join(body)}</div></details>')
    legend = ""
    if speakers:
        legend = f'<div class="legend"><b>{esc(L["speakers"])}:</b>' + "".join(
            f'<span><i style="background:{spk_color[s]}"></i>{esc(s)}</span>' for s in speakers) + "</div>"
    words = sum(s["words"] for s in segs)
    return {"html": legend + f'<div class="script">{"".join(html_segs)}</div>', "words": words, "wpm": wpm,
            "seconds": words / wpm * 60 + music, "segs": segs, "music": music}


def runtime_part(ctx, sc, target_min):
    L = ctx.L
    rt = sc["seconds"] / 60
    rows = [(L["runtime_l"], rt, f'{L["runtime_l"]}: {ctx.mmss(sc["seconds"])}', ctx.mmss(sc["seconds"]))]
    verdict = ""
    if target_min:
        rows.append((L["target_l"], target_min, f'{L["target_l"]}: {ctx.mmss(target_min * 60)}', ctx.mmss(target_min * 60)))
        d = (rt - target_min) / target_min * 100
        if abs(d) <= 10:
            verdict = f'<span class="badge ok">✓ {esc(L["within"])}</span>'
        else:
            verdict = f'<span class="badge bad">{esc(ctx.pct(abs(d)))} {esc(L["over"] if d > 0 else L["under"])}</span>'
    maxv = max(r[1] for r in rows) * 1.1
    over = bool(target_min and rt > target_min * 1.1)
    out = bar_rows(ctx, [(r[0], r[1], r[2], over and r[0] == L["runtime_l"], r[3]) for r in rows], maxv, "",
                   {L["runtime_l"]: target_min} if target_min else None)
    note = L["runtime_note"].format(w=ctx.num(sc["words"]), wpm=ctx.num(sc["wpm"]), m=ctx.num(sc["music"]))
    table = data_table(ctx, [L["segment"], L["words"], L["length"]],
                       [[s["name"] or "—", ctx.num(s["words"]), ctx.mmss(s["words"] / sc["wpm"] * 60)] for s in sc["segs"]])
    return f'<div class="card"><p>{verdict}</p>{out}<p class="note" style="margin-top:10px">{esc(note)}</p>{table}</div>'


def status_key(s):
    low = clean_title(s).lower()
    if any(k in low for k in ("remov", "cut", "حذف")):
        return "del"
    if any(k in low for k in ("correct", "soften", "fix", "chang", "rewr", "اصلاح", "ملایم", "تغییر")):
        return "chg"
    if any(k in low for k in ("unverif", "not verif", "unconfirm", "open", "تأییدنشده", "تأیید نشده", "نامطمئن", "باز")):
        return "warn"
    if any(k in low for k in ("verif", "confirm", "ok", "تأیید", "درست")):
        return "ok"
    return "warn"


def edit_part(ctx, md):
    L = ctx.L
    pre, secs = split_sections(md)
    verdict = "NEEDS REVISION" if re.search(r"NEEDS\s+REVISION", md) else ("READY" if re.search(r"\bREADY\b", md) else "")
    parts = []
    if verdict:
        parts.append(f'<p><b>{esc(L["verdict"])}:</b> <span class="badge {"ok" if verdict == "READY" else "bad"}">{esc(verdict)}</span></p>')
    for ln in pre.splitlines():
        if ln.startswith("**") and verdict not in ln:
            parts.append(f'<p class="note">{inline(ln)}</p>')
    bl = find_section(secs, K["blocking"])
    if bl and bl[1].strip():
        parts.append(f'<div class="card" style="margin-bottom:16px"><h3>{esc(L["blocking"])}</h3>{md_html(bl[1])}</div>')
    fc = find_section(secs, K["factcheck"])
    used = {bl[0] if bl else None}
    if fc:
        used.add(fc[0])
        tabs = md_tables(fc[1])
        if tabs:
            t = tabs[0]
            cs = col(t[0], ["status", "verdict", "result", "وضعیت", "نتیجه"], 1 if len(t[0]) > 1 else None)
            keys = [status_key(cell(r, cs)) for r in t[1:]]
            names = {"ok": "✓", "chg": "±", "del": "✕", "warn": "?"}
            stv = {"ok": "var(--good)", "chg": "var(--acc)", "del": "var(--bad)", "warn": "#f2c94c"}
            cnt = {k: keys.count(k) for k in ("ok", "chg", "del", "warn") if keys.count(k)}
            # label each status group with the first status text seen for it
            lab = {}
            for k, r in zip(keys, t[1:]):
                lab.setdefault(k, clean_title(re.split(r"[(؛;,،]", cell(r, cs))[0]) or names[k])
            segs = "".join(f'<div style="flex:{n};background:{stv[k]};color:{"#1d1d1d" if k == "warn" else "#fff"}" data-tip="{esc(lab[k])}: {esc(ctx.num(n))}" title="{esc(lab[k])}">{esc(ctx.num(n))}</div>'
                           for k, n in cnt.items())
            legend = "".join(f'<span><i style="background:{stv[k]}"></i>{esc(lab[k])} ({esc(ctx.num(n))})</span>' for k, n in cnt.items())

            def cfn(i, c, keys=keys):
                if i == cs:
                    return f'<span class="pill s-{status_key(c)}">{inline(c)}</span>'
                return inline(c)
            parts.append(f'<h3>{esc(L["factcheck"])} · {esc(ctx.num(len(keys)))} {esc(L["claims"])}</h3>'
                         f'<div class="sbar" role="img" aria-label="{esc(L["factcheck"])}">{segs}</div><div class="legend">{legend}</div>'
                         + data_table(ctx, [L["status"], L["count"]], [[lab[k], ctx.num(n)] for k, n in cnt.items()])
                         + f'<div style="margin-top:12px">{table_html(t, cell_fn=cfn)}</div>')
    rest = [(t, b) for t, b in secs if t not in used and b.strip()]
    if rest:
        inner = "".join(f"<h3>{inline(clean_title(t))}</h3>{md_html(b)}" for t, b in rest)
        parts.append(f'<details class="pk" style="margin-top:16px"><summary>{esc(L["more_edit"])}</summary><div class="pkb">{inner}</div></details>')
    return verdict, "".join(parts)


def release_part(ctx, md, info):
    L = ctx.L
    pre, secs = split_sections(md)
    out = []
    for t, b in secs:
        if not b.strip():
            continue
        title = clean_title(t)
        low = title.lower()
        inner = ""
        if any(k in low for k in K["titles"]) and "youtube" not in low and "یوتیوب" not in low:
            tabs = md_tables(b)
            rec = re.search(r"(?:recommend\w*|پیشنهاد)\D{0,30}?([0-9۰-۹]+)", b, re.I)
            recn = to_lat(rec.group(1)) if rec else None
            titles = []
            if tabs:
                tt = tabs[0]
                ct = col(tt[0], ["title", "عنوان"], 1 if len(tt[0]) > 1 else 0)
                ci = col(tt[0], ["#"], None)
                for r in tt[1:]:
                    titles.append((to_lat(cell(r, ci)).strip() if ci is not None else str(len(titles) + 1), cell(r, ct), [c for j, c in enumerate(r) if j not in (ct, ci)]))
            else:
                for n, it in enumerate(list_items(b)):
                    raw = " ".join(it)
                    bold = re.match(r"^\s*\*\*(.+?)\*\*\s*(.*)$", raw)
                    if bold:
                        main, note = bold.group(1), bold.group(2)
                    else:
                        main, _, note = raw.partition(" — ")
                    note = re.sub(r"^[\s—–\-:]+", "", note)
                    titles.append((str(n + 1), main.strip(), [note] if note else []))
                    if recn is None and re.search(r"recommend|پیشنهاد", note, re.I):
                        recn = str(n + 1)
            cards = []
            for n, tt_, extra in titles:
                isrec = recn is not None and n == recn
                if isrec:
                    info.setdefault("rec_title", plain(tt_))
                cards.append('<div class="postc"' + (' style="border:2px solid var(--acc)"' if isrec else "") + '><div class="ph"><span>'
                             + (f'<span class="rec-tag">{esc(L["recommended"])} · </span>' if isrec else "")
                             + f'<b>{inline(tt_)}</b> <span class="note">{" · ".join(inline(e) for e in extra)}</span></span>{copy_block(ctx, plain(tt_))}</div></div>')
            if titles:
                info.setdefault("first_title", plain(titles[0][1]))
            rest = re.sub(r"^\s*\|.*$", "", b, flags=re.M)
            inner = "".join(cards) + md_html(rest)
        else:
            inner = md_html(b, code_hook=lambda text, label: post_card(ctx, text, label, None), heading=title)
            if any(k in low for k in ("short description", "توضیح کوتاه")):
                info.setdefault("short", plain(b).splitlines()[0] if plain(b) else "")
        out.append(f'<details class="pk" open><summary><span>{inline(title)}</span>{copy_block(ctx, plain(b))}</summary><div class="pkb">{inner}</div></details>')
    head = md_html("\n".join(ln for ln in pre.splitlines() if not ln.startswith("# ")))
    return head + f'<div class="pks">{"".join(out)}</div>'


PLATFORMS = [
    (["threads"], "Threads", 500, False),
    (["thread", "رشته"], "X", 280, True),
    (["x/twitter", "twitter", "توییتر", "تویتر"], "X", 280, True),
    (["slide", "اسلاید"], "Instagram slide", 120, False),
    (["instagram", "اینستاگرام", "اینستا"], "Instagram", 2200, False),
    (["linkedin", "لینکدین"], "LinkedIn", 3000, False),
    (["telegram", "تلگرام"], "Telegram", 4096, False),
    (["bluesky"], "Bluesky", 300, False),
    (["community", "کامیونیتی"], "YouTube Community", 1000, False),
    (["shorts title"], "YouTube Shorts title", 100, False),
    (["youtube", "یوتیوب"], "YouTube", 5000, False),
    (["tiktok", "تیک‌تاک", "تیک تاک", "تیکتاک"], "TikTok", 2200, False),
]


def platform_of(label):
    low = (label or "").lower()
    for keys, name, limit, xw in PLATFORMS:
        if any(k in low for k in keys):
            return name, limit, xw
    if re.search(r"(^|[\s(·—\-])x($|[\s)·—\-])", low):
        return "X", 280, True
    return None, None, False


def post_card(ctx, text, label, posts):
    L = ctx.L
    name, limit, xw = platform_of(label)
    n = ts.x_weight(text) if xw else len(text)
    pid = ctx.uid("post")
    meter, cnt = "", f'{ctx.num(len(text))} {L["chars"]}'
    if limit:
        over = n > limit
        cnt = f'{ctx.num(n)}/{ctx.num(limit)} {L["xw"] if xw else L["chars"]}'
        meter = f'<div class="meter" data-tip="{esc(cnt)}" title="{esc(cnt)}"><div class="{"over" if over else ""}" style="width:{min(100, n / limit * 100):.1f}%"></div></div>'
        if name == "Instagram":
            first = text.strip().splitlines()[0] if text.strip() else ""
            cnt += f' · {L["first_line"]} {ctx.num(len(first))}/{ctx.num(125)}'
        if posts is not None:
            posts.append((label or name, name, n, limit, xw))
    return (f'<div class="postc"><div class="ph"><b>{esc(label or L["post"])}</b>'
            f'<button type="button" class="cp" data-copy="{pid}">{esc(L["copy"])}</button></div>'
            f'<pre class="post" id="{pid}" dir="auto">{esc(text)}</pre>{meter}<span class="cnt">{esc(cnt)}</span></div>')


def schedule_html(ctx, body):
    tabs = md_tables(body)
    if not tabs:
        return md_html(body)
    t = tabs[0]
    days, order = {}, []
    for r in t[1:]:
        d = cell(r, 0)
        if d not in days:
            days[d] = []
            order.append(d)
        days[d].append(" — ".join(c for c in r[1:] if c))
    cards = "".join(f'<div class="card day"><h3>{inline(d)}</h3><ul>{"".join(f"<li>{inline(x)}</li>" for x in days[d])}</ul></div>' for d in order)
    rest = re.sub(r"^\s*\|.*$", "", body, flags=re.M)
    return f'<div class="days">{cards}</div>' + md_html(rest)


def social_part(ctx, md):
    L = ctx.L
    pre, secs = split_sections(md)
    posts, out, sched = [], [], None
    for t, b in secs:
        title = clean_title(t)
        if any(k in title.lower() for k in K["schedule"]) and md_tables(b):
            sched = (title, b)
            continue
        if not b.strip():
            continue
        inner = md_html(b, code_hook=lambda text, label, t=title: post_card(ctx, text, label or t, posts), heading=title)
        out.append(f'<details class="pk" open><summary>{inline(title)}</summary><div class="pkb">{inner}</div></details>')
    chart = ""
    if posts:
        def short(lab, nm):
            last = lab.split(" · ")[-1].rstrip(":")
            return last if not nm or nm.lower() in last.lower() else f"{nm} · {last}"
        rows = [(short(lab, nm), n, f"{lab}: {ctx.num(n)}/{ctx.num(lim)}", n > lim) for lab, nm, n, lim, xw in posts]
        rows_pct = [(r[0], int(round(r[1] / p[3] * 100)), r[2], r[3]) for r, p in zip(rows, posts)]
        chart = (f'<div class="card" style="margin-bottom:16px"><h3>{esc(L["limits"])}</h3>'
                 + bar_rows(ctx, rows_pct, 100, "٪" if ctx.lang == "fa" else "%")
                 + data_table(ctx, [L["post"], L["count"], L["limit"], L["share"]],
                              [[lab, ctx.num(n), ctx.num(lim), ctx.pct(n / lim * 100)] for lab, nm, n, lim, xw in posts]) + "</div>")
    head = md_html("\n".join(ln for ln in pre.splitlines() if not ln.startswith("# ")))
    return chart + head + f'<div class="pks">{"".join(out)}</div>', sched, len(posts)


def video_plan_html(ctx, raw):
    try:
        data = json.loads(raw)
    except ValueError:
        return f'<pre class="code">{esc(raw[:20000])}</pre>'
    out = []
    if isinstance(data, dict):
        simple = [(k, v) for k, v in data.items() if isinstance(v, (str, int, float, bool))]
        if simple:
            out.append("<ul>" + "".join(f"<li><b>{esc(k)}:</b> {esc(v)}</li>" for k, v in simple) + "</ul>")
        lists = [(k, v) for k, v in data.items() if isinstance(v, list) and v and all(isinstance(x, dict) for x in v)]
    elif isinstance(data, list) and data and all(isinstance(x, dict) for x in data):
        lists = [("items", data)]
    else:
        lists = []
    for k, v in lists:
        keys = []
        for x in v:
            for kk, vv in x.items():
                if kk not in keys and isinstance(vv, (str, int, float)) and len(keys) < 6:
                    keys.append(kk)
        rows = [keys] + [[str(x.get(kk, "")) for kk in keys] for x in v]
        out.append(f"<h3>{esc(k)}</h3>" + table_html([[c.replace("|", "/") for c in r] for r in rows]))
    out.append(f'<details class="data"><summary>JSON</summary><pre class="code">{esc(json.dumps(data, ensure_ascii=False, indent=2)[:40000])}</pre></details>')
    return "".join(out)


def exports_html(ctx, folder, out_path):
    ex = Path(folder) / "exports"
    if not ex.is_dir():
        return ""
    files = sorted([p for p in ex.iterdir() if p.suffix.lower() in (".docx", ".pdf")], key=lambda p: (p.stem, p.suffix))
    if not files:
        return ""
    groups = {}
    for p in files:
        groups.setdefault(p.stem, []).append(p)
    cards = []
    for stem, ps in groups.items():
        btns = []
        for p in ps:
            try:
                href = quote(os.path.relpath(p.resolve(), out_path.resolve().parent).replace(os.sep, "/"))
            except ValueError:
                href = p.resolve().as_uri()
            kind = "Word" if p.suffix.lower() == ".docx" else "PDF"
            btns.append(f'<a class="btn" href="{esc(href)}" download>{kind} ⬇</a>')
        cards.append(f'<div class="dl"><div><h3>{esc(stem)}</h3><p class="note" style="margin:0">{esc(ctx.L["downloads_note"])}</p></div><div class="dlb">{"".join(btns)}</div></div>')
    return '<div style="display:grid;gap:10px">' + "".join(cards) + "</div>"


def font_css(out_path, embed):
    rules = []
    for f in sorted(FONT_DIR.glob("*.ttf")) if FONT_DIR.is_dir() else []:
        m = re.match(r"(.+)-(\d{3})$", f.stem)
        if not m:
            continue
        fam, wt = m.group(1), m.group(2)
        if embed:
            url = "data:font/ttf;base64," + base64.b64encode(f.read_bytes()).decode()
        else:
            try:
                url = quote(os.path.relpath(f, out_path.resolve().parent).replace(os.sep, "/"))
            except ValueError:
                url = f.as_uri()
        rules.append(f"@font-face{{font-family:'{fam}Local';font-weight:{wt};font-style:normal;font-display:swap;"
                     f"src:local('{fam}'),url('{url}') format('truetype')}}")
    return "\n".join(rules)


HERO_SVG = """<svg viewBox="0 0 320 300" role="img" aria-label="{label}" xmlns="http://www.w3.org/2000/svg">
<circle cx="160" cy="140" r="118" fill="var(--hero-step)"/>
<g fill="none" stroke="var(--acc-hero)" stroke-width="6" stroke-linecap="round" opacity=".85">
<path d="M58 110v60M78 92v96M242 92v96M262 110v60"/><path d="M38 128v24M282 128v24" opacity=".6"/></g>
<rect x="122" y="52" width="76" height="132" rx="38" fill="var(--pri-hero)"/>
<g stroke="#ffffff" stroke-opacity=".35" stroke-width="4"><path d="M134 90h52M134 110h52M134 130h52M134 150h52"/></g>
<path d="M106 140c0 34 24 60 54 60s54-26 54-60" fill="none" stroke="var(--hero-ink)" stroke-width="7" stroke-linecap="round"/>
<path d="M160 200v40M126 248h68" stroke="var(--hero-ink)" stroke-width="7" stroke-linecap="round"/>
</svg>"""


# ---------------------------------------------------------------- build

def build(folder, out_path, bible=None, lang=None, wpm=None, music=60, embed_fonts=False):
    folder = Path(folder)
    out_path = Path(out_path)
    texts = {name: read(folder, name) for name, _ in STAGES}
    extras_names = ["08-video-plan.json", "09-blog.md", "10-ad-read.md", "clips.md", "review-report.md", "guest-dossier.md"]
    extras = {n: read(folder, n) for n in extras_names}
    if not any(texts.values()) and not any(extras.values()):
        return None
    binfo = bible_info(find_bible(folder, bible))
    all_text = "\n".join(t for t in list(texts.values()) + list(extras.values()) if t)
    lang = lang or binfo["lang"] or ("fa" if ed.is_rtl(all_text) else "en")
    ctx = Ctx(lang)
    L = ctx.L
    info = {}
    sections, warnings = [], []

    def safe(name, fn):
        try:
            return fn()
        except Exception:  # a bad file must never break the page
            warnings.append(f"skipped {name}: {traceback.format_exc(limit=1).strip().splitlines()[-1]}")
            return None

    brief = texts["00-brief.md"] or ""
    # research
    if texts["01-research.md"]:
        parts = safe("research", lambda: research_parts(ctx, texts["01-research.md"], info)) or []
        for sid, title, inner, alt in parts:
            sections.append(section(ctx, sid, title, inner, alt))
    # outline
    outline_state = None
    if texts["02-outline.md"]:
        r = safe("outline", lambda: outline_part(ctx, texts["02-outline.md"], bool(texts["03-script.md"])))
        if r:
            otitle, approved, inner, segs = r
            outline_state = approved
            info["outline_title"] = otitle
            sections.append(section(ctx, "outline", f'{L["outline_t"]}: {otitle}' if otitle != L["outline_t"] else otitle, inner, True))
    # script
    sc = None
    if texts["03-script.md"]:
        sc = safe("script", lambda: script_part(ctx, texts["03-script.md"], wpm, music))
        if sc:
            h1 = re.search(r"^#\s+(.+)$", texts["03-script.md"], re.M)
            info["script_title"] = clean_title(h1.group(1)) if h1 else ""
            sections.append(section(ctx, "script", L["script_t"], sc["html"]))
            target = brief_target(brief, texts["02-outline.md"])
            rt = safe("runtime", lambda: runtime_part(ctx, sc, target))
            if rt:
                sections.append(section(ctx, "runtime", L["runtime_t"], rt, True))
    # edit
    verdict = None
    if texts["04-edit-report.md"]:
        r = safe("edit", lambda: edit_part(ctx, texts["04-edit-report.md"]))
        if r:
            verdict, inner = r
            sections.append(section(ctx, "edit", L["edit_t"], inner))
    # downloads
    dl = safe("exports", lambda: exports_html(ctx, folder, out_path))
    if dl:
        sections.append(section(ctx, "downloads", L["downloads"], dl, True))
    # packaging
    if texts["05-release.md"]:
        inner = safe("release", lambda: release_part(ctx, texts["05-release.md"], info))
        if inner:
            sections.append(section(ctx, "release", L["release_t"], inner, True))
    if texts["06-trailer.md"]:
        inner = safe("trailer", lambda: md_html("\n".join(ln for ln in texts["06-trailer.md"].splitlines() if not ln.startswith("# "))))
        if inner:
            sections.append(section(ctx, "trailer", L["trailer_t"], inner))
    nposts = 0
    if texts["07-social.md"]:
        r = safe("social", lambda: social_part(ctx, texts["07-social.md"]))
        if r:
            inner, sched, nposts = r
            sections.append(section(ctx, "social", L["social_t"], inner, True))
            if sched:
                sh = safe("schedule", lambda: schedule_html(ctx, sched[1]))
                if sh:
                    sections.append(section(ctx, "schedule", L["schedule"], sh))
    # extras
    ex_titles = {"08-video-plan.json": "video", "09-blog.md": "blog", "10-ad-read.md": "ad", "clips.md": "clips",
                 "review-report.md": "review", "guest-dossier.md": "guest"}
    for n in extras_names:
        if extras[n]:
            if n.endswith(".json"):
                inner = safe(n, lambda: video_plan_html(ctx, extras[n]))
            else:
                inner = safe(n, lambda: md_html(extras[n], code_hook=lambda t, lab: post_card(ctx, t, lab, None)))
            if inner:
                sid = ex_titles[n]
                sections.append(section(ctx, sid, L[sid], f'<div class="card">{inner}</div>', len(sections) % 2 == 1))

    # hero
    title = (info.get("rec_title") or info.get("first_title") or field(brief, "Working title")
             or info.get("outline_title") or info.get("script_title") or folder.name)
    lead = info.get("short") or field(brief, "Topic in one sentence") or info.get("summary") or ""
    fmt = field(brief, "Format")
    kick = " · ".join(x for x in [binfo["show"], fmt, ctx.digits(field(brief, "Episode number / season"))] if x)
    figs = []
    if info.get("facts"):
        figs.append((ctx.num(len(info["facts"])), L["facts"]))
    if info.get("sources"):
        figs.append((ctx.num(info["sources"]), L["sources"]))
    if info.get("gaps"):
        figs.append((ctx.num(info["gaps"]), L["open"]))
    if sc:
        figs.append((ctx.mmss(sc["seconds"]), L["runtime_fig"]))
    else:
        tm = brief_target(brief, texts["02-outline.md"])
        if tm:
            figs.append((f'{ctx.num(tm)} {L["minutes"]}', L["target_fig"]))
    if nposts and len(figs) < 4:
        figs.append((ctx.num(nposts), L["posts"]))
    figs_html = "".join(f'<div class="fig"><b>{esc(v)}</b><span>{esc(k)}</span></div>' for v, k in figs[:4])
    # progress row
    steps, found_next = [], False
    for i, (name, key) in enumerate(STAGES):
        have = bool(texts[name])
        cls, sub = ("done", L["done"]) if have else ("todo", L["todo"])
        if key == "outline" and have and outline_state is False:
            cls, sub = "wait", L["awaiting"]
        if key == "edit" and have and verdict:
            sub = verdict
            if verdict != "READY":
                cls = "warn"
        if not have and not found_next and any(texts[n] for n, _ in STAGES[:i]):
            cls, sub, found_next = "next", L["next"], True
        steps.append(f'<li class="st {cls}">{esc(ctx.num(i + 1))}. {esc(L[key])}<small>{esc(sub)}</small></li>')
    for n in extras_names:
        if extras[n]:
            steps.append(f'<li class="st done">{esc(L[ex_titles[n]])}<small>{esc(L["done"])}</small></li>')
    art = HERO_SVG.format(label=esc(title))
    if binfo["logo"]:
        mime = {".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp"}.get(binfo["logo"].suffix.lower(), "image/jpeg")
        art = f'<img class="logo" alt="{esc(binfo["show"] or "logo")}" src="data:{mime};base64,{base64.b64encode(binfo["logo"].read_bytes()).decode()}">'
    hero = (f'<header class="band hero"><div class="wrap"><div>' + (f'<div class="kick">{esc(kick)}</div>' if kick else "")
            + f"<h1>{inline(title)}</h1>" + (f"<p>{inline(lead)}</p>" if lead else "")
            + (f'<div class="figs">{figs_html}</div>' if figs_html else "")
            + f'<ol class="steps" aria-label="{esc(L["progress"])}">{"".join(steps)}</ol></div>{art}</div></header>')
    nav = (f'<nav class="toc" aria-label="{esc(L["sections"])}">' + "".join(f'<a href="#{sid}">{esc(t if len(t) < 28 else t[:26] + "…")}</a>' for sid, t in ctx.nav)
           + f'<span class="sp"></span><button type="button" id="theme">◐ {esc(L["auto"])}</button></nav>')

    cols = binfo["colors"]
    primary = cols[0] if len(cols) > 0 else "#2f6690"
    accent = cols[1] if len(cols) > 1 else "#c8702a"
    bg = cols[2] if len(cols) > 2 and lum(cols[2]) > 0.6 else "#f7f6f3"
    try:
        pal = palette_css(primary, accent, bg)
    except ValueError:
        pal = palette_css("#2f6690", "#c8702a", "#f7f6f3")
    css = (PAGE_ASSETS / "page.css").read_text(encoding="utf-8") if (PAGE_ASSETS / "page.css").is_file() else ""
    js = (PAGE_ASSETS / "page.js").read_text(encoding="utf-8") if (PAGE_ASSETS / "page.js").is_file() else ""
    d = "rtl" if lang == "fa" else "ltr"
    doc = f"""<!DOCTYPE html>
<html lang="{lang}" dir="{d}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="podcast-writer build_page.py">
<title>{esc(plain(title))}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Vazirmatn:wght@400;600;700;800&display=swap">
<style>
{font_css(out_path, embed_fonts)}
{pal}
{css}
</style>
</head>
<body data-copied="{esc(L['copied'])}" data-auto="{esc(L['auto'])}" data-light="{esc(L['light'])}" data-dark="{esc(L['dark'])}">
{hero}
{nav}
<main>
{''.join(sections)}
</main>
<footer class="band pg"><div class="wrap">{esc(L['built'])}</div></footer>
<script>
{js}
</script>
</body>
</html>
"""
    return doc, warnings


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode", help="episode folder (episodes/<slug>)")
    ap.add_argument("--out", help="output file (default: <episode>/episode.html)")
    ap.add_argument("--bible", help="show-bible.md (default: searched in the episode folder and up to three parents)")
    ap.add_argument("--lang", choices=["fa", "en"], help="page language (default: the bible's, else detected)")
    ap.add_argument("--wpm", type=int, help="spoken words per minute (default 120 Persian, 140 English)")
    ap.add_argument("--music", type=int, default=60, help="seconds of music and pauses added to the runtime (default 60)")
    ap.add_argument("--embed-fonts", action="store_true", help="embed the bundled fonts so the page works offline anywhere (larger file)")
    a = ap.parse_args(argv)
    folder = Path(a.episode)
    if not folder.is_dir():
        print(f"not a folder: {folder}", file=sys.stderr)
        return 2
    if a.bible and not Path(a.bible).is_file():
        print(f"bible not found: {a.bible}", file=sys.stderr)
        return 2
    out = Path(a.out) if a.out else folder / "episode.html"
    r = build(folder, out, a.bible, a.lang, a.wpm, a.music, a.embed_fonts)
    if r is None:
        print(f"no episode files (00-brief.md ... 07-social.md) in {folder}", file=sys.stderr)
        return 1
    doc, warnings = r
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    for w in warnings:
        print("warning: " + w, file=sys.stderr)
    print(str(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
