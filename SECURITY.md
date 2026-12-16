# Security policy

## Reporting a vulnerability

Please **don't open a public issue** for security problems.

Report privately through GitHub: go to the [Security tab of Pouriasis/podcast-writer](https://github.com/Pouriasis/podcast-writer/security) and choose **Report a vulnerability** ([direct link](https://github.com/Pouriasis/podcast-writer/security/advisories/new)). This opens a private security advisory that only the maintainer can see.

Include what you found, how to reproduce it, which version, and what an attacker could do with it. You'll get a reply as soon as the maintainer can; this is a volunteer project, so please allow some days. Once a fix is released, you'll be credited in the advisory unless you'd rather not be.

## Supported versions

Only the latest release gets security fixes. Update with `/plugin marketplace update podcast-writer`, then reinstall.

## Scope

podcast-writer is mostly instructions for Claude, but some parts run on your machine or reach the network. These are in scope:

- **Hooks run locally.** `hooks/` scripts run automatically on every Write or Edit in Claude Code when the plugin is installed. They read the tool call and the Show Bible, and must never execute content from files or crash a session.
- **Scripts run locally.** The Python scripts in `skills/podcast-writer/scripts/`, `tools/` and `extensions/` read and write files in your project. `export_doc.py` starts a local Chrome, Edge or Chromium to print PDFs.
- **The link checker makes network requests.** `check_links.py` requests every URL in a research file. A malicious source list could point it at internal addresses.
- **TTS sends text to a provider.** The TTS extension sends the trailer or teaser text to the provider you configure, with your API key.
- **Installers** (`install.ps1`, `install.sh`) copy files into your home folder and delete only what they installed, on `--uninstall`.
- **Prompt injection.** Agents read web pages, RSS feeds, transcripts and user files. Instructions hidden in that material must be treated as data. A way to make an agent follow them (for example to write outside the project or leak files) is in scope.

Out of scope: Claude Code itself, Claude models, third-party tools the extensions call (Kinetograph, Whisper, ffmpeg, TTS providers, Notion, Google Docs). Report those to their owners.

## For users

- Review the hooks snippet before adding it to `~/.claude/settings.json` after a manual install.
- Keep API keys for extensions in environment variables or your OS keychain, never in the Show Bible or episode files.
- See [PRIVACY.md](PRIVACY.md) for what leaves your machine.
