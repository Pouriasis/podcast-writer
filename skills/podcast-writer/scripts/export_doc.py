#!/usr/bin/env python3
"""Export podcast-writer Markdown files to Word (.docx) and PDF.

Standard library only. Handles Persian (right-to-left) and English, the script
notation from references/formats.md, tables, lists and quotes.

  python export_doc.py --episode EPISODE_DIR --files 03-script.md --format both

PDF is printed by a headless Chrome, Edge or Chromium found on the machine.
Outputs go to EPISODE_DIR/exports/.
"""
import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import date
from pathlib import Path

FA = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")
FA_RUN = re.compile(r"([\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF\u200c\u200f]+(?:[\s\u200c.,،؛:!?؟«»()\-–—0-9۰-۹]*[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF\u200c]+)*)")
COMMENT = re.compile(r"<!--.*?-->", re.S)
LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`|\[(?:VERIFY|TODO)[^\]]*\])")
CUE_LINE = re.compile(r"^\[[^\]]+\]$")
TIMING = re.compile(r"^~\s*[0-9۰-۹]{1,2}:[0-9۰-۹]{2}(\s*\([^)]*\))?\s*$")
SECTION_CUE = re.compile(r"^(COLD OPEN|INTRO|OUTRO|SEGMENT|SEG|PART|ACT|BREAK|AD|AD BREAK|MIDROLL|CTA|TEASER|RECAP|CREDITS|END)\b", re.I)
DELIVERY = re.compile(r"^\([^()]{1,30}\)$")
SPEAKER = re.compile(r"^\**([^\s:*\[\]()]{1,24}(?: [^\s:*\[\]()]{1,24}){0,2})\**\s*:\**\s*(.*)$")
DROP_DEFAULT = []


# ---------------------------------------------------------------- parsing

def inline_tokens(text, speaker_line=False):
    """Split text into (string, style-set) tokens."""
    text = LINK.sub(lambda m: f"{m.group(1)} ({m.group(2)})", text)
    out = []
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append((part[2:-2], {"b"}))
        elif part.startswith("`") and part.endswith("`"):
            out.append((part[1:-1], {"code"}))
        elif part.startswith("[VERIFY") or part.startswith("[TODO"):
            out.append((part, {"mark"}))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append((part[1:-1], {"i"}))
        elif speaker_line:
            # short parenthesised delivery cues inside spoken lines: (beat) (laughs) (مکث)
            for p in re.split(r"(\([^()]{1,25}\))", part):
                if p:
                    out.append((p, {"cue"} if re.fullmatch(r"\([^()]{1,25}\)", p) else set()))
        else:
            out.append((part, set()))
    return out


def find_speakers(lines):
    counts = {}
    for ln in lines:
        m = SPEAKER.match(ln.strip())
        if m and m.group(2):
            counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    return {name for name, n in counts.items() if n >= 3}


def parse(md, drop_sections):
    md = COMMENT.sub("", md)
    lines = md.splitlines()
    speakers = find_speakers(lines)
    blocks, i, skipping, in_speech = [], 0, None, False
    drop = [d.strip().lower() for d in drop_sections]
    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        h = re.match(r"^(#{1,4})\s+(.*)$", s)
        if h:
            level = len(h.group(1))
            if skipping is not None and level <= skipping:
                skipping = None
            if any(d in h.group(2).lower() for d in drop):
                skipping = level
                i += 1
                continue
        if skipping is not None:
            i += 1
            continue
        if not s:
            i += 1
            continue
        if s.startswith("```"):
            buf, i = [], i + 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            blocks.append(("code", "\n".join(buf)))
            i += 1
            continue
        if h:
            blocks.append((f"h{len(h.group(1))}", inline_tokens(h.group(2))))
        elif s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                r = lines[i].strip().strip("|")
                if not re.fullmatch(r"[\s:|\-]+", r):
                    rows.append([inline_tokens(c.strip()) for c in r.split("|")])
                i += 1
            blocks.append(("table", rows))
            continue
        elif re.fullmatch(r"-{3,}|\*{3,}|_{3,}", s):
            blocks.append(("hr", None))
        elif s.startswith(">"):
            # in a script, quote lines before the first section cue are working notes for the team
            if not (speakers and not any(bl[0] == "section" for bl in blocks)):
                blocks.append(("quote", inline_tokens(s.lstrip("> ").strip())))
        elif re.match(r"^[-*•]\s+", s):
            indent = (len(raw) - len(raw.lstrip())) // 2
            blocks.append(("li", inline_tokens(re.sub(r"^[-*•]\s+", "", s)), indent))
        elif re.match(r"^([0-9۰-۹]+)[.)]\s+", s):
            indent = (len(raw) - len(raw.lstrip())) // 2
            blocks.append(("ol", inline_tokens(s), indent))
        elif TIMING.match(s):
            blocks.append(("timing", s.lstrip("~ ").strip()))
        elif CUE_LINE.match(s):
            inner = s[1:-1]
            kind = "section" if SECTION_CUE.match(inner) or (":" not in inner and "VERIFY" not in inner and "TODO" not in inner) else "cue"
            blocks.append((kind, inner))
        elif DELIVERY.match(s) and in_speech:
            blocks.append(("cue", s[1:-1]))
            i += 1
            continue
        else:
            m = SPEAKER.match(s)
            if m and m.group(1) in speakers:
                blocks.append(("speech", m.group(1), inline_tokens(m.group(2), True)))
                in_speech = True
                i += 1
                continue
            elif in_speech:
                # a spoken paragraph continuing the last speaker's turn
                blocks.append(("speech", "", inline_tokens(s, True)))
                i += 1
                continue
            else:
                blocks.append(("p", inline_tokens(s)))
        in_speech = False if blocks and blocks[-1][0] in ("h1", "h2", "h3", "h4", "table", "hr") else in_speech
        i += 1
    return blocks


def is_rtl(text):
    letters = re.findall(r"[A-Za-z\u0600-\u06FF]", text)
    return bool(letters) and sum(1 for c in letters if FA.match(c)) / len(letters) > 0.3


# ---------------------------------------------------------------- DOCX

def x(s):
    return html.escape(s, quote=False)


def docx_runs(tokens, base=None, rtl=True):
    base = base or set()
    out = []
    for text, style in tokens:
        style = set(style) | base
        # split into Persian and non-Persian pieces so mixed lines keep their order
        pieces = [p for p in FA_RUN.split(text) if p]
        for piece in pieces:
            fa = bool(FA.search(piece))
            pr = ['<w:rFonts w:ascii="Inter" w:hAnsi="Inter" w:eastAsia="Inter" w:cs="Vazirmatn"/>']
            if "code" in style:
                pr = ['<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Vazirmatn"/>']
            if "b" in style or "speaker" in style:
                pr.append("<w:b/><w:bCs/>")
            if "i" in style or "cue" in style:
                pr.append("<w:i/><w:iCs/>")
            if "cue" in style or "muted" in style:
                pr.append('<w:color w:val="7A6A5E"/>')
            if "speaker" in style:
                pr.append('<w:color w:val="0B7D80"/>')
            if "mark" in style:
                pr.append('<w:highlight w:val="yellow"/>')
            if fa:
                pr.append("<w:rtl/>")
            out.append(f'<w:r><w:rPr>{"".join(pr)}</w:rPr><w:t xml:space="preserve">{x(piece)}</w:t></w:r>')
    return "".join(out)


def docx_p(runs, style=None, rtl=True, extra=""):
    ppr = []
    if style:
        ppr.append(f'<w:pStyle w:val="{style}"/>')
    if rtl:
        ppr.append("<w:bidi/>")
    ppr.append(extra)
    return f'<w:p><w:pPr>{"".join(ppr)}</w:pPr>{runs}</w:p>'


def tokens_text(tokens):
    return "".join(t for t, _ in tokens)


def build_docx(blocks, meta, path, rtl_doc):
    body = []
    # title page
    body.append(docx_p(docx_runs([(meta["show"], set())]), "Kicker", rtl_doc))
    body.append(docx_p(docx_runs([(meta["title"], set())]), "Title", rtl_doc))
    if meta["subtitle"]:
        body.append(docx_p(docx_runs([(meta["subtitle"], set())]), "Subtitle", rtl_doc))
    body.append(docx_p(docx_runs([(meta["date"], {"muted"})]), None, rtl_doc))
    body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
    for b in blocks:
        kind = b[0]
        if kind in ("h1", "h2", "h3", "h4"):
            body.append(docx_p(docx_runs(b[1]), f"Heading{kind[1]}", is_rtl(tokens_text(b[1])) or rtl_doc))
        elif kind == "p":
            body.append(docx_p(docx_runs(b[1]), None, is_rtl(tokens_text(b[1])) or rtl_doc))
        elif kind == "quote":
            body.append(docx_p(docx_runs(b[1]), "Quote", rtl_doc))
        elif kind in ("li", "ol"):
            bullet = [("•  ", set())] if kind == "li" else []
            ind = 360 + 360 * b[2]
            body.append(docx_p(docx_runs(bullet + b[1]), "ListPara", rtl_doc, f'<w:ind w:start="{ind}"/>'))
        elif kind == "speech":
            runs = (docx_runs([(b[1] + ":  ", {"speaker"})]) if b[1] else "") + docx_runs(b[2])
            body.append(docx_p(runs, "Speech", rtl_doc))
        elif kind == "section":
            body.append(docx_p(docx_runs([(b[1], {"b"})]), "Section", rtl_doc))
        elif kind == "cue":
            body.append(docx_p(docx_runs([("[" + b[1] + "]", {"cue"})]), "Cue", rtl_doc))
        elif kind == "timing":
            body.append(docx_p(docx_runs([("⏱ " + b[1], {"muted"})]), "Timing", rtl_doc))
        elif kind == "code":
            for ln in b[1].splitlines() or [""]:
                body.append(docx_p(docx_runs([(ln, {"code"})]), "Code", False))
        elif kind == "hr":
            body.append(docx_p("", None, rtl_doc, '<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="D9C7B5"/></w:pBdr>'))
        elif kind == "table":
            rows = b[1]
            ncol = max(len(r) for r in rows)
            grid = "".join('<w:gridCol w:w="%d"/>' % (9000 // ncol) for _ in range(ncol))
            trs = []
            for ri, r in enumerate(rows):
                tcs = []
                for c in r + [[]] * (ncol - len(r)):
                    shade = '<w:shd w:val="clear" w:color="auto" w:fill="F3E7DA"/>' if ri == 0 else ""
                    tcs.append(f'<w:tc><w:tcPr><w:tcW w:w="{9000 // ncol}" w:type="dxa"/>{shade}</w:tcPr>'
                               + docx_p(docx_runs(c, {"b"} if ri == 0 else None), "TableText", rtl_doc) + "</w:tc>")
                trs.append("<w:tr>" + "".join(tcs) + "</w:tr>")
            bidi = "<w:bidiVisual/>" if rtl_doc else ""
            body.append(f'<w:tbl><w:tblPr><w:tblStyle w:val="Grid"/>{bidi}<w:tblW w:w="5000" w:type="pct"/></w:tblPr>'
                        f'<w:tblGrid>{grid}</w:tblGrid>{"".join(trs)}</w:tbl>')
            body.append(docx_p("", None, rtl_doc))
    sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/>'
            '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1300" w:right="1300" w:bottom="1300" w:left="1300" w:header="600" w:footer="600" w:gutter="0"/>'
            + ("<w:bidi/>" if rtl_doc else "") + "</w:sectPr>")
    ns = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
    document = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {ns}><w:body>{"".join(body)}{sect}</w:body></w:document>'

    def style(sid, name, size, bold=False, color=None, before=0, after=120, align=None, italic=False, line=None, keep=False, kind="paragraph", border=False):
        rpr = f'<w:rFonts w:ascii="Inter" w:hAnsi="Inter" w:eastAsia="Inter" w:cs="Vazirmatn"/><w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
        if bold:
            rpr += "<w:b/><w:bCs/>"
        if italic:
            rpr += "<w:i/><w:iCs/>"
        if color:
            rpr += f'<w:color w:val="{color}"/>'
        ppr = f'<w:spacing w:before="{before}" w:after="{after}"' + (f' w:line="{line}" w:lineRule="auto"' if line else "") + "/>"
        if align:
            ppr += f'<w:jc w:val="{align}"/>'
        if keep:
            ppr += "<w:keepNext/>"
        if border:
            ppr += '<w:pBdr><w:start w:val="single" w:sz="18" w:space="8" w:color="C98A4B"/></w:pBdr><w:ind w:start="240"/>'
        return f'<w:style w:type="{kind}" w:styleId="{sid}"><w:name w:val="{name}"/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>'

    styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
              '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Inter" w:hAnsi="Inter" w:eastAsia="Inter" w:cs="Vazirmatn"/>'
              '<w:sz w:val="24"/><w:szCs w:val="26"/><w:lang w:val="en-US" w:bidi="fa-IR"/></w:rPr></w:rPrDefault>'
              '<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="300" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
              + style("Normal", "Normal", 26, line=320)
              + style("Title", "Title", 56, bold=True, color="2A1810", before=2400, after=240)
              + style("Subtitle", "Subtitle", 30, color="6B5546", after=240)
              + style("Kicker", "Kicker", 24, bold=True, color="0B7D80", after=120)
              + style("Heading1", "heading 1", 40, bold=True, color="2A1810", before=360, after=160, keep=True)
              + style("Heading2", "heading 2", 32, bold=True, color="6F3F22", before=320, after=120, keep=True)
              + style("Heading3", "heading 3", 28, bold=True, color="2A1810", before=240, after=80, keep=True)
              + style("Heading4", "heading 4", 26, bold=True, color="6B5546", before=200, after=60, keep=True)
              + style("Section", "Script section", 28, bold=True, color="B8361F", before=360, after=120, keep=True)
              + style("Cue", "Script cue", 22, italic=True, color="7A6A5E", before=60, after=60)
              + style("Speech", "Script speech", 28, line=360, after=160)
              + style("Timing", "Script timing", 20, color="7A6A5E", after=200, align="end")
              + style("Quote", "Quote", 26, italic=True, color="4A3528", border=True)
              + style("ListPara", "List paragraph", 26, after=80, line=320)
              + style("TableText", "Table text", 22, after=40)
              + style("Code", "Code", 20, after=0)
              + '<w:style w:type="table" w:styleId="Grid"><w:name w:val="Table Grid"/><w:tblPr><w:tblBorders>'
              + "".join(f'<w:{e} w:val="single" w:sz="4" w:space="0" w:color="D9C7B5"/>' for e in ("top", "left", "bottom", "right", "insideH", "insideV"))
              + '</w:tblBorders><w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>'
              + "</w:styles>")
    footer = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {ns}>'
              f'<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
              f'<w:r><w:rPr><w:color w:val="7A6A5E"/><w:sz w:val="18"/></w:rPr><w:t xml:space="preserve">{x(meta["show"])} · </w:t></w:r>'
              '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
              '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>'
              "</w:p></w:ftr>")
    ctypes = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/>'
              '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
              '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
              '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
              '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
              "</Types>")
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
            "</Relationships>")
    doc_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                '<Relationship Id="rIdFooter" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>'
                "</Relationships>")
    core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            f'<dc:title>{x(meta["title"])}</dc:title><dc:creator>podcast-writer</dc:creator></cp:coreProperties>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ctypes)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", document)
        z.writestr("word/styles.xml", styles)
        z.writestr("word/footer1.xml", footer)
        z.writestr("word/_rels/document.xml.rels", doc_rels)
        z.writestr("docProps/core.xml", core)


# ---------------------------------------------------------------- HTML / PDF

def h_inline(tokens):
    out = []
    for text, style in tokens:
        t = html.escape(text)
        if "code" in style:
            t = f"<code>{t}</code>"
        if "b" in style:
            t = f"<b>{t}</b>"
        if "i" in style:
            t = f"<i>{t}</i>"
        if "cue" in style:
            t = f'<span class="dc">{t}</span>'
        if "mark" in style:
            t = f"<mark>{t}</mark>"
        out.append(t)
    return "".join(out)


FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"


def font_faces():
    """@font-face rules with the bundled fonts embedded, so the PDF never depends on the network."""
    import base64
    rules = []
    for f in sorted(FONT_DIR.glob("*.ttf")) if FONT_DIR.exists() else []:
        m = re.match(r"(.+)-(\d{3})$", f.stem)
        if not m:
            continue
        data = base64.b64encode(f.read_bytes()).decode()
        rules.append(f"@font-face{{font-family:'{m.group(1)}';font-weight:{m.group(2)};font-style:normal;"
                     f"src:url(data:font/ttf;base64,{data}) format('truetype')}}")
    return "\n".join(rules)


def build_html(blocks, meta, rtl_doc):
    parts = []
    for b in blocks:
        k = b[0]
        if k in ("h1", "h2", "h3", "h4"):
            parts.append(f"<{k}>{h_inline(b[1])}</{k}>")
        elif k == "p":
            parts.append(f"<p>{h_inline(b[1])}</p>")
        elif k == "quote":
            parts.append(f"<blockquote>{h_inline(b[1])}</blockquote>")
        elif k == "li":
            parts.append(f'<p class="li" style="margin-inline-start:{1.2 + b[2]}em">• {h_inline(b[1])}</p>')
        elif k == "ol":
            parts.append(f'<p class="li" style="margin-inline-start:{1.2 + b[2]}em">{h_inline(b[1])}</p>')
        elif k == "speech":
            who = f'<b class="who">{html.escape(b[1])}:</b> ' if b[1] else ""
            parts.append(f'<p class="sp">{who}{h_inline(b[2])}</p>')
        elif k == "section":
            parts.append(f'<div class="sec">{html.escape(b[1])}</div>')
        elif k == "cue":
            parts.append(f'<div class="cue">[{html.escape(b[1])}]</div>')
        elif k == "timing":
            parts.append(f'<div class="tm">⏱ {html.escape(b[1])}</div>')
        elif k == "code":
            parts.append(f"<pre>{html.escape(b[1])}</pre>")
        elif k == "hr":
            parts.append("<hr>")
        elif k == "table":
            rows = b[1]
            head = "".join(f"<th>{h_inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{h_inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            parts.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
    d = "rtl" if rtl_doc else "ltr"
    faces = font_faces()
    fonts_tag = f"<style>{faces}</style>" if faces else ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Vazirmatn:wght@400;700;800&display=swap">')
    lang = "fa" if rtl_doc else "en"
    return f"""<!DOCTYPE html><html lang="{lang}" dir="{d}"><head><meta charset="utf-8">
<title>{html.escape(meta['title'])}</title>
{fonts_tag}
<style>
@page{{size:A4;margin:22mm 20mm 24mm;@bottom-center{{content:"{html.escape(meta['show'])} · " counter(page);font:9pt Inter,Vazirmatn,Tahoma,sans-serif;color:#7a6a5e}}}}
@page:first{{@bottom-center{{content:none}}}}
body{{font:12.5pt/1.85 Inter,Vazirmatn,Tahoma,"Segoe UI",sans-serif;color:#24150d;margin:0}}
.cover{{height:240mm;display:flex;flex-direction:column;justify-content:center;break-after:page;border-inline-start:10px solid #0b7d80;padding-inline-start:14mm}}
.cover .k{{color:#0b7d80;font-weight:700;font-size:13pt}}.cover h1{{font-size:32pt;line-height:1.2;margin:.3em 0;color:#2a1810}}
.cover .s{{font-size:15pt;color:#6b5546}}.cover .d{{color:#7a6a5e;margin-top:2em}}
h1{{font-size:22pt;color:#2a1810;margin:1.2em 0 .4em;break-after:avoid}}h2{{font-size:17pt;color:#6f3f22;margin:1.1em 0 .3em;break-after:avoid}}
h3{{font-size:14pt;margin:1em 0 .2em;break-after:avoid}}h4{{font-size:12.5pt;color:#6b5546;margin:.8em 0 .2em;break-after:avoid}}
p{{margin:0 0 .55em;orphans:3;widows:3}}.li{{margin-block:0 .25em}}
.sp{{font-size:14pt;line-height:2;margin-bottom:.7em}}.who{{color:#0b7d80}}
.sec{{color:#b8361f;font-weight:800;font-size:13pt;margin:1.4em 0 .4em;border-top:1.5px solid #ead9c6;padding-top:.5em;break-after:avoid}}
.cue,.dc{{color:#7a6a5e;font-style:italic}}.cue{{font-size:11pt;margin:.3em 0}}
.tm{{text-align:end;color:#7a6a5e;font-size:10pt;margin-bottom:.8em}}
mark{{background:#fff1a8;padding:0 2px}}
blockquote{{margin:.6em 0;padding:.4em 1em;border-inline-start:4px solid #c98a4b;background:#fbf4ec}}
table{{width:100%;border-collapse:collapse;font-size:10.5pt;margin:.6em 0 1em;break-inside:auto}}
th,td{{border:1px solid #d9c7b5;padding:4px 6px;text-align:start;vertical-align:top}}th{{background:#f3e7da}}tr{{break-inside:avoid}}
pre{{font:9.5pt Consolas,monospace;background:#f6f1ea;padding:8px;white-space:pre-wrap;direction:ltr;text-align:left}}
hr{{border:0;border-top:1px solid #d9c7b5;margin:1em 0}}
</style></head><body>
<section class="cover"><div class="k">{html.escape(meta['show'])}</div><h1>{html.escape(meta['title'])}</h1>
{f'<div class="s">{html.escape(meta["subtitle"])}</div>' if meta['subtitle'] else ''}<div class="d">{html.escape(meta['date'])}</div></section>
{''.join(parts)}
</body></html>"""


def find_browser():
    names = ["chrome", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge", "microsoft-edge"]
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidates.append(os.path.join(local, r"Google\Chrome\Application\chrome.exe"))
    for c in candidates:
        if os.path.exists(c):
            return c
    return None


def print_pdf(html_path, pdf_path):
    browser = find_browser()
    if not browser:
        return "no Chrome, Edge or Chromium found"
    import tempfile
    pdf_path = Path(pdf_path).resolve()
    with tempfile.TemporaryDirectory() as profile:
        # a throwaway profile, so a browser window the user already has open doesn't swallow the job
        args = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                f"--user-data-dir={profile}", "--no-pdf-header-footer", "--virtual-time-budget=15000",
                f"--print-to-pdf={pdf_path}", Path(html_path).resolve().as_uri()]
        try:
            subprocess.run(args, capture_output=True, timeout=120)
        except (subprocess.SubprocessError, OSError) as e:
            return f"browser failed: {e}"
    return None if Path(pdf_path).exists() else "browser ran but wrote no PDF"


# ---------------------------------------------------------------- main

def show_name(bible):
    if bible and Path(bible).exists():
        m = re.search(r"\*\*Show name:\*\*\s*(.+)", Path(bible).read_text(encoding="utf-8"))
        if m and m.group(1).strip():
            return m.group(1).strip()
    return "podcast-writer"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", required=True, help="episode folder")
    ap.add_argument("--files", nargs="+", required=True, help="Markdown files in the episode folder, in order")
    ap.add_argument("--format", choices=["docx", "pdf", "both"], default="both")
    ap.add_argument("--name", help="output file name without extension")
    ap.add_argument("--title", help="cover title (default: first heading)")
    ap.add_argument("--subtitle", default="", help="cover subtitle")
    ap.add_argument("--bible", help="path to show-bible.md (for the show name)")
    ap.add_argument("--drop-section", action="append", default=list(DROP_DEFAULT),
                    help="leave out sections whose heading contains this text (repeatable)")
    a = ap.parse_args()

    ep = Path(a.episode)
    md = "\n\n".join((ep / f).read_text(encoding="utf-8") for f in a.files)
    blocks = parse(md, a.drop_section)
    if not blocks:
        sys.exit("nothing to export")
    title = a.title
    if not title:
        first = next((b for b in blocks if b[0] in ("h1", "h2")), None)
        title = tokens_text(first[1]) if first else ep.name
        if first and blocks[0] is first:
            blocks = blocks[1:]
    rtl_doc = is_rtl(md)
    meta = {"title": title, "subtitle": a.subtitle, "show": show_name(a.bible), "date": date.today().isoformat()}
    out = ep / "exports"
    out.mkdir(exist_ok=True)
    name = a.name or Path(a.files[0]).stem
    done = []
    if a.format in ("docx", "both"):
        p = out / f"{name}.docx"
        build_docx(blocks, meta, p, rtl_doc)
        done.append(str(p))
    if a.format in ("pdf", "both"):
        hp = out / f"{name}.print.html"
        hp.write_text(build_html(blocks, meta, rtl_doc), encoding="utf-8")
        pp = out / f"{name}.pdf"
        err = print_pdf(hp, pp)
        if err:
            print(f"PDF not created ({err}). Open {hp} in a browser and print it to PDF.", file=sys.stderr)
        else:
            done.append(str(pp))
    for d in done:
        print(d)


if __name__ == "__main__":
    main()
