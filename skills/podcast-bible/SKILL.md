---
name: podcast-bible
description: Create, redo or edit the Show Bible (show-bible.md), the file every podcast-writer agent reads first. Use to onboard a show for the first time (existing podcast, new podcast or quick start), to re-learn a show from new material, to change one field (tone, hosts, platforms, banned words, brand colors, benchmarks), or to fill the Visual identity and Benchmarks sections. Also on Persian requests like «برنامه‌ام رو تنظیم کن»، «شو بایبل». Do NOT use to write episodes (podcast-writer) or to learn from a finished episode's edits (podcast-retro updates voice.md and benchmarks).
argument-hint: "[setup | redo | edit <field> | visual | benchmarks]"
---

# Show Bible

Owns `show-bible.md` and the `show-profile/` folder. This is the only skill that works without a complete bible; it is how the bible gets complete.

## Gate 0

None: this skill *is* onboarding. Every other `podcast-*` skill sends the user here when `show-bible.md` is missing or its frontmatter does not say `onboarding: complete`.

## Inputs

- `show-bible.md` in the working directory (or a path the user gives); `show-profile/` beside it.
- Template: `../podcast-writer/templates/show-bible.md`.
- The whole procedure: `../podcast-writer/references/onboarding.md` (three paths, "How to ask", completion marker).
- For existing shows: whatever material the user shares (transcripts, RSS feed, show notes, posts, feedback).

## Steps

Pick the mode from the request; ask only if it is unclear.

1. **Setup** (no bible, or `onboarding: pending`): run onboarding exactly as `onboarding.md` describes. First question chooses the path:
   - **Existing podcast**: collect material one kind at a time, launch `show-analyst` (context block as in `../podcast-writer/SKILL.md` Step 2, output `show-bible.md` + `show-profile/*.md`), confirm, ask only the gaps.
   - **New podcast**: the three chapters, one question at a time.
   - **Quick start**: four questions, defaults for the rest, `draft: true`.
2. **Redo** ("re-learn my show", new material): set `onboarding: pending`, run the chosen path again, keep fields the user did not change, set `complete` only after the user confirms the new summary.
3. **Edit one field**: read the bible, show the current value in one line, ask for the new one (one question), write only that field, show the before/after in one line. The onboarding state stays as it is. Never rewrite other sections "while you're there".
4. **Visual identity** (`## Visual identity`): one optional question, skippable: brand colors (hex), fonts, logo path, caption style. If the user has a logo file, record its path; never invent colors and call them the brand's. Empty fields mean "take colors from the subject".
5. **Benchmarks** (`## Benchmarks`): fill only from real data: `show-profile/episodes.md`, past transcripts (count with `../podcast-writer/scripts/textstats.py runtime <file>`), or `../podcast-writer/scripts/benchmarks.py` if present (see its `--help`). No data yet: leave the fields blank and say `podcast-retro` fills them after the first episodes. Never guess benchmark numbers.
6. Show the final summary (visual page if the environment can show one, otherwise a compact list), apply corrections, write the files, then set the completion marker as `onboarding.md` says.

`show-profile/voice.md` is not written here for new shows; `podcast-retro` creates it from the user's edits after the first episodes. For existing shows `show-analyst` writes it.

## Outputs

`show-bible.md`, and for existing shows `show-profile/voice.md`, `research.md`, `episodes.md`. Optional `show.html` summary card (see `../podcast-writer/references/visual-report.md`).

Ends at handoff: never publishes or uploads anything.

## Common mistakes

- 2026-12-15: Sending a list of onboarding questions in one message. Ask one at a time with a progress marker.
- 2026-12-15: Setting `onboarding: complete` before the user saw the summary, just to get past the gate. Only the user's confirmation completes it.
- 2026-12-15: Re-asking what the user's first message already answered (format, language, length). Skip those and adjust the question count.
- 2026-12-15: Filling Benchmarks with "typical" industry numbers. Benchmarks come from this show's real episodes or stay blank.
- 2026-12-15: Marking suggested recurring segments as required. Suggested ones are used only when they fit the topic; label them so.
