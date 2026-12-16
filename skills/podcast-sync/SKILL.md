---
name: podcast-sync
description: Optional. Send finished episode deliverables (script, release package, trailer, social pack, video plan summary) to the user's own Notion or Google Docs through connectors they have connected, or export .docx files for manual upload when no connector is present. Always confirms the destination first; never shares or publishes. Not for Word/PDF export on its own (podcast-export) or for writing any deliverable.
argument-hint: "[episode folder] [notion | google-docs | docx] [files]"
---

# Podcast Sync

Details and rules: `../../extensions/docs-sync/README.md`.

## Gate 0 — onboarding
Read `show-bible.md` (working directory or the path given). If it is missing or its frontmatter does not say `onboarding: complete`, do no work: say in one sentence that the plugin first needs to know the show and run onboarding (`/podcast-writer:podcast-bible`).

## Inputs
- Episode folder and which files (default: `03-script.md`, `05-release.md`, `06-trailer.md`, `07-social.md`, `08-video-plan.md` — those that exist).
- Destination the user names: Notion, Google Docs, or `.docx` files.

## Steps
1. **Detect connectors.** Look at the tools available in this session for a Notion connector or a Google Docs / Google Drive connector connected by the user. Read their descriptions; don't assume tool names. Report what you found.
2. **No matching connector:** export `.docx` with `../podcast-writer/scripts/export_doc.py --episode <folder> --files <files> --format docx` and tell the user how to import (Drive: upload, then Open with Google Docs; Notion: Import → Word). Optionally mention they can connect the connector in their Claude settings.
3. **Connector present: confirm first.** State the destination (workspace/parent page or Drive folder), the titles you will create (e.g. `<Episode title> — Script`) and the files. Wait for a clear yes. Do nothing before it.
4. Create one new page or document per file with the connector's create tool. Keep headings, tables and lists; for Persian, set right-to-left where the tool allows and check one page. Never overwrite, move, delete, share or change permissions.
5. Report the links of what was created, private to the user.

## Outputs
New private Notion pages / Google Docs in the user's account, or `<episode>/exports/*.docx`.

Ends at handoff: never publishes, shares or uploads anything beyond the confirmed private copies.

## Common mistakes
- 2026-12-15: Creating documents in the first workspace or folder found. Always confirm the exact destination.
- 2026-12-15: Sharing a link "for convenience". Never change sharing; the user shares.
- 2026-12-15: Syncing Persian as pasted Markdown and losing right-to-left direction. Check one page, or use the `.docx` route.
