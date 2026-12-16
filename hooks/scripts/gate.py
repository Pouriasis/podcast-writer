#!/usr/bin/env python3
"""podcast-writer PreToolUse hook (Write|Edit): the technical onboarding gate.

Denies writing a file inside a project's `episodes/` or `seasons/` folder until that project's
show-bible.md exists and its frontmatter says `onboarding: complete`. The bible is looked for in the
working directory and its parents up to the folder that holds `episodes/` (or `seasons/`), and in
that folder itself. Never blocks show-bible.md, anything under show-profile/ or examples/, or any
file outside episodes/ and seasons/. On any internal error it allows silently (exit 0, no output).
Reads the hook JSON on stdin; standard library only.
"""
import json
import os
import re
import sys

GATED = {"episodes", "seasons"}
EXEMPT_DIRS = {"show-profile", "examples"}


def bible_complete(path):
    try:
        with open(path, encoding="utf-8-sig") as fh:
            text = fh.read(20000)
    except OSError:
        return False
    lines = text.replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        return False
    for ln in lines[1:]:
        if ln.strip() == "---":
            return False
        m = re.match(r"^\s*onboarding\s*:\s*['\"]?([A-Za-z_-]+)['\"]?\s*(?:#.*)?$", ln)
        if m:
            return m.group(1).lower() == "complete"
    return False


def decide(payload):
    """Return a deny reason, or None to allow."""
    tool_input = payload.get("tool_input") or {}
    fp = tool_input.get("file_path") or tool_input.get("path")
    if not fp:
        return None
    cwd = payload.get("cwd") or os.getcwd()
    full = os.path.normpath(os.path.abspath(os.path.join(cwd, fp)))
    parts = re.split(r"[\\/]+", full)
    if os.path.basename(full).lower() == "show-bible.md":
        return None
    if any(p.lower() in EXEMPT_DIRS for p in parts[:-1]):
        return None
    idx = max((i for i, p in enumerate(parts[:-1]) if p.lower() in GATED), default=None)
    if idx is None:
        return None
    root = os.path.dirname(os.path.join(os.sep.join(parts[:idx + 1]) or os.sep))
    if re.fullmatch(r"[A-Za-z]:", root):
        root += os.sep
    candidates = [root]
    c = os.path.normpath(os.path.abspath(cwd))
    root_n = os.path.normcase(os.path.normpath(root))
    c_n = os.path.normcase(c)
    if c_n == root_n or c_n.startswith(root_n.rstrip(os.sep) + os.sep):
        while True:
            candidates.insert(0, c)
            if os.path.normcase(c) == root_n:
                break
            parent = os.path.dirname(c)
            if parent == c:
                break
            c = parent
    for d in candidates:
        if bible_complete(os.path.join(d, "show-bible.md")):
            return None
    folder = parts[idx]
    return (
        f"podcast-writer onboarding gate: files in {folder}/ can't be written yet, because this project "
        f"has no show-bible.md with `onboarding: complete` in its frontmatter (looked in {root}). "
        "Stop the episode work, tell the user in one sentence that the plugin first needs to know the show, "
        "and run onboarding with /podcast-writer:podcast-bible (quick start is fine). Only the user's "
        "confirmation of the summary completes onboarding; never set `onboarding: complete` yourself to "
        "get past this gate."
    )


def main():
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        if payload.get("tool_name") not in (None, "Write", "Edit", "MultiEdit"):
            return
        reason = decide(payload)
        if reason:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": reason,
            }}))
    except Exception:  # never break a session
        pass


if __name__ == "__main__":
    main()
    sys.exit(0)
