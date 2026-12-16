#!/usr/bin/env bash
# Manual installer for podcast-writer (macOS, Linux, Git Bash on Windows).
#
# Use this when you cannot or do not want to use the Claude Code plugin system
# (/plugin install), or to install the skills for Codex and other agent tools.
#
#   ./install.sh                     install for Claude Code into ~/.claude
#   ./install.sh --target codex      install for Codex into ~/.agents
#   ./install.sh --dir <path>        install into <path>/skills and <path>/agents
#   ./install.sh --dry-run           show what would happen, change nothing
#   ./install.sh --uninstall         remove what this script installs
#
# The script only copies files. It never edits settings files and never deletes
# anything, except with --uninstall, and then only the podcast-* skill folders,
# the plugin's own agent files and the podcast-writer-hooks folder.

set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="claude"
BASE=""
DRY_RUN=0
UNINSTALL=0
FORCE=0

usage() {
  cat <<'EOF'
Usage: install.sh [--target claude|codex] [--dir <path>] [--dry-run] [--uninstall] [--force]

  --target claude   (default) skills -> ~/.claude/skills, agents -> ~/.claude/agents
  --target codex    skills -> ~/.agents/skills, agents -> ~/.agents/agents
  --dir <path>      use <path> as the base folder instead (skills/ and agents/ inside it)
  --dry-run         print every action without changing anything
  --uninstall       remove the podcast-* skills, this plugin's agents and hooks folder
  --force           overwrite an agent file with the same name that is not ours
  -h, --help        show this help
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --target)
      [ $# -ge 2 ] || { echo "error: --target needs a value (claude or codex)" >&2; exit 2; }
      TARGET="$2"; shift 2 ;;
    --target=*) TARGET="${1#*=}"; shift ;;
    --dir)
      [ $# -ge 2 ] || { echo "error: --dir needs a path" >&2; exit 2; }
      BASE="$2"; shift 2 ;;
    --dir=*) BASE="${1#*=}"; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    --uninstall) UNINSTALL=1; shift ;;
    --force) FORCE=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "error: unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

case "$TARGET" in
  claude) DEFAULT_BASE="$HOME/.claude" ;;
  codex)  DEFAULT_BASE="$HOME/.agents" ;;
  *) echo "error: --target must be claude or codex" >&2; exit 2 ;;
esac
[ -n "$BASE" ] || BASE="$DEFAULT_BASE"
# Make BASE absolute without requiring it to exist.
case "$BASE" in
  /*|[A-Za-z]:*) ;;
  *) BASE="$(pwd)/$BASE" ;;
esac
BASE="${BASE%/}"

SKILLS_DIR="$BASE/skills"
AGENTS_DIR="$BASE/agents"
HOOKS_DIR="$BASE/podcast-writer-hooks"

[ -d "$SRC/skills" ] && [ -d "$SRC/agents" ] || {
  echo "error: run this script from a copy of the podcast-writer repository (skills/ and agents/ not found next to it)" >&2
  exit 2
}

run() {
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "  [dry-run] $*"
  else
    "$@"
  fi
}

# Windows-friendly path for settings.json (C:/Users/... instead of /c/Users/...).
native_path() {
  if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s\n' "$1"; fi
}

# An agent file is "ours" if its frontmatter description mentions podcast.
is_our_agent() {
  head -n 6 "$1" 2>/dev/null | grep -qi '^description:.*podcast'
}

# The bare "podcast" folder (the /podcast menu) is a common name, so it is only
# overwritten or removed when its SKILL.md says it belongs to podcast-writer.
is_our_skill() {
  [ "$(basename "$1")" != "podcast" ] && return 0
  [ ! -e "$1" ] && return 0
  head -n 6 "$1/SKILL.md" 2>/dev/null | grep -qi '^description:.*podcast-writer'
}

skill_names() {
  for d in "$SRC"/skills/podcast/ "$SRC"/skills/podcast-*/; do
    [ -f "$d/SKILL.md" ] && basename "$d"
  done
}

agent_files() {
  for f in "$SRC"/agents/*.md; do
    [ -f "$f" ] && basename "$f"
  done
}

[ "$DRY_RUN" -eq 1 ] && echo "Dry run: nothing will be changed."
echo "Source:  $SRC"
echo "Target:  $TARGET"
echo "Base:    $BASE"
echo

# ---------------------------------------------------------------- uninstall
if [ "$UNINSTALL" -eq 1 ]; then
  echo "Removing podcast-writer from $BASE"
  removed=0
  for name in $(skill_names); do
    if [ -d "$SKILLS_DIR/$name" ]; then
      if ! is_our_skill "$SKILLS_DIR/$name"; then
        echo "  keep skill    $SKILLS_DIR/$name (not a podcast-writer skill)"
        continue
      fi
      echo "  remove skill  $SKILLS_DIR/$name"
      run rm -rf "$SKILLS_DIR/$name"
      removed=$((removed + 1))
    fi
  done
  for file in $(agent_files); do
    dest="$AGENTS_DIR/$file"
    if [ -f "$dest" ]; then
      if is_our_agent "$dest"; then
        echo "  remove agent  $dest"
        run rm -f "$dest"
        removed=$((removed + 1))
      else
        echo "  keep agent    $dest (not a podcast-writer agent)"
      fi
    fi
  done
  if [ -d "$HOOKS_DIR" ]; then
    echo "  remove hooks  $HOOKS_DIR"
    run rm -rf "$HOOKS_DIR"
    removed=$((removed + 1))
  fi
  echo
  if [ "$DRY_RUN" -eq 1 ]; then echo "Would remove $removed item(s)."; else echo "Removed $removed item(s)."; fi
  if [ "$TARGET" = "claude" ]; then
    echo "If you added the podcast-writer hooks to ~/.claude/settings.json, remove those entries by hand."
  fi
  exit 0
fi

# ------------------------------------------------------------------ install
echo "Installing skills into $SKILLS_DIR"
run mkdir -p "$SKILLS_DIR"
count=0
for name in $(skill_names); do
  if [ "$FORCE" -eq 0 ] && ! is_our_skill "$SKILLS_DIR/$name"; then
    echo "  SKIP skill    $name (a different skill with this name already exists; use --force to overwrite)"
    continue
  fi
  echo "  copy skill    $name"
  run mkdir -p "$SKILLS_DIR/$name"
  run cp -R "$SRC/skills/$name/." "$SKILLS_DIR/$name/"
  count=$((count + 1))
done
# Python caches are never needed in the installed copy.
if [ "$DRY_RUN" -eq 0 ]; then
  find "$SKILLS_DIR" -path "$SKILLS_DIR/podcast*" -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
fi

echo "Installing agents into $AGENTS_DIR"
run mkdir -p "$AGENTS_DIR"
skipped=0
for file in $(agent_files); do
  dest="$AGENTS_DIR/$file"
  if [ -f "$dest" ] && ! is_our_agent "$dest" && [ "$FORCE" -eq 0 ]; then
    echo "  SKIP agent    $file (a different agent with this name already exists; use --force to overwrite)"
    skipped=$((skipped + 1))
    continue
  fi
  echo "  copy agent    $file"
  run cp "$SRC/agents/$file" "$dest"
done

if [ "$TARGET" = "claude" ] && [ -d "$SRC/hooks" ]; then
  echo "Installing hook scripts into $HOOKS_DIR"
  run mkdir -p "$HOOKS_DIR"
  run cp -R "$SRC/hooks/." "$HOOKS_DIR/"
fi

echo
echo "Installed $count skill(s)."
[ "$skipped" -gt 0 ] && echo "Skipped $skipped agent(s) because of a name clash. Rename your own agent or rerun with --force."

# ------------------------------------------------------------ next steps
echo
echo "Commands"
echo "  A manual install is not namespaced. Call the skills without the plugin prefix:"
echo "    /podcast-writer, /podcast-review, /podcast-script, /podcast-release, ..."
echo "  (With the plugin system they are /podcast-writer:podcast-review and so on.)"

if [ "$TARGET" = "claude" ]; then
  echo
  echo "Hooks (optional, not applied)"
  if [ -f "$SRC/hooks/hooks.json" ]; then
    hooks_native="$(native_path "$HOOKS_DIR")"
    base_native="$(native_path "$BASE")"
    echo "  A manual install cannot register hooks for you. To enable the onboarding gate and the"
    echo "  Persian/character-limit lint, merge this \"hooks\" block into ~/.claude/settings.json by hand:"
    echo
    sed -e "s#\${CLAUDE_PLUGIN_ROOT}/hooks#${hooks_native}#g" \
        -e "s#\${CLAUDE_PLUGIN_ROOT}#${base_native}#g" \
        "$SRC/hooks/hooks.json" | sed 's/^/    /'
    echo
  else
    echo "  This copy has no hooks/hooks.json, so there is nothing to add."
  fi
  echo
  echo "Restart Claude Code (or start a new session) so it loads the new skills and agents."
else
  echo
  echo "Codex and other agent tools"
  echo "  1. Restart Codex and run /skills to check that the podcast-* skills are listed."
  echo "  2. Add the instructions in AGENTS.md so the tool knows how to run the pipeline without"
  echo "     subagents. Either copy it into your project root, or append it to ~/.codex/AGENTS.md:"
  echo "       cp \"$SRC/AGENTS.md\" ./AGENTS.md"
  echo "       cat \"$SRC/AGENTS.md\" >> ~/.codex/AGENTS.md"
  echo "  Hooks and subagents are Claude Code features; they are not used here."
fi

if command -v python3 >/dev/null 2>&1 || command -v python >/dev/null 2>&1 || command -v py >/dev/null 2>&1; then
  echo
  echo "Python found: helper scripts (counts, Persian checks, Word/PDF export) will work."
else
  echo
  echo "Python 3 not found. Everything still works, but counts are estimated and Word/PDF export is off."
fi
