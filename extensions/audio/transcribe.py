#!/usr/bin/env python3
"""Transcribe a podcast recording to .srt and .txt with Whisper.

Uses whichever is already installed, in this order:
  1. faster-whisper   (Python package `faster_whisper`)
  2. openai-whisper   (Python package `whisper`)
  3. the `whisper` command-line tool
This script never installs anything. If none is found it prints the install
command and exits with code 1.

  py transcribe.py episode.mp3 --language fa
  py transcribe.py episode.wav --language en --model small --out-dir transcripts
  py transcribe.py --check            # report which engines are available
  py transcribe.py episode.mp3 --dry-run

Outputs <name>.srt and <name>.txt next to the input (or in --out-dir). The .srt
feeds /podcast-writer:podcast-repurpose. Exit codes: 0 ok, 1 problem (engine
missing, transcription failed), 2 usage error.
"""
import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ENGINES = ("faster-whisper", "openai-whisper", "cli")
INSTALL_HINT = (
    "No Whisper engine found. Install one yourself, for example:\n"
    "  py -m pip install faster-whisper        (Windows; recommended, needs no ffmpeg)\n"
    "  python3 -m pip install faster-whisper   (macOS/Linux)\n"
    "or: pip install openai-whisper  (needs ffmpeg on PATH)\n"
    "Models download on first use (small: ~460 MB, large-v3: ~3 GB)."
)


def detect():
    """Return {engine: bool} without importing heavy packages."""
    def has_module(name):
        try:
            return importlib.util.find_spec(name) is not None
        except (ImportError, ValueError):
            return False
    return {
        "faster-whisper": has_module("faster_whisper"),
        "openai-whisper": has_module("whisper"),
        "cli": shutil.which("whisper") is not None,
    }


def pick_engine(requested, available):
    if requested != "auto":
        return requested if available.get(requested) else None
    for name in ENGINES:
        if available.get(name):
            return name
    return None


def fmt_ts(seconds):
    ms = int(round(max(0.0, seconds) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(segments):
    out = []
    for i, (start, end, text) in enumerate(segments, 1):
        out.append(f"{i}\n{fmt_ts(start)} --> {fmt_ts(end)}\n{text.strip()}\n")
    return "\n".join(out)


def to_txt(segments):
    return "\n".join(t.strip() for _, _, t in segments if t.strip()) + "\n"


def run_faster_whisper(audio, language, model):
    from faster_whisper import WhisperModel  # optional dependency
    m = WhisperModel(model, device="auto", compute_type="default")
    segs, _info = m.transcribe(str(audio), language=language, vad_filter=True)
    return [(s.start, s.end, s.text) for s in segs]


def run_openai_whisper(audio, language, model):
    import whisper  # optional dependency
    m = whisper.load_model(model)
    result = m.transcribe(str(audio), language=language)
    return [(s["start"], s["end"], s["text"]) for s in result["segments"]]


def cli_command(audio, language, model, out_dir):
    return ["whisper", str(audio), "--language", language, "--model", model,
            "--output_format", "all", "--output_dir", str(out_dir)]


def run_cli(audio, language, model, out_dir):
    cmd = cli_command(audio, language, model, out_dir)
    proc = subprocess.run(cmd)
    if proc.returncode != 0:
        raise RuntimeError(f"whisper CLI exited with {proc.returncode}")
    return None  # the CLI writes .srt and .txt itself


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio", nargs="?", help="recording (mp3, wav, m4a, ...)")
    ap.add_argument("--language", choices=["fa", "en"], default="fa", help="spoken language (default fa)")
    ap.add_argument("--model", default="small", help="Whisper model: tiny, base, small, medium, large-v3 (default small)")
    ap.add_argument("--engine", choices=("auto",) + ENGINES, default="auto")
    ap.add_argument("--out-dir", help="output folder (default: next to the input)")
    ap.add_argument("--check", action="store_true", help="only report which engines are installed")
    ap.add_argument("--dry-run", action="store_true", help="print what would run; transcribe nothing")
    ap.add_argument("--json", action="store_true", help="machine-readable report")
    return ap


def report(data, as_json):
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        for k, v in data.items():
            print(f"{k}: {v}")


def main(argv=None):
    ap = build_parser()
    args = ap.parse_args(argv)
    available = detect()

    if args.check:
        engine = pick_engine("auto", available)
        report({"available": available, "would_use": engine or "none"}, args.json)
        if not engine:
            print(INSTALL_HINT, file=sys.stderr)
        return 0 if engine else 1

    if not args.audio:
        ap.print_usage(sys.stderr)
        print("error: give an audio file (or --check)", file=sys.stderr)
        return 2
    audio = Path(args.audio)
    out_dir = Path(args.out_dir) if args.out_dir else audio.parent
    srt, txt = out_dir / (audio.stem + ".srt"), out_dir / (audio.stem + ".txt")
    engine = pick_engine(args.engine, available)

    if args.dry_run:
        plan = {
            "audio": str(audio), "exists": audio.is_file(), "language": args.language,
            "model": args.model, "engine": engine or "none (not installed)",
            "outputs": [str(srt), str(txt)],
        }
        if engine == "cli":
            plan["command"] = " ".join(cli_command(audio, args.language, args.model, out_dir))
        report(plan, args.json)
        if not engine:
            print(INSTALL_HINT, file=sys.stderr)
        return 0

    if not audio.is_file():
        print(f"error: file not found: {audio}", file=sys.stderr)
        return 2
    if not engine:
        if args.engine != "auto":
            print(f"error: engine '{args.engine}' is not installed.", file=sys.stderr)
        print(INSTALL_HINT, file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Transcribing {audio.name} with {engine} ({args.model}, {args.language}). This can take a while.", file=sys.stderr)
    try:
        if engine == "faster-whisper":
            segments = run_faster_whisper(audio, args.language, args.model)
        elif engine == "openai-whisper":
            segments = run_openai_whisper(audio, args.language, args.model)
        else:
            segments = run_cli(audio, args.language, args.model, out_dir)
    except Exception as exc:  # engine errors vary widely
        print(f"error: transcription failed: {exc}", file=sys.stderr)
        return 1

    if segments is not None:
        srt.write_text(to_srt(segments), encoding="utf-8")
        txt.write_text(to_txt(segments), encoding="utf-8")
    report({"engine": engine, "srt": str(srt), "txt": str(txt),
            "segments": len(segments) if segments is not None else "see CLI output"}, args.json)
    print("Machine transcript: check names, numbers and Persian spelling before quoting it.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
