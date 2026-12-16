# Troubleshooting

If your problem isn't here, [open an issue](https://github.com/Pouriasis/podcast-writer/issues/new/choose). Include your Claude Code version (`claude --version`), your OS, how you installed, and what you typed.

## Installing

**`/plugin only works on a single line`**
You sent two `/plugin` commands in one message. Send them one at a time, and wait for each to finish.

**The marketplace can't be added**
Check the spelling: `/plugin marketplace add Pouriasis/podcast-writer`. If you're behind a proxy or GitHub is blocked, use the [manual install](INSTALLATION.md#2-manual-install).

**The commands or agents don't show up after installing**
Restart Claude Code or start a new session. Plugins load when a session starts. Then type `/podcast` to see the list.

**Plugin install: commands are `/podcast-writer:podcast-...`; manual install: `/podcast-...`**
That's expected. Plugin skills are namespaced; manually installed skills are not.

**The manual installer says `SKIP agent editor.md`**
You already have your own agent with that name. The installer won't overwrite it. Rename your agent, or rerun with `--force` to replace it.

**PowerShell says running scripts is disabled**
Run it this way instead: `powershell -ExecutionPolicy Bypass -File .\install.ps1`. This only affects that one run.

**`./install.sh: Permission denied`**
Run `bash install.sh`, or `chmod +x install.sh` first.

**Codex doesn't list the skills**
Restart Codex and run `/skills`. Check that the skills are in `~/.agents/skills/podcast-*/SKILL.md`. Skill locations can differ between tool versions; check your tool's docs and use `--dir` to install where it looks.

## Onboarding and Gate 0

**Every command asks me to set up my show first**
That's Gate 0. Nothing is written until `show-bible.md` in your project has `onboarding: complete` in its frontmatter. Run `podcast-bible`, or choose quick start (four questions).

**An agent replied `ONBOARDING_REQUIRED`**
Same cause. The agent checked the Show Bible itself and found it missing or incomplete. Finish onboarding, then ask again.

**I finished onboarding but it still asks**
Claude looks for `show-bible.md` in the folder you opened Claude Code in. If you started Claude Code in a different folder, open it in your show's folder, or tell it the path to your Show Bible. Also check the frontmatter at the top of the file still reads `onboarding: complete` (it's easy to delete by accident when editing).

**A write was blocked by a hook**
The onboarding gate hook denies writes to episode files while onboarding is incomplete. The reason it prints says what's missing.

## Writing

**It ran the whole pipeline when I only wanted a title**
Use the specific skill (`podcast-release`) or say "just the titles". If it still happens, please report it; small asks should stay small.

**The script is too long or too short**
Runtime is estimated at 120 spoken words per minute for Persian and 140 for English, music on top. If your pace is different, set it in the Show Bible's benchmarks, or ask `podcast-retro` to learn it from a recorded episode.

**There are `[VERIFY]` tags in the script**
The editor couldn't confirm those claims from the research. Check them yourself before recording, or ask for more research on them. They are highlighted in Word/PDF exports so you don't miss one.

**Persian text has wrong letters or broken half-spaces**
With Python installed, the lint hook and `fa_text.py` catch Arabic «ي»/«ك», missing ZWNJ and mixed digits. Without Python those checks don't run; ask Claude to check the file against the language guide.

**A post is over the platform's character limit**
The limits are in `skills/podcast-writer/references/deliverables.md`. Ask for a shorter version of that post; only the social writer reruns.

## Export and the episode page

**Word/PDF export doesn't work, or counts are "estimated"**
You need Python 3 (see [INSTALLATION.md](INSTALLATION.md#optional-python-and-a-browser)). On Windows, if `python` opens the Microsoft Store, that's a shortcut, not Python: install from python.org or use `py`.

**PDF export fails but Word works**
PDF needs Chrome, Edge or Chromium. Install one, or open the `.docx` and save as PDF.

**Persian looks wrong in the Word file**
Use a recent Word or LibreOffice. The file is right-to-left and uses Vazirmatn; if the font isn't installed, the PDF still embeds it.

**The episode page isn't published as an artifact**
Not every environment can publish artifacts. The page is still saved as `episode.html` in the episode folder; open it in a browser.

## Hooks

**Hooks don't seem to run**
Hooks come with the plugin install only. For a manual install, add the snippet the installer printed to `~/.claude/settings.json`. Hooks also need Python; without it they silently do nothing. That is on purpose: a hook must never break your session.

**A hook error appears in my session**
Hooks are written to exit quietly on any internal error, so this is a bug. Please report it with the message.

## Extensions

**`podcast-video` only writes a plan, no video**
Rendering is layer 2 and needs Kinetograph and ffmpeg. The plan works without them. See [EXTENSIONS.md](EXTENSIONS.md).

**`podcast-audio` says ffmpeg or Whisper is missing**
Install them and make sure they're on your PATH (`ffmpeg -version`). See [EXTENSIONS.md](EXTENSIONS.md).

**`podcast-sync` can't find Notion or Google Docs**
It uses connectors you've set up in Claude. Connect one first; the plugin never stores your credentials.

## Still stuck

[Open a bug report](https://github.com/Pouriasis/podcast-writer/issues/new?template=bug_report.yml). Please don't paste your Show Bible or unreleased scripts into a public issue.
