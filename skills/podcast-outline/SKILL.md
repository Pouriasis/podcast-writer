---
name: podcast-outline
description: Build or rework one podcast episode's structure only (stage 2): angle, hook, segments with timings, transitions and CTA placement, written to 02-outline.md, then the Gate B approval checkpoint. Use when the user wants an outline, run-of-show plan, episode structure or a new angle for an episode, e.g. "outline this episode" or «ساختار اپیزود رو بچین». Do NOT use to write the script (podcast-script), for a full episode from scratch (podcast-writer), or to plan several episodes (podcast-season).
argument-hint: "[episode folder] [feedback]"
---

# Outline only

Runs stage 2: the `architect` agent turns the brief and research into `02-outline.md`, then the user approves it (Gate B).

## Gate 0

Read `show-bible.md` (working directory or a path the user gives). If it is missing or its frontmatter does not say `onboarding: complete`, do no work and write no files: say in one sentence that the plugin first needs to know the show, and run `/podcast-writer:podcast-bible` (quick start is fine). If an agent replies `ONBOARDING_REQUIRED`, stop and do the same.

## Inputs

- Episode folder with `00-brief.md` and `01-research.md`.
- Optional: user feedback on an existing outline.

## Steps

1. **Find the folder** (path given, or ask which episode). Read the brief.
2. **Missing upstream.**
   - No brief: build one (orchestrator Step 1, `../podcast-writer/templates/brief.md`).
   - No `01-research.md`: ask whether to research first (run `/podcast-writer:podcast-research`, the minimum stage) or outline from the user's own notes only. If they choose notes, the architect works only from those and the brief; nothing is invented, unsupported points get `[VERIFY: …]`.
3. **Launch `architect`** (`podcast-writer:architect`) with the context block from `../podcast-writer/SKILL.md` Step 2. Inputs: brief + research (+ feedback and the old outline when reworking). Output: `02-outline.md`.
4. **Gate B (mandatory unless the user opted out):** build the page (`python <scripts>/build_page.py <episode folder> --bible <show-bible.md>`, where `<scripts>` is the absolute path of `../podcast-writer/scripts/`; see `../podcast-writer/references/visual-report.md`), publish or open it, and show the angle, the hook in one sentence and the segment list with timings. Ask for approval or changes; apply changes by re-running the architect with the feedback.
5. Once approved, offer `/podcast-writer:podcast-script`.

## Outputs

`02-outline.md`, updated `episode.html`.

Ends at handoff: never publishes or uploads anything.

## Common mistakes

- 2026-12-15: Counting cold open, recurring segments and outro toward the "3–5 segments" rule. They don't count; the timing target does include them.
- 2026-12-15: Keeping material unsuitable for the bible's audience without a note. Filter by audience and banned list, and give a reason for each "left out" item.
- 2026-12-15: Skipping Gate B because the outline "looked fine". It is the cheapest place to change direction; always show it.
