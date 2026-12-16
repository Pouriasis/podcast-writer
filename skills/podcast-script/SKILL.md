---
name: podcast-script
description: Write or rewrite a podcast episode script from an approved outline (stages 3 and 4): scriptwriter writes 03-script.md for the ear, then the editor fact-checks, fixes flow and timing and writes 04-edit-report.md. Also rewrites a single segment ("rewrite the cold open", «اینتروش رو دوباره بنویس»). Do NOT use for a script the user wrote themselves (podcast-review), for interview prep with a guest dossier (podcast-interview-prep), or for the whole pipeline from a bare topic (podcast-writer).
argument-hint: "[episode folder] [segment to rewrite]"
---

# Script and edit

Runs stage 3 (`scriptwriter`) then stage 4 (`editor`) with Gate C between them.

## Gate 0

Read `show-bible.md` (working directory or a path the user gives). If it is missing or its frontmatter does not say `onboarding: complete`, do no work and write no files: say in one sentence that the plugin first needs to know the show, and run `/podcast-writer:podcast-bible` (quick start is fine). If an agent replies `ONBOARDING_REQUIRED`, stop and do the same.

## Inputs

Episode folder with `00-brief.md`, `01-research.md` and an approved `02-outline.md`. Optional: a segment name and the change wanted.

## Steps

1. **Missing upstream.** No outline: run `/podcast-writer:podcast-outline` first (with Gate B). No research: ask whether to run `/podcast-writer:podcast-research` or write only from the user's notes; never let the writer fill facts from memory. Unapproved outline: show it and get approval first.
2. **Whole script:** launch `scriptwriter` (`podcast-writer:scriptwriter`) with the context block from `../podcast-writer/SKILL.md` Step 2. Inputs: brief, research, outline. Output: `03-script.md`. Interviews and panels get a run-of-show with question bank, never scripted guest answers (`../podcast-writer/references/formats.md`).
3. **One segment:** launch `scriptwriter` on that segment only, with the request. Do not touch other segments.
4. **Edit:** launch `editor` (`podcast-writer:editor`). Inputs: script, research, outline. It revises `03-script.md` in place and writes `04-edit-report.md`; timing comes from `../podcast-writer/scripts/textstats.py runtime`.
5. **Gate C:** blocking issues go back to the scriptwriter with the report, then the editor again. Maximum two loops; then show the user what remains.
6. **Benchmarks check:** compare runtime and spoken words with the bible's `## Benchmarks` (if filled). Flag deviations over about 20% in one line.
7. Rebuild the page (`build_page.py`, see `../podcast-writer/references/visual-report.md`). If packaging files (`05`–`07`) exist, tell the user which may now be stale and offer to regenerate them.

## Outputs

`03-script.md`, `04-edit-report.md`, updated `episode.html`.

Ends at handoff: never publishes or uploads anything.

## Common mistakes

- 2026-12-15: Two agents reporting different word counts. Only `textstats.py` numbers go in reports.
- 2026-12-15: Running marks written ambiguously. Use `~segment (running total)`, Latin digits for timing, cues in English.
- 2026-12-15: The editor reordering or dropping segments of an approved outline. Structural ideas go under "Suggestions".
- 2026-12-15: Leaving resolved `[VERIFY]` tags in the script. The editor removes them and logs each in the fact-check table.
- 2026-12-15: A segment rewrite that quietly changed neighbouring segments. Touch only the named one.
