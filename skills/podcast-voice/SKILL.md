---
name: podcast-voice
description: Optional. Voice the trailer or teaser's new narration ("(new VO)" lines in 06-trailer.md) with a text-to-speech API (OpenAI or ElevenLabs, using the user's own key) and write one mp3 per line plus a cue sheet. Always shows a dry run and gets the user's yes before any paid call. Not for writing the trailer (podcast-trailer), transcribing or cleaning recordings (podcast-audio) or making videos (podcast-video).
argument-hint: "[episode folder] [openai | elevenlabs] [voice]"
---

# Podcast Voice

Wrapper around `../../extensions/tts/tts_trailer.py` (details, cost and consent notes: its `README.md`).

## Gate 0 — onboarding
Read `show-bible.md` (working directory or the path given). If it is missing or its frontmatter does not say `onboarding: complete`, do no work: say in one sentence that the plugin first needs to know the show and run onboarding (`/podcast-writer:podcast-bible`).

## Inputs
- `<episode>/06-trailer.md`. Missing: offer `/podcast-writer:podcast-trailer`; don't write it here.
- An API key already set by the user as `OPENAI_API_KEY` or `ELEVENLABS_API_KEY`. Never ask the user to paste a key into the chat; if none is set, tell them how to set an environment variable and stop.
- Voice: a stock voice name (OpenAI) or a voice id (ElevenLabs).

## Steps
1. **Consent check.** Ask once: is this a stock voice or a voice they have the rights to? Never clone or imitate a host, guest or public figure without their permission.
2. **Dry run:** `py <abs path>/tts_trailer.py <episode>/06-trailer.md --dry-run [--section "Episode trailer"]`. Show the user the provider, voice, model, the lines and the character count, and say it is a paid call billed by characters.
3. **Confirm.** Wait for a clear yes for this exact run. Then run the same command with `--yes` instead of `--dry-run`.
4. Report the files in `<episode>/tts/` and the cue sheet. Remind them to listen to every line (Persian names are often mispronounced) and to label the narration as an AI voice.

## Outputs
`<episode>/tts/NN-<section>.mp3`, `tts/cues.csv`, `tts/cues.md`.

Ends at handoff: never publishes or uploads anything.

## Common mistakes
- 2026-12-15: Voicing `[CLIP]` lines with TTS for release. Clips are the host's real recording; `--whole` is only a timing scratch.
- 2026-12-15: Running a paid call because an earlier run was approved. Each paid run needs its own yes.
- 2026-12-15: Model names change. If the API rejects the model, check the provider's current docs and pass `--model`; don't guess.
