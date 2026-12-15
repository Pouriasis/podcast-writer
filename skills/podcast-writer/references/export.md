# Export: Word (.docx) and PDF

Approved deliverables can be exported for the host to print, read from or send to someone. The tool is `scripts/export_doc.py`. It uses the Python standard library only, plus a Chrome, Edge or Chromium browser for the PDF.

## When

- After the user approves a deliverable ("this is final", «تأییده»), offer the export in one line, or do it right away if they asked for a file.
- Before approval, export only when asked, and name the file `…-draft`.
- Re-export after every later change to an exported file, so the files never drift from the Markdown.

## What to export

| Deliverable | Files | Name | Notes |
|---|---|---|---|
| Recording script | `03-script.md` | `script` | Drop the "Writer's notes" section: `--drop-section "Writer's notes"` |
| Research dossier | `01-research.md` | `research` | Full tables and sources |
| Release package | `05-release.md` | `release` | Show notes, titles, chapters |
| Interview run-of-show | `03-script.md` | `run-of-show` | For the host and the guest |
| Everything | several files in order | `episode` | One document, one cover page |

## Command

```
python scripts/export_doc.py --episode <episode folder> --files 03-script.md \
  --format both --name script --bible show-bible.md --drop-section "Writer's notes"
```

Options: `--format docx|pdf|both`, `--title` and `--subtitle` for the cover (default: the file's first heading), and `--drop-section` (repeatable) to leave out a section by part of its heading.

On Windows, if `python` opens the Microsoft Store, use `py` or the full path to python.exe.

## What the files look like

- Right-to-left paragraphs and tables for Persian, left-to-right for English; mixed lines keep each script in its own direction.
- Fonts: **Vazirmatn** for Persian and **Inter** for English. The PDF embeds them. Word uses them when they're installed and falls back to a system font otherwise; tell the user once that installing Vazirmatn and Inter (both free from Google Fonts) makes the Word file look like the PDF.
- A cover page (show name, title, date), page numbers in the footer, headings in the show's colors.
- Script notation is styled for reading aloud: speaker labels in color, `[MUSIC: …]` and `[SFX: …]` cues in gray italics, section cues as dividers, timing marks right-aligned, `[VERIFY]` and `[TODO]` highlighted in yellow so nothing unverified gets read on air by accident.
- Hidden source tags (`<!-- F12 -->`) are removed.

## If the PDF fails

The tool always also writes `exports/<name>.print.html`. If no browser is found or it fails, tell the user to open that file in a browser and print it to PDF. The layout is the same.

## Delivery

List both files with their paths. When the visual page is published as an artifact:
- Plain download links don't work inside the artifact viewer, and `.docx` can't be served as a page file.
- Declare the `assets` and `downloads` capabilities, upload both files as assets, and add a download card whose buttons fetch the asset url and save it with `claude.use("downloads").save({filename, data})`. Hide or disable the buttons when `downloads` resolves to `null`.
- Always also give the local paths, so the person has the files even without the page.

## Fonts in the PDF

Headless browsers often print before web fonts arrive, so the PDF falls back to Tahoma or Arial. The plugin ships Vazirmatn and Inter (OFL licensed, see `assets/fonts/`) and the exporter embeds them in the print page, so the PDF looks the same on every machine.
