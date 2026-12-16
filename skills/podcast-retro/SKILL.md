---
name: podcast-retro
description: After an episode, compare the user's final edited files (what they actually recorded or published) with the plugin's outputs, learn from the differences - voice patterns, removed and added phrases, length changes - and propose updates to the Show Bible, show-profile/voice.md and the Benchmarks. Use when the user says the episode is done, shares their final version, or asks the plugin to learn from their edits. Not for reviewing a draft before recording (use podcast-review).
argument-hint: "[episode folder] [path to the user's final files]"
---

# Episode retro

Every edit the user made to our draft is a lesson about the show. This skill collects those lessons so the next episode needs fewer edits.

Paths starting with `../podcast-writer/` are relative to this skill's folder (shared references and scripts live there). On Windows run scripts with `py` if `python` opens the Store.

## Gate 0 — onboarding
Read `show-bible.md` (working directory or a path the user gives). Until its frontmatter says `onboarding: complete`, do no work, launch no agent and write no files: say in one sentence that the plugin first needs to know the show, and start onboarding with `/podcast-writer:podcast-bible` (see `../podcast-writer/references/onboarding.md`).

## Inputs
- **Our outputs:** the episode folder's `03-script.md`, `05-release.md`, `06-trailer.md`, `07-social.md` (whichever exist).
- **The user's final versions:** the files the user names; otherwise the latest edited versions in the folder (newest modified copies, files with "final" in the name, `exports/*.docx`), or `transcript.md` if the episode was recorded. Confirm the pairing with the user before comparing; never guess which file is final.
- The Show Bible, `show-profile/voice.md` (if present), the bible's `## Benchmarks`.

## Steps
1. **Pair files** (ours → theirs) and confirm with the user in one message.
2. **Compare** each pair. Use `python ../podcast-writer/scripts/textstats.py runtime <file>` on both scripts for words and runtime; for .docx finals, ask the user for a text export or read it with the export tooling. Record:
   - **Length:** words and runtime per segment, ours vs theirs.
   - **Removed phrases:** words or constructions the user cut more than once (candidates for banned words).
   - **Added phrases:** the user's own expressions, openings, transitions, sign-offs (voice patterns).
   - **Structure:** segments moved, merged or dropped; hook changes.
   - **Facts:** claims the user removed or changed (possible research-strictness signal).
   - **Packaging:** which titles, posts and clips the user picked or rewrote.
3. **Write `retro-report.md`** in the episode folder:
   ```markdown
   # Retro — <episode>
   ## Files compared
   ## Length
   | Part | Ours | Final | Change |
   ## Voice patterns (added by the user)
   ## Phrases the user removed
   ## Structure and facts
   ## Packaging choices
   ## Proposed changes
   ### show-bible.md   (exact lines to add or change)
   ### show-profile/voice.md
   ### Benchmarks
   ### Common mistakes (optional, local only)
   ```
   Each proposal cites the evidence (file, line or count). One edit is a hint; a pattern needs two or more occurrences or the user's confirmation.
4. **Approval:** show the proposed changes and ask which to apply (`AskUserQuestion` multi-select when available). Default is to apply nothing.
5. **Apply only what was approved:** edit `show-bible.md` (including `## Benchmarks`: typical runtime, spoken words, segments, posts per release), create or update `show-profile/voice.md` (append under the right headings, with the episode as source). Never change `onboarding:` or other frontmatter.
6. **Common mistakes (only if the user asks):** lessons that would help every user go into `retro-report.md` under `### Common mistakes`, written generically (no show names, hosts or episode text), as dated lines ready to paste. Apply them only where the user points: their own clone or fork of the plugin (then suggest a pull request to Pouriasis/podcast-writer) or a manual install in `~/.claude/skills/`. Never edit the plugin's installed cache.

## Outputs
`retro-report.md`; after approval: `show-bible.md`, `show-profile/voice.md`; on request: local skill notes.

Ends at handoff: never publishes or uploads anything.

## Common mistakes
- 2026-12-15: Comparing against the wrong "final" file. Confirm the file pairs before comparing.
- 2026-12-15: Turning one edit into a rule. A single change is a hint; propose a rule only from a repeated pattern or with the user's word.
- 2026-12-15: Applying bible changes without approval. The report proposes; the user decides.
- 2026-12-15: Counting a recorded transcript's fillers and false starts as "added phrases". Compare against the edited final or ignore disfluencies.
- 2026-12-15: Writing lessons with the show's name, host or episode text into shared skill files. Lessons stay generic, and only in the user's local copy.
