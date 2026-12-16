# Installation

Three ways to install podcast-writer:

1. [Plugin install](#1-plugin-install-recommended) in Claude Code (recommended). You get the skills, agents and hooks, and updates.
2. [Manual install](#2-manual-install) with `install.ps1` or `install.sh`, for Claude Code without the plugin system.
3. [Codex and other tools](#3-codex-and-other-agent-tools), which read Agent Skills.

## 1. Plugin install (recommended)

You need [Claude Code](https://claude.com/product/claude-code).

**Send each command as its own message.** Claude Code runs one `/plugin` command per message. If you paste two at once, you get `/plugin only works on a single line`.

**Step 1.** Add the marketplace. Send this, and wait until it says the marketplace was added:

```
/plugin marketplace add Pouriasis/podcast-writer
```

**Step 2.** Install the plugin. Then send:

```
/plugin install podcast-writer@podcast-writer
```

**Step 3.** Restart Claude Code, or start a new session, so the plugin loads.

**Step 4.** Check it worked. Type `/podcast` and you should see the `podcast-writer:podcast-*` commands. Then ask for an episode, or run:

```
/podcast-writer:podcast-bible
```

The first run sets up your show (onboarding). Nothing else works until that is done.

### Updating

Send each as its own message:

```
/plugin marketplace update podcast-writer
```

```
/plugin install podcast-writer@podcast-writer
```

Then restart Claude Code. Your `show-bible.md`, `show-profile/` and `episodes/` live in your project, not in the plugin, so updates never touch them.

### Uninstalling

```
/plugin uninstall podcast-writer@podcast-writer
```

Optionally, remove the marketplace too:

```
/plugin marketplace remove podcast-writer
```

Your show files stay in your project. Delete them yourself if you want them gone.

## 2. Manual install

Use this if you can't use `/plugin` (for example, plugins are disabled where you work) or you want plain user-level skills.

The installer **copies** files. It never edits your settings and never deletes anything, except with `--uninstall`, and then only the `podcast-*` skill folders, this plugin's agent files and its `podcast-writer-hooks` folder. If you already have your own agent with the same name (for example `editor.md`), it is skipped unless you add `--force`.

**Get the code:**

```
git clone https://github.com/Pouriasis/podcast-writer.git
cd podcast-writer
```

(Or download the ZIP from GitHub and unzip it.)

**Windows (PowerShell):**

```
powershell -ExecutionPolicy Bypass -File .\install.ps1 --dry-run
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

**macOS, Linux, Git Bash:**

```
./install.sh --dry-run
./install.sh
```

`--dry-run` shows every step without changing anything. Run it first.

### Options

| Option | Does |
|---|---|
| `--target claude` | Default. Skills to `~/.claude/skills/`, agents to `~/.claude/agents/`, hook scripts to `~/.claude/podcast-writer-hooks/`. |
| `--target codex` | Skills to `~/.agents/skills/`, agents to `~/.agents/agents/`. See [Codex](#3-codex-and-other-agent-tools). |
| `--dir <path>` | Use `<path>` instead: `<path>/skills/` and `<path>/agents/`. For example `--dir .claude` installs into the current project only. |
| `--dry-run` | Print what would happen. Change nothing. |
| `--uninstall` | Remove what the installer installs. Combine with the same `--target`/`--dir` you installed with. |
| `--force` | Overwrite an agent file with the same name even if it isn't one of ours. |

In PowerShell, the one-dash forms work too: `-Target codex`, `-Dir <path>`, `-DryRun`, `-Uninstall`.

### Differences from the plugin install

- **Commands are not namespaced.** Type `/podcast-review`, not `/podcast-writer:podcast-review`. The full episode is `/podcast-writer`.
- **Agents are not namespaced either.** They are called `researcher`, `editor` and so on.
- **Hooks are not registered.** The installer prints a `"hooks"` block with absolute paths. If you want the onboarding gate and the Persian/character-limit lint, merge that block into `~/.claude/settings.json` yourself. Gate 0 still works without hooks, because every skill and agent checks it too.
- **No automatic updates.** To update, `git pull` and run the installer again. It copies over the old files. Files that were removed in a newer version stay behind; run `--uninstall` first for a clean copy.

Restart Claude Code after installing.

### Uninstall a manual install

```
./install.sh --uninstall
```

```
powershell -ExecutionPolicy Bypass -File .\install.ps1 --uninstall
```

If you added the hooks block to `~/.claude/settings.json`, remove it by hand.

## 3. Codex and other agent tools

Codex and several other tools read [Agent Skills](https://agentskills.io) (`SKILL.md` folders). They don't have Claude Code's subagents or hooks, so the orchestrator runs each stage itself, one at a time.

```
./install.sh --target codex
```

```
powershell -ExecutionPolicy Bypass -File .\install.ps1 --target codex
```

This copies the skills to `~/.agents/skills/` and the agent instructions to `~/.agents/agents/` (the orchestrator reads them from there). Then:

1. Add the repository's [`AGENTS.md`](../AGENTS.md) to your project root, or append it to `~/.codex/AGENTS.md`. The installer prints both commands.
2. Restart Codex and run `/skills` to check the `podcast-*` skills are listed. Where tools look for skills changes between versions, so check your tool's docs if they don't show up. For a single project, `--dir .agents` installs into the project's `.agents/skills/`.

Limitations: no hooks, no subagents, no parallel packaging stage. Gate 0 and the other gates still apply. See [AGENTS.md](../AGENTS.md).

## Optional: Python and a browser

Nothing below is required. Without it, the plugin still writes everything; counts are estimated and Word/PDF export is off.

- **Python 3.10 or newer** for exact word, runtime and character counts, Persian checks, the episode page, Word export and the hooks. Standard library only; there is nothing to `pip install`.
  - Windows: install from [python.org](https://www.python.org/downloads/) and tick "Add python.exe to PATH". If typing `python` opens the Microsoft Store, that's a shortcut, not Python. The `py` launcher from python.org works too.
  - macOS: `brew install python` or python.org. Linux: your package manager's `python3`.
- **Chrome, Edge or Chromium** for PDF export. Any recent version. The fonts are bundled, so export does not use the network.

Check with `python --version` (or `py --version`, `python3 --version`).

## Optional: extensions

Extensions add features that need extra software. Each one is off until its requirements are installed, and each skill tells you what's missing. Details are in [EXTENSIONS.md](EXTENSIONS.md).

| Extension | Skill | You need |
|---|---|---|
| Video rendering | `podcast-video` (layer 2) | Kinetograph and ffmpeg |
| Audio | `podcast-audio` | ffmpeg; Whisper (a local install, or an API you choose) |
| TTS voice | `podcast-voice` | an account and API key with a TTS provider |
| Docs sync | `podcast-sync` | a Notion or Google Docs connector set up in Claude |

The video plan (`08-video-plan.json`) works without any extension.
