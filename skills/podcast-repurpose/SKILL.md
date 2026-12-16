---
name: podcast-repurpose
description: Turn a RECORDED episode into release material. Takes a transcript (.srt, .vtt, timestamped .txt, plain text or a file path), normalizes it, and produces show notes with REAL chapters from the recording's times, verbatim quotes, verified resource links, social posts and a clip list. Use after recording, when the user has a transcript or subtitles. Not for episodes that exist only as a script (use podcast-release / podcast-social), not for picking clips alone (use podcast-clips), and not for transcribing audio (use podcast-audio).
argument-hint: "<transcript file (.srt/.vtt/.txt)> [episode folder]"
---

# Repurpose a recorded episode

What was said on the recording beats what the script planned: chapters, quotes and clips come from the transcript and its times.

Paths starting with `../podcast-writer/` are relative to this skill's folder (shared references and scripts live there). On Windows run scripts with `py` if `python` opens the Store.

## Gate 0 — onboarding
Read `show-bible.md` (working directory or a path the user gives). Until its frontmatter says `onboarding: complete`, do no work, launch no agent and write no files: say in one sentence that the plugin first needs to know the show, and start onboarding with `/podcast-writer:podcast-bible` (see `../podcast-writer/references/onboarding.md`).

## Inputs
- The transcript: a path, or text pasted in chat (save it as `transcript-source.txt` in the episode folder first).
- The episode folder: the one the user names, the matching `episodes/<date>-<slug>/`, or a new one.
- Plain text without times: chapters and clip times are impossible. Say so, offer to work without them (show notes and posts only), or suggest `/podcast-writer:podcast-audio` to transcribe the audio with timestamps.

## Steps
1. **Normalize:** `python ../podcast-writer/scripts/subtitles.py normalize <file> --out <episode folder>/transcript.md` (Windows: `py` if `python` opens the Store). Check the result: speakers, total runtime, no gaps. Unknown speakers stay `Speaker 1/2`; ask the user for names once.
2. **Launch `repurposer`** in mode `full` with the context block from `../podcast-writer/SKILL.md` (Step 2). Inputs: `transcript.md`, plus `03-script.md` and `01-research.md` if they exist. Outputs: `05-release.md`, `07-social.md`, `clips.md`.
3. **Check its work:** chapters start at `0:00`, Latin digits, each one at a real topic change; spot-check two quotes with `subtitles.py find transcript.md --quote "..."`; run `python ../podcast-writer/scripts/check_links.py 05-release.md` and confirm only working links remain (3–6); unfound sources are listed, not guessed.
4. If a `05-release.md` or `07-social.md` already exists from the script stage, keep the old one as `05-release.script.md` / `07-social.script.md` before writing, and tell the user.
5. **Deliver:** update the visual page if the episode has one (`../podcast-writer/references/visual-report.md`). Reply with chapter count, the top clip, verified links count, and every source that was not found.

## Outputs
`transcript.md`, `05-release.md` (real chapters), `07-social.md`, `clips.md`.

Ends at handoff: never publishes or uploads anything.

## Common mistakes
- 2026-12-15: Estimating chapters from the script after the episode was recorded. Recorded episodes drift from the script; chapters come from transcript times only.
- 2026-12-15: "Cleaning up" a quote so it reads better. A quote card must match the transcript word for word; trim only at the ends and mark inner cuts.
- 2026-12-15: Guessing a link from a source's name (publisher.com/book-title). Search, then verify with `check_links.py`; an unfound source is reported, not invented.
- 2026-12-15: Writing Persian digits in chapters. Platforms parse only Latin digits, and the first chapter must be `0:00`.
- 2026-12-15: Trusting auto-transcribed names and numbers. Misheard words are flagged for the user with their time, never silently fixed inside a quote.
