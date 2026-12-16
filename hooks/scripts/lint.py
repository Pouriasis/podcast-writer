#!/usr/bin/env python3
"""podcast-writer PostToolUse hook (Write|Edit): lint episode Markdown after it is written.

For a .md file inside an `episodes/` folder:
  * Persian files: fa_text.py check (Arabic ي/ك, half-spaces, Latin digits in Persian prose);
  * 07-social.md: social_limits.py (platform character limits and warnings).
Findings go back to Claude as additionalContext (at most ~30 lines). Silent when clean, for other
files, and on any internal error (always exit 0). Reads the hook JSON on stdin; standard library only.
"""
import json
import os
import re
import sys
from pathlib import Path

MAX_LINES = 30


def scripts_dir():
    root = os.environ.get("CLAUDE_PLUGIN_ROOT")
    cands = [Path(root) / "skills" / "podcast-writer" / "scripts"] if root else []
    cands.append(Path(__file__).resolve().parents[2] / "skills" / "podcast-writer" / "scripts")
    for c in cands:
        if (c / "fa_text.py").is_file():
            return c
    return None


def is_persian(text):
    letters = re.findall(r"[A-Za-z؀-ۿ]", text)
    fa = sum(1 for c in letters if not c.isascii())
    return fa >= 20 and fa / max(1, len(letters)) > 0.3


def lint(path):
    sd = scripts_dir()
    if sd is None:
        return []
    sys.path.insert(0, str(sd))
    import fa_text  # noqa: E402
    import social_limits  # noqa: E402

    text = Path(path).read_text(encoding="utf-8-sig")
    out = []
    if is_persian(text):
        findings = fa_text.check_text(text)
        if findings:
            out.append(f"Persian orthography ({len(findings)}; review, then fix with: "
                       f"python \"{sd / 'fa_text.py'}\" fix --write \"{path}\"):")
            for f in findings:
                a, b = fa_text.show(f)
                out.append(f"  line {f['line']}:{f['col']} {f['kind']}: {a} -> {b}")
    if Path(path).name == "07-social.md":
        rows = social_limits.problems(social_limits.check_text(text))
        if rows:
            out.append(f"Platform limits ({len(rows)}):")
            out.extend("  " + r for r in rows)
    return out


def main():
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        fp = (payload.get("tool_input") or {}).get("file_path")
        if not fp or not fp.lower().endswith(".md"):
            return
        full = os.path.abspath(os.path.join(payload.get("cwd") or os.getcwd(), fp))
        parts = [p.lower() for p in re.split(r"[\\/]+", full)[:-1]]
        if "episodes" not in parts or not os.path.isfile(full):
            return
        lines = lint(full)
        if not lines:
            return
        if len(lines) > MAX_LINES:
            more = len(lines) - (MAX_LINES - 1)
            lines = lines[:MAX_LINES - 1] + [f"  … and {more} more line(s): run the script for the full list"]
        msg = f"podcast-writer lint for {os.path.basename(full)}:\n" + "\n".join(lines)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                 "additionalContext": msg[:9000]}}, ensure_ascii=False))
    except Exception:  # never break a session
        pass


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    main()
    sys.exit(0)
