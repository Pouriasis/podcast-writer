#!/usr/bin/env python3
"""Structure checker for the podcast-writer plugin (used by the tests and by CI).

  python tools/validate_plugin.py [PLUGIN_ROOT] [--json]

Checks:
  * .claude-plugin/plugin.json and marketplace.json parse, and their versions match;
  * every skills/*/SKILL.md has frontmatter `name` == folder name, starting with "podcast-"
    (or exactly "podcast", the command menu),
    and a non-empty `description`;
  * every agents/*.md has name (== file name), description, tools, model and maxTurns
    (model: sonnet | opus | haiku | inherit | a full claude-* id; maxTurns: a positive integer);
  * relative paths in SKILL.md and agent files (Markdown links, and `../...` paths in backticks)
    point to files or folders that exist;
  * hooks/hooks.json parses, and every script its commands reference exists;
  * no file in the repo contains a private marker (PRIVATE_MARKERS: the owner's test show).
    Git-ignored files are skipped when git is available; otherwise episodes/, show-bible.md and
    show-profile/ at the root are skipped.
Exit codes: 0 valid, 1 problems found (a readable list), 2 usage error. Standard library only.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def chr_(*codes):
    return "".join(map(chr, codes))


# Text that must never appear in the public repo (owner's private test show), written as code points so
# this file does not contain it. Matching ignores half-spaces, underscores and repeated spaces.
PRIVATE_MARKERS = [
    chr_(0x627, 0x632, 0x20, 0x6a9, 0x62c, 0x627, 0x20, 0x627, 0x648, 0x645, 0x62f, 0x647),  # the owner's show name
]
MODEL_RX = re.compile(r"^(sonnet|opus|haiku|inherit|claude-[A-Za-z0-9.\-]+)$")
TEXT_EXT = {".md", ".py", ".json", ".yml", ".yaml", ".txt", ".sh", ".ps1", ".html", ".css", ".js",
            ".svg", ".toml", ".cfg", ".ini", ".srt", ".vtt", ""}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv"}
ROOT_PRIVATE = {"episodes", "show-bible.md", "show-profile"}


def frontmatter(path):
    """Parse simple YAML frontmatter: key: value, quoted values, and >/| or indented continuations."""
    text = Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None
    data, key = {}, None
    for ln in lines[1:]:
        if ln.strip() == "---":
            return data
        m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", ln)
        if m and not ln.startswith((" ", "\t")):
            key, val = m.group(1), m.group(2).strip()
            if val in (">", "|", ">-", "|-", ">+", "|+"):
                val = ""
            elif len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
                val = val[1:-1]
            data[key] = val
        elif key and ln.strip():
            data[key] = (data[key] + " " + ln.strip()).strip()
    return None  # no closing ---


def load_json(path, problems):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        problems.append(f"{path.as_posix()}: missing")
    except ValueError as e:
        problems.append(f"{path.as_posix()}: invalid JSON ({e})")
    return None


def check_versions(root, problems):
    plugin = load_json(root / ".claude-plugin" / "plugin.json", problems)
    market = load_json(root / ".claude-plugin" / "marketplace.json", problems)
    if not isinstance(plugin, dict) or not isinstance(market, dict):
        return
    version, name = plugin.get("version"), plugin.get("name")
    if not version:
        problems.append("plugin.json: no version")
    entries = [p for p in market.get("plugins", []) if isinstance(p, dict) and p.get("name") == name]
    if not entries:
        problems.append(f"marketplace.json: no plugin entry named {name!r}")
    for e in entries:
        if e.get("version") and e.get("version") != version:
            problems.append(f"version mismatch: plugin.json {version} vs marketplace.json plugin entry {e.get('version')}")
    meta_v = (market.get("metadata") or {}).get("version")
    if meta_v and meta_v != version:
        problems.append(f"version mismatch: plugin.json {version} vs marketplace.json metadata {meta_v}")


def check_skills(root, problems):
    skills = sorted(p for p in (root / "skills").glob("*") if p.is_dir()) if (root / "skills").is_dir() else []
    if not skills:
        problems.append("skills/: no skills found")
    for d in skills:
        f = d / "SKILL.md"
        rel = f.relative_to(root).as_posix()
        if not f.is_file():
            problems.append(f"{rel}: missing")
            continue
        fm = frontmatter(f)
        if fm is None:
            problems.append(f"{rel}: no frontmatter (--- ... ---)")
            continue
        name = fm.get("name", "")
        if name != d.name:
            problems.append(f"{rel}: name {name!r} does not match folder {d.name!r}")
        if name != "podcast" and not name.startswith("podcast-"):
            problems.append(f"{rel}: name {name!r} must start with 'podcast-' (only the /podcast menu is bare 'podcast')")
        if not fm.get("description"):
            problems.append(f"{rel}: description missing")
        check_links(root, f, problems)


def check_agents(root, problems):
    for f in sorted((root / "agents").glob("*.md")) if (root / "agents").is_dir() else []:
        rel = f.relative_to(root).as_posix()
        fm = frontmatter(f)
        if fm is None:
            problems.append(f"{rel}: no frontmatter (--- ... ---)")
            continue
        for key in ("name", "description", "tools", "model", "maxTurns"):
            if not fm.get(key):
                problems.append(f"{rel}: {key} missing")
        if fm.get("name") and fm["name"] != f.stem:
            problems.append(f"{rel}: name {fm['name']!r} does not match file name {f.stem!r}")
        if fm.get("model") and not MODEL_RX.match(fm["model"]):
            problems.append(f"{rel}: model {fm['model']!r} is not sonnet|opus|haiku|inherit|claude-*")
        if fm.get("maxTurns") and not re.fullmatch(r"[1-9]\d*", fm["maxTurns"]):
            problems.append(f"{rel}: maxTurns {fm['maxTurns']!r} is not a positive integer")
        check_links(root, f, problems)


LINK_RX = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
TICK_RX = re.compile(r"`(\.\.?/[^`\s]+)")


def check_links(root, f, problems):
    text = Path(f).read_text(encoding="utf-8-sig")
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    targets = [m.group(1) for m in LINK_RX.finditer(text)] + [m.group(1) for m in TICK_RX.finditer(text)]
    seen = set()
    for t in targets:
        if re.match(r"^[a-z][a-z0-9+.-]*:", t, re.I) or t.startswith(("#", "/", "~", "$")):
            continue
        t = t.split("#")[0].rstrip(".,;:)")
        if not t or any(c in t for c in "<>{}*$") or t in seen:
            continue
        seen.add(t)
        if not (Path(f).parent / t).exists():
            problems.append(f"{Path(f).relative_to(root).as_posix()}: broken relative link {t}")


def check_hooks(root, problems):
    path = root / "hooks" / "hooks.json"
    if not path.exists():
        return
    data = load_json(path, problems)
    if not isinstance(data, dict):
        return
    hooks = data.get("hooks")
    if not isinstance(hooks, dict):
        problems.append("hooks/hooks.json: top-level 'hooks' object missing")
        return
    for event, groups in hooks.items():
        for g in groups or []:
            for h in (g or {}).get("hooks", []):
                cmd = h.get("command", "")
                if h.get("type") != "command" or not cmd:
                    continue
                refs = re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s\"']+)", cmd)
                for r in refs:
                    if not (root / r).exists():
                        problems.append(f"hooks/hooks.json ({event}): missing {r}")
                launcher_dirs = {(root / r).parent for r in refs}
                for arg in re.findall(r"(?:^|\s)([\w.-]+\.py)(?=\s|$)", cmd):
                    if not any((d / arg).is_file() for d in launcher_dirs):
                        problems.append(f"hooks/hooks.json ({event}): script {arg} not found next to the launcher")


def repo_files(root):
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             cwd=root, capture_output=True, timeout=30)
        if out.returncode == 0:
            top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root, capture_output=True,
                                 text=True, timeout=30).stdout.strip()
            if top and Path(top).resolve() == Path(root).resolve():
                return [root / p for p in out.stdout.decode("utf-8", "replace").split("\0") if p]
    except (OSError, subprocess.SubprocessError):
        pass
    files = []
    for p in Path(root).rglob("*"):
        rel = p.relative_to(root).parts
        if not p.is_file() or any(part in SKIP_DIRS for part in rel) or rel[0] in ROOT_PRIVATE:
            continue
        files.append(p)
    return files


def _norm(s):
    return re.sub(r"[\s\u200c_]+", " ", s)


def check_private(root, problems, markers=None):
    markers = [_norm(m) for m in (markers or PRIVATE_MARKERS)]
    for p in repo_files(root):
        if p.suffix.lower() not in TEXT_EXT or not p.is_file():
            continue
        try:
            text = _norm(p.read_text(encoding="utf-8-sig"))
        except (UnicodeDecodeError, OSError):
            continue
        for i, m in enumerate(markers):
            if m in text:
                problems.append(f"{p.relative_to(root).as_posix()}: contains private marker #{i + 1}")


def validate(root, markers=None):
    root = Path(root).resolve()
    problems = []
    check_versions(root, problems)
    check_skills(root, problems)
    check_agents(root, problems)
    check_hooks(root, problems)
    check_private(root, problems, markers)
    return problems


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", default=str(Path(__file__).resolve().parents[1]))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not Path(a.root).is_dir():
        print(f"error: no such folder: {a.root}", file=sys.stderr)
        return 2
    problems = validate(a.root)
    if a.json:
        print(json.dumps({"ok": not problems, "problems": problems}, ensure_ascii=False, indent=2))
    elif problems:
        print(f"{len(problems)} problem(s):")
        for p in problems:
            print(f"  - {p}")
    else:
        print("plugin structure OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
