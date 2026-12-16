#!/usr/bin/env python3
"""Clean a podcast recording with ffmpeg: trim silence and normalize loudness.

  py clean_audio.py episode.wav                    # podcast: -16 LUFS
  py clean_audio.py clip.wav --target video        # social video: -14 LUFS
  py clean_audio.py episode.wav --shorten-pauses 1.5 --keep-pause 0.6
  py clean_audio.py episode.wav --dry-run          # print the ffmpeg command only
  py clean_audio.py clip.mp4 --measure-only --target video

Steps: trims leading and trailing silence, optionally shortens every pause
longer than --shorten-pauses seconds to --keep-pause seconds, then applies
ffmpeg's loudnorm (single pass, true peak -1.5 dBTP). The original file is never
changed; the result is written to <name>_clean.<ext> next to it.

Needs ffmpeg on PATH (this script never installs it; --dry-run works without it).
Exit codes: 0 ok, 1 problem (ffmpeg missing or failed), 2 usage error.
"""
import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

TARGETS = {"podcast": -16.0, "video": -14.0}
INSTALL_HINT = (
    "ffmpeg not found on PATH. Install it yourself, for example:\n"
    "  Windows: winget install Gyan.FFmpeg\n"
    "  macOS:   brew install ffmpeg\n"
    "  Linux:   sudo apt install ffmpeg"
)
CODECS = {".mp3": ["-c:a", "libmp3lame", "-b:a", "192k"], ".m4a": ["-c:a", "aac", "-b:a", "192k"],
          ".aac": ["-c:a", "aac", "-b:a", "192k"], ".wav": ["-c:a", "pcm_s16le"],
          ".flac": ["-c:a", "flac"], ".ogg": ["-c:a", "libopus", "-b:a", "128k"],
          ".opus": ["-c:a", "libopus", "-b:a", "128k"]}


def build_filter(args, lufs):
    th = f"{args.threshold}dB"
    trim = f"silenceremove=start_periods=1:start_duration=0.1:start_threshold={th}"
    parts = []
    if not args.no_trim:
        # leading silence, then the same on the reversed signal for trailing silence
        parts += [trim, "areverse", trim, "areverse"]
    if args.shorten_pauses:
        parts.append(f"silenceremove=stop_periods=-1:stop_duration={args.shorten_pauses}"
                     f":stop_silence={args.keep_pause}:stop_threshold={th}")
    parts.append(f"loudnorm=I={lufs}:TP=-1.5:LRA=11")
    return ",".join(parts)


def output_path(src, suffix="_clean"):
    return src.with_name(f"{src.stem}{suffix}{src.suffix}")


def clean_command(src, dst, args, lufs):
    cmd = ["ffmpeg", "-hide_banner", "-i", str(src), "-af", build_filter(args, lufs), "-ar", "48000"]
    if src.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm"):
        cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += CODECS.get(src.suffix.lower(), [])
    cmd += ["-y" if args.overwrite else "-n", str(dst)]
    return cmd


def measure_command(src, lufs):
    return ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af",
            f"loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]


def quote(cmd):
    if sys.platform.startswith("win"):
        return subprocess.list2cmdline(cmd)
    return " ".join(shlex.quote(c) for c in cmd)


def parse_measure(stderr):
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, re.S)
    return json.loads(m.group(0)) if m else None


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="audio or video file")
    ap.add_argument("--target", choices=sorted(TARGETS), default="podcast", help="podcast = -16 LUFS, video = -14 LUFS")
    ap.add_argument("--lufs", type=float, help="custom integrated loudness target (overrides --target)")
    ap.add_argument("--threshold", type=float, default=-50.0, help="silence threshold in dB (default -50)")
    ap.add_argument("--no-trim", action="store_true", help="keep leading and trailing silence")
    ap.add_argument("--shorten-pauses", type=float, metavar="SEC", help="shorten pauses longer than SEC seconds")
    ap.add_argument("--keep-pause", type=float, default=0.6, metavar="SEC", help="pause length to keep (default 0.6)")
    ap.add_argument("--out", help="output file (default <name>_clean.<ext>)")
    ap.add_argument("--overwrite", action="store_true", help="replace an existing *_clean output (never the original)")
    ap.add_argument("--measure-only", action="store_true", help="only measure loudness, write nothing")
    ap.add_argument("--dry-run", action="store_true", help="print the ffmpeg command and exit")
    ap.add_argument("--json", action="store_true")
    return ap


def main(argv=None):
    ap = build_parser()
    args = ap.parse_args(argv)
    if args.shorten_pauses is not None and args.shorten_pauses <= args.keep_pause:
        ap.error("--shorten-pauses must be longer than --keep-pause")
    src = Path(args.input)
    lufs = args.lufs if args.lufs is not None else TARGETS[args.target]
    dst = Path(args.out) if args.out else output_path(src)
    if dst.resolve() == src.resolve():
        print("error: output would overwrite the original; choose another --out", file=sys.stderr)
        return 2

    cmd = measure_command(src, lufs) if args.measure_only else clean_command(src, dst, args, lufs)
    if args.dry_run:
        if args.json:
            print(json.dumps({"command": cmd, "output": None if args.measure_only else str(dst),
                              "target_lufs": lufs, "ffmpeg_found": bool(shutil.which("ffmpeg"))}, indent=2))
        else:
            print(quote(cmd))
        return 0

    if not src.is_file():
        print(f"error: file not found: {src}", file=sys.stderr)
        return 2
    if not shutil.which("ffmpeg"):
        print(INSTALL_HINT, file=sys.stderr)
        return 1
    if not args.measure_only and dst.exists() and not args.overwrite:
        print(f"error: {dst} exists; use --overwrite to replace it", file=sys.stderr)
        return 2

    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        print(proc.stderr[-2000:], file=sys.stderr)
        return 1
    if args.measure_only:
        data = parse_measure(proc.stderr)
        if not data:
            print("error: could not read loudnorm measurement", file=sys.stderr)
            return 1
        result = {"file": str(src), "integrated_lufs": float(data["input_i"]),
                  "true_peak_dbtp": float(data["input_tp"]), "lra": float(data["input_lra"]),
                  "target_lufs": lufs}
        result["within_1lu"] = abs(result["integrated_lufs"] - lufs) <= 1.0
        print(json.dumps(result, indent=2) if args.json else
              f"{src.name}: {result['integrated_lufs']} LUFS, true peak {result['true_peak_dbtp']} dBTP "
              f"(target {lufs}; {'OK' if result['within_1lu'] else 'off by more than 1 LU'})")
        return 0 if result["within_1lu"] else 1
    print(json.dumps({"output": str(dst), "target_lufs": lufs}) if args.json else f"Wrote {dst} (target {lufs} LUFS)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
