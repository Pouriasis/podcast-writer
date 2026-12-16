# Docs-sync extension: deliverables to Notion or Google Docs

Optional. Copies finished episode files (script, release package, social pack …) into the user's own Notion workspace or Google Docs, so a co-host or editor can work there. Used by `/podcast-writer:podcast-sync`.

There is no API code and no stored token here. It works in one of two ways:

1. **The user's connected connectors (MCP).** If the Claude session has a Notion or Google Docs / Google Drive connector connected by the user (in claude.ai or Claude Desktop settings, or `/mcp` in Claude Code), the skill uses its tools to create a page or document. It detects them by looking at the available tool names (they contain `notion`, `google_docs`/`Google Docs`, or `drive`); tool names differ between connector versions, so the skill reads the tool descriptions rather than assuming names.
2. **Manual upload.** No connector: the skill exports `.docx` files with the plugin's `skills/podcast-writer/scripts/export_doc.py` and the user uploads or imports them (Google Drive: upload then "Open with Google Docs"; Notion: Import → Word).
   ```
   py skills/podcast-writer/scripts/export_doc.py --episode <episode folder> --files 03-script.md 05-release.md --format docx
   ```
   Output: `<episode>/exports/`.

## Rules
- **Confirm the destination before creating anything:** workspace or Drive folder, page or document title, and which files. One yes covers that one sync.
- **Never share or publish.** No share links, no permission changes, no "publish to web". New pages and documents stay private to the user; they share them themselves.
- Create new pages/documents; never overwrite or delete existing ones. Updating an earlier synced copy needs its own confirmation.
- Persian: Google Docs keeps right-to-left paragraphs from `.docx` imports; pasted Markdown may lose direction. Prefer the `.docx` route for Persian when the connector only accepts plain text, and check the result.
- `08-video-plan.json` is data, not a document: sync `08-video-plan.md` instead.

## What is verified
- `export_doc.py` exists and is tested in this repo (Word export with RTL Persian).
- Connector tool names and capabilities are **not** fixed and were not tested end to end; the skill detects them per session.
