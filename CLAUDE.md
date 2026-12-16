# CLAUDE.md — working on this repository

This file is for contributors (people and Claude) changing podcast-writer itself. Users don't need it.

## What this repo is

A Claude Code plugin: skills, agents, hooks and standard-library Python scripts that write podcast episodes in English and Persian. Overview: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Commands: [docs/COMMANDS.md](docs/COMMANDS.md).

## Layout

```
.claude-plugin/        plugin.json, marketplace.json (version lives in both)
agents/                one .md per subagent
skills/
  podcast-writer/      orchestrator + shared references/, scripts/, templates/, assets/
  podcast/             the /podcast menu and router
  podcast-*/           one skill per job, each a SKILL.md
hooks/                 hooks.json + hooks/scripts/
extensions/            optional add-ons (kinetograph, audio, tts, docs-sync)
examples/              demo episodes for fictional shows
tests/                 unittest, standard library only
tools/validate_plugin.py
docs/                  user documentation
install.ps1, install.sh   manual installers
```

## Never commit

- `/episodes/`, `/show-bible.md`, `/show-profile/`. These are local test shows and are gitignored. Don't copy text, show names or host names from them into any repo file.
- Secrets, API keys, `.claude/settings.local.json`.
- `__pycache__/`, generated exports, rendered audio or video.

## Conventions

**Skills**
- Folder name equals the frontmatter `name`, prefixed `podcast-` (the orchestrator is `podcast-writer`). The one exception is `podcast`, the `/podcast` command menu and router: it writes nothing and launches no agents.
- Frontmatter: `name`, `description` (what it does, when to use it, and when not to, naming the skill that owns that), `argument-hint` when it takes arguments.
- Body sections: purpose; Gate 0 (no work until `show-bible.md` has `onboarding: complete`, except `podcast-bible` and the `podcast` menu); inputs; steps (which agent, with the same context block as the orchestrator's Step 2); outputs (file names); "Ends at handoff: never publishes or uploads anything"; `## Common mistakes` with dated lines (`- YYYY-MM-DD: ...`).
- Shared rules live once in `skills/podcast-writer/references/`. Link to them (`../podcast-writer/references/formats.md`); don't copy them.
- Small asks stay small. A request for one title must not run the pipeline.

**Agents**
- Frontmatter: `name`, `description`, `tools`, `model`, `maxTurns` (camelCase). Every writing agent checks the onboarding gate itself and replies `ONBOARDING_REQUIRED` otherwise.
- Give agents the fewest tools they need.

**Everyone**
- Files and instructions in English; outputs follow the show's language.
- Nothing publishes, posts, uploads or emails. Work ends where the user takes over.
- Never invent facts, quotes or guest answers. Unverified claims get `[VERIFY]`.

**Scripts** (`skills/podcast-writer/scripts/`, `tools/`, extension scripts)
- Python 3.10+, standard library only, cross-platform. Document `py` on Windows.
- `--help`; exit `0` ok, `1` problems found, `2` usage error; `--json` where useful.
- UTF-8 everywhere (Persian). Use `pathlib`; no shell-only tricks.

**Hooks**
- Never crash a session: on any internal error, exit 0 with no output.
- Must do nothing (silently) when Python is missing.
- Only act on podcast files; ignore everything else.

**Docs**
- Plain English, short sentences. Each `/plugin` command in its own code block (users must send them one per message).
- When you add or rename a skill, update `docs/COMMANDS.md`, the README tables and `install.*` output if relevant.

## Before you commit

1. `python tools/validate_plugin.py` passes (use `py` on Windows if needed).
2. `python -m unittest discover -s tests` passes.
3. `git status` shows no episodes, Show Bible or show-profile files.
4. For a release: bump the version in **both** `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (top-level `metadata.version` and the plugin entry).
5. Add a `CHANGELOG.md` entry: what changed, and honestly what was and wasn't tested.
6. If you changed the installers, run both with `--dry-run` and once into a temp `--dir`, including `--uninstall`.
