## What and why

<!-- What does this change, and why? Link the issue if there is one (Fixes #123). -->

## Type

- [ ] Bug fix
- [ ] New or changed skill / agent prompt
- [ ] Script, hook or installer
- [ ] Extension
- [ ] Docs
- [ ] Other:

## How I tested it

<!-- Commands you ran, and for prompt changes, an episode or prompt you tried with a short before/after. -->

## Checklist

- [ ] `python tools/validate_plugin.py` passes
- [ ] `python -m unittest discover -s tests` passes
- [ ] No `episodes/`, `show-bible.md`, `show-profile/` or other private material in the diff
- [ ] Shared rules are linked from `skills/podcast-writer/references/`, not copied
- [ ] Scripts use the Python standard library only and follow the exit codes (0 / 1 / 2)
- [ ] Nothing in this change publishes, posts, uploads or emails on the user's behalf
- [ ] Docs updated (`docs/COMMANDS.md`, README) if commands or behavior changed
- [ ] `CHANGELOG.md` updated
- [ ] Persian / right-to-left output considered, if user-facing
