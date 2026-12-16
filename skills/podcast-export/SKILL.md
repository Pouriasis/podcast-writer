---
name: podcast-export
description: Export any podcast episode folder - Word (.docx) and PDF of the script, research, release package or the whole episode (right-to-left Persian, Vazirmatn/Inter, cover page), and the visual episode page (episode.html built by build_page.py). Use for "give me a Word file", "PDF of the script", "build the episode page", «فایل ورد بده», «پی‌دی‌اف اسکریپت». Do NOT use to write or change content (podcast-script, podcast-release...) or to send files to Notion or Google Docs (podcast-sync).
argument-hint: "[episode folder] [script | research | release | run-of-show | episode | page] [docx | pdf | both]"
---

# Export

Turns episode files into things people open: Word, PDF and the visual page. It changes no content.

## Gate 0

Read `show-bible.md` (working directory or a path the user gives). If it is missing or its frontmatter does not say `onboarding: complete`, do no work and write no files: say in one sentence that the plugin first needs to know the show, and run `/podcast-writer:podcast-bible` (quick start is fine).

## Inputs

An episode folder (ask if there are several and none was named), what to export, and the format (default `both`). `<scripts>` below is the absolute path of `../podcast-writer/scripts/` (relative to this file), since commands run from the user's project folder; on Windows use `py` if `python` opens the Microsoft Store.

## Steps

1. **Word / PDF** (rules in `../podcast-writer/references/export.md`):
   ```
   python <scripts>/export_doc.py --episode <folder> --files 03-script.md \
     --format both --name script --bible <show-bible.md> --drop-section "Writer's notes"
   ```
   Use the file and name table in `export.md` (script, research, release, run-of-show, episode). For a reviewed copy, export `03-script.reviewed.md`.
2. **Approval.** Export final versions only after the user approved the file. Before approval, only when asked, and with `-draft` in the name.
3. **Visual page:**
   ```
   python <scripts>/build_page.py <episode folder> --bible <show-bible.md> [--out episode.html]
   ```
   Rules the page follows: `../podcast-writer/references/visual-report.md`. If the environment can publish artifacts, publish the page (republish to the same artifact on later runs) and add the Word/PDF download card as `export.md` describes; otherwise give the file path.
4. **If something fails:** PDF without a browser means the user prints `exports/<name>.print.html`; a missing script or Python means say so plainly and give the Markdown paths. Never hand-write a substitute file that pretends to be the export.
5. Reply with every file path, and, once, the tip to install Vazirmatn and Inter for the Word file.

## Outputs

`exports/<name>.docx`, `exports/<name>.pdf`, `exports/<name>.print.html`, `episode.html`.

Ends at handoff: never publishes, uploads or emails anything beyond the user's own private artifact page.

## Common mistakes

- 2026-12-15: Exporting, then changing the Markdown, so the files drift. Re-export after every change to an exported file.
- 2026-12-15: Plain download links inside the artifact viewer. They don't work there; use uploaded assets and the downloads capability, and always give local paths too.
- 2026-12-15: A PDF printed before the fonts loaded (falls back to Tahoma). The exporter embeds the bundled fonts; don't replace it with a browser "print" of the page.
