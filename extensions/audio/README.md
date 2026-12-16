# Audio extension: transcribe and clean recordings

Two standard-library Python scripts. They use tools you already have and **never install anything**; when a tool is missing they print the install command and stop. Used by `/podcast-writer:podcast-audio`.

## transcribe.py — recording to .srt + .txt
```
py transcribe.py --check                       # which Whisper engines are installed
py transcribe.py episode.mp3 --language fa     # writes episode.srt and episode.txt
py transcribe.py episode.wav --language en --model medium --out-dir transcripts
py transcribe.py episode.mp3 --dry-run         # show what would run
```
Engines, first one found wins (or force one with `--engine`):
1. [faster-whisper](https://github.com/SYSTRAN/faster-whisper): `pip install faster-whisper`. Recommended; no ffmpeg needed.
2. [openai-whisper](https://github.com/openai/whisper): `pip install openai-whisper`, needs ffmpeg.
3. The `whisper` command-line tool (from openai-whisper).

Models download on first use. `small` is the default; `large-v3` is noticeably better for Persian but slow on CPU and about 3 GB. Transcription of a one-hour episode can take from minutes (GPU) to over an hour (CPU, large model).

The `.srt` goes straight into `/podcast-writer:podcast-repurpose` (show notes with real chapters, quotes, posts) and `/podcast-writer:podcast-clips`. **Machine transcripts are drafts**: names, numbers and Persian spelling need a check before anything is quoted.

## clean_audio.py — trim silence, normalize loudness (ffmpeg)
```
py clean_audio.py episode.wav                      # -16 LUFS (podcast)  -> episode_clean.wav
py clean_audio.py clip.wav --target video          # -14 LUFS (social video)
py clean_audio.py episode.wav --shorten-pauses 1.5 --keep-pause 0.6
py clean_audio.py clip.mp4 --measure-only --target video
py clean_audio.py episode.wav --dry-run            # print the ffmpeg command
```
- Trims leading and trailing silence (threshold `--threshold`, default -50 dB).
- Optional: shortens every pause longer than `--shorten-pauses` seconds down to `--keep-pause`. Listen afterwards: it can clip breaths and dramatic pauses.
- Loudness: ffmpeg `loudnorm` single pass, true peak -1.5 dBTP, output 48 kHz. -16 LUFS is the common podcast target; -14 LUFS for social video.
- Never touches the original; writes `<name>_clean.<ext>`, refuses to overwrite an existing output without `--overwrite`.
- Needs ffmpeg on PATH: `winget install Gyan.FFmpeg` (Windows), `brew install ffmpeg` (macOS), `sudo apt install ffmpeg` (Linux).

This is cleanup, not mastering: no noise reduction, EQ or de-essing. For those, use your editor (Audacity, Reaper, Descript, Adobe Podcast).

## Verified
- Both scripts' `--help`, `--check`, `--dry-run` and no-tool paths are covered by `tests/test_extensions.py` (no ffmpeg, no Whisper needed).
- The ffmpeg filters (`silenceremove`, `areverse`, `loudnorm`) are standard ffmpeg filters; the exact trimming result on real recordings has not been tested by us yet. Check the first output by ear.
- faster-whisper / openai-whisper calls follow their documented Python APIs (`WhisperModel(...).transcribe`, `whisper.load_model(...).transcribe`); not run in CI.
