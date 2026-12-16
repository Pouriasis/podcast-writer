# Optional extensions

The core plugin writes words. Four optional extensions help with what comes after. None is required, none installs anything on its own, and none publishes, uploads or shares anything.

| Extension | Skill | What it does | Needs |
|---|---|---|---|
| Video (`extensions/kinetograph/`) | `/podcast-writer:podcast-video` | Always: `08-video-plan.json` + `08-video-plan.md` (video-producer agent). Optional: render with Kinetograph | Plan: nothing. Render: Node.js 22+ and Kinetograph (user installs) |
| Audio (`extensions/audio/`) | `/podcast-writer:podcast-audio` | Transcribe a recording to `.srt`/`.txt`; trim silence and normalize loudness | Python 3.10+; faster-whisper or openai-whisper; ffmpeg |
| Voice (`extensions/tts/`) | `/podcast-writer:podcast-voice` | AI voice for the trailer's `(new VO)` lines + cue sheet | `OPENAI_API_KEY` or `ELEVENLABS_API_KEY` (paid) |
| Docs sync (`extensions/docs-sync/`) | `/podcast-writer:podcast-sync` | Copy deliverables to Notion / Google Docs via the user's connectors, or `.docx` for manual upload | A connected Notion or Google connector, or nothing (`.docx`) |

## Video
- Plan format: `skills/podcast-video/references/video-plan.schema.json` (JSON Schema 2020-12) and `video-plan.md` (asset types, caption timing, safe areas, CapCut/Canva recipe).
- Rendering uses [Kinetograph](https://github.com/0xS4N4TG/kinetograph) (Apache-2.0, beta), installed by the user. We don't bundle or copy it or its skills. Detection: `npx --no-install kinetograph doctor`. Install (only after the user says yes): `npm install kinetograph`, `npx kinetograph doctor`, optionally `npx kinetograph skills update`.
- Before any final render: sample frames, text-overflow check, loudness check (~-14 LUFS), user approval.
- Persian: render one Vazirmatn test card first (TSX, then HTML mode); if both fail, make the videos by hand from the plan.

## Audio
- `transcribe.py`: faster-whisper → openai-whisper → `whisper` CLI, whichever is installed; `--language fa|en`; `--check`, `--dry-run`.
- `clean_audio.py`: ffmpeg `silenceremove` + `loudnorm` to -16 LUFS (podcast) or -14 LUFS (video); keeps the original, writes `*_clean.*`; `--dry-run`, `--measure-only`.
- The skill asks before heavy jobs (model downloads, long transcriptions).

## Voice
- `tts_trailer.py`: dry run by default; sends only with `--yes`; keys from the environment, never logged. Consent and AI-voice labelling notes in the README.

## Docs sync
- No code of its own: uses the session's connectors, or `skills/podcast-writer/scripts/export_doc.py` for `.docx`. Confirms the destination before creating anything; never shares.

## What is verified (2026-12-15)
| Item | Status |
|---|---|
| Kinetograph commands (`npm install kinetograph`, `doctor`, `skills update`, `init`, `init --html`, `render src/index.tsx`, `render html/index.html`), Node 22+, Apache-2.0, v0.4.0 beta | Verified from its GitHub README |
| Kinetograph `--version`, RTL/Arabic-script shaping, captions, resolution/fps options | Not documented there; not verified. No render was run by us |
| OpenAI TTS endpoint, headers, body params, 4096-char limit, voices | Verified from the official API reference; models listed there are scheduled to shut down 2027-01-06 |
| ElevenLabs TTS endpoint (`/v1/text-to-speech/{voice_id}`, `xi-api-key`, `model_id`, `output_format`) | Not verified (docs unreachable from our environment); check before first use |
| Whisper engines and ffmpeg filters | Standard documented APIs/filters; not run in CI |
| Script `--help`, dry-run, no-tool paths, schema JSON | Covered by `tests/test_extensions.py` (no network, no ffmpeg) |
| Notion / Google connectors | Detected per session; not tested end to end |
