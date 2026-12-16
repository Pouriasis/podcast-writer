# Contributing

Thanks for helping. Issues and pull requests are welcome, especially new show formats, platforms, languages, example episodes and test reports from real episodes.

By taking part you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Reporting a bug or asking for a feature

Use the [issue forms](https://github.com/Pouriasis/podcast-writer/issues/new/choose). For a bug, include your Claude Code version, OS, install method (plugin, manual, Codex), what you asked and what happened.

**Don't paste private material** (your Show Bible, unreleased scripts, guest details) into a public issue. Trim it to the smallest example that shows the problem.

Security problems go through [SECURITY.md](SECURITY.md), not public issues.

## Making a change

1. Fork the repo and create a branch.
2. Read [CLAUDE.md](CLAUDE.md): layout, conventions and the checklist. It applies to human contributors too.
3. Make the change. Keep it focused: one fix or feature per pull request.
4. Run the checks:
   ```
   python tools/validate_plugin.py
   python -m unittest discover -s tests
   ```
   (Use `py` instead of `python` on Windows if needed.)
5. Try it for real if you can: install your branch (`./install.sh --dir <temp folder>` or load the plugin from your clone) and run the skill you changed.
6. Add a line to `CHANGELOG.md` under an "Unreleased" heading.
7. Open a pull request and fill in the template.

## Good to know

- **Prompts are code.** A small wording change in a skill or agent can change every episode. Explain why in the pull request, and show a before/after output if you can.
- **Shared rules live once**, in `skills/podcast-writer/references/`. Link to them instead of copying.
- **Scripts use the Python standard library only.** No new dependencies in the core. Things that need extra software go in `extensions/`.
- **Persian matters as much as English.** If you change user-facing behavior, think about right-to-left text, ZWNJ and Persian digits.
- **Never commit** `episodes/`, `show-bible.md` or `show-profile/`.
- Example episodes must be for fictional shows and must not include anyone's private material.

## Releases

The maintainer bumps the version in `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`, finalizes the changelog and tags the release.

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
