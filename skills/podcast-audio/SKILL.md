---
name: podcast-audio
description: Optional audio helpers. Transcribe a recorded episode to .srt/.txt with Whisper (feeds podcast-repurpose and podcast-clips) and clean a recording with ffmpeg (trim silence, shorten long pauses, normalize to -16 LUFS for podcasts or -14 LUFS for video). Uses only tools already installed; reports what is missing. Not for writing show notes from a transcript (podcast-repurpose), picking clips (podcast-clips), AI voice (podcast-voice) or video (podcast-video).
argument-hint: "[transcribe | clean] <audio file> [fa|en]"
---

# Podcast Audio

Thin wrapper around two scripts in `../../extensions/audio/` (details: its `README.md`).

## Gate 0 — onboarding
Read `show-bible.md` (working directory or the path given). If it is missing or its frontmatter does not say `onboarding: complete`, do no work: say in one sentence that the plugin first needs to know the show and run onboarding (`/podcast-writer:podcast-bible`).

## Inputs
- An audio or video file the user names. Language from the request or the Show Bible (`fa` / `en`).
- The episode folder, if the result belongs to an episode.

## Steps
1. **Check tools first, run nothing heavy:**
   - `py ../../extensions/audio/transcribe.py --check` (use `python3` / `python` where `py` is missing; paths are relative to this file — resolve them to absolute paths);
   - `ffmpeg -version` for cleaning.
   Report what is installed and what is missing, with the install command the script prints. **Never install anything yourself**; if the user wants it installed, they run the command or explicitly ask you to.
2. **Ask before heavy jobs.** Transcription can take from minutes to over an hour and downloads a model (hundreds of MB to ~3 GB) on first use; say which engine and model will run and the rough cost in time, then wait for a yes. Same for cleaning a long file. Show the `--dry-run` output.
3. **Transcribe:** `py transcribe.py <file> --language fa|en [--model small|medium|large-v3] --out-dir <episode folder>`. Suggest `large-v3` for Persian if they have a GPU or patience.
4. **Clean:** `py clean_audio.py <file> [--target podcast|video] [--shorten-pauses 1.5]`. The original is kept; the result is `<name>_clean.<ext>`. Then `--measure-only` on the result and report the LUFS.
5. Hand off: offer `/podcast-writer:podcast-repurpose` (show notes with real chapters) or `/podcast-writer:podcast-clips` with the new `.srt`.

## Outputs
`<name>.srt`, `<name>.txt`, `<name>_clean.<ext>` (in the episode folder or next to the input).

Ends at handoff: never publishes or uploads anything.

## Common mistakes
- 2026-12-15: Quoting a machine transcript as is. Whisper misspells names and Persian words and sometimes invents text in silence; check before any quote, caption or show note.
- 2026-12-15: Shortening pauses on a narrative episode without listening. Dramatic pauses are content; use `--shorten-pauses` only on conversation and check by ear.
- 2026-12-15: Normalizing an already mastered file again. Measure first (`--measure-only`); if it is within 1 LU of the target, leave it.
