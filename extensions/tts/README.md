# TTS extension: AI voice for the trailer's new narration

`tts_trailer.py` (standard-library Python, `urllib`) reads `06-trailer.md`, takes the lines marked `(new VO)` — or with `--whole`, every spoken line including `[CLIP]` text as a scratch read for timing — and writes one mp3 per line plus a cue sheet (`tts/cues.csv`, `tts/cues.md`). Used by `/podcast-writer:podcast-voice`.

```
py tts_trailer.py episodes/<episode>/06-trailer.md --dry-run
py tts_trailer.py 06-trailer.md --section "Episode trailer" --voice coral --instructions "warm, calm" --yes
py tts_trailer.py 06-trailer.md --provider elevenlabs --voice <voice_id> --yes
```

## Provider and keys
Chosen by environment variable (or `--provider`):
- `OPENAI_API_KEY` → OpenAI TTS (default model `gpt-4o-mini-tts`, voice `coral`).
- `ELEVENLABS_API_KEY` → ElevenLabs (default model `eleven_multilingual_v2`; voice id from `--voice` or `ELEVENLABS_VOICE_ID`).

Keys are read from the environment only, sent only in the request header, and never printed, logged or written to files. Don't put keys in the episode folder or the Show Bible.

## Cost and safety
- **Paid calls.** Nothing is sent without `--yes`. Run `--dry-run` first: it shows every line, the character count (both providers bill by characters) and the exact request body. A trailer's new VO is usually a few hundred characters; check current pricing on the provider's site.
- **Consent.** Only use stock voices, or clone/use a voice you have the rights to — your own, or a person's with their written consent. Never imitate a host, guest or public figure without permission.
- **Label it.** Tell listeners the narration is an AI voice (in the show notes or the trailer itself). Some platforms require this disclosure.
- **Clips stay real.** `[CLIP]` lines must come from the recording; `--whole` output is a timing scratch, never for release.
- Persian: quality varies by provider and voice. Listen to the whole file before using it; mispronounced names are common.

## What we verified
- **OpenAI** (official API reference, 2026-12-15): `POST https://api.openai.com/v1/audio/speech`, `Authorization: Bearer`, JSON body `model`, `voice`, `input` (max 4096 characters), optional `instructions` (not for `tts-1`/`tts-1-hd`), `response_format` (default `mp3`), `speed` (0.25–4.0). Built-in voices include alloy, ash, ballad, coral, echo, fable, onyx, nova, sage, shimmer, verse, marin, cedar. **Note:** the reference says `tts-1`, `tts-1-hd` and `gpt-4o-mini-tts` are scheduled to shut down on 2027-01-06; after that, pass a current model with `--model` (the reference points new integrations to the Realtime API, which this script does not use).
- **ElevenLabs: NOT verified.** The docs site was unreachable from our environment. The script uses the long-standing endpoint `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128` with header `xi-api-key` and body `{"text", "model_id"}`. Check it against https://elevenlabs.io/docs/api-reference/text-to-speech/convert before the first paid run, and check that your chosen model supports Persian.
- Tests (`tests/test_extensions.py`) cover parsing, dry-run and key redaction with no network. No live API call has been made by us.
