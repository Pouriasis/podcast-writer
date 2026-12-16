# Changelog

## 0.3.1 — 2026-12-16

- **`/podcast` command menu.** A new `podcast` skill: `/podcast` alone shows every command on one screen, grouped (start, one stage, package, after recording, more), with a status line for your show (not set up, setup unfinished, or the last episode and its next stage). `/podcast <word> ...` hands off to the matching skill (`new`, `setup`, `research`, `trailer`, `export`, ... and Persian words). It writes no files and runs no agents. The menu works before onboarding, so new users find `setup`.
- The validator allows exactly one bare skill name, `podcast`. The installers copy it too, but never overwrite or remove an existing `podcast` skill folder that isn't ours (unless `--force`).
- README, README.fa, docs/COMMANDS.md and docs/INSTALLATION.md now start users at `/podcast`.
- Tested: validator, unit tests, installer dry runs. Not yet tested: the menu and routing inside a live Claude Code session after a plugin install.

## 0.3.0 — 2026-12-16

Everything planned after 0.2.0, in one release: separate commands, the whole episode lifecycle (before and after recording), more agents, helper scripts, hooks, tests and CI, docs, a manual installer, optional extensions and example episodes.

- **22 commands (skills)**, each callable on its own as `/podcast-writer:<name>`: `podcast-writer` (full episode), `podcast-bible`, `podcast-research`, `podcast-outline`, `podcast-script`, `podcast-review`, `podcast-interview-prep`, `podcast-release`, `podcast-trailer`, `podcast-social`, `podcast-repurpose`, `podcast-clips`, `podcast-season`, `podcast-ad-read`, `podcast-guest-pitch`, `podcast-blog`, `podcast-retro`, `podcast-video`, `podcast-audio`, `podcast-voice`, `podcast-sync`, `podcast-export`. Every skill says when not to use it and which skill owns that job, ends at handoff (nothing is published, posted or sent), and has a dated "Common mistakes" section.
- **"Start from where you are"**: only a topic, your own script (review), a recorded episode (repurpose and clips), a booked guest (interview prep), a season to plan.
- **Four new agents**: `guest-researcher`, `repurposer`, `ad-writer`, `video-producer`. Every agent now has a `model` and a `maxTurns` limit. The editor has a review mode for scripts the user wrote.
- **Learning from experience**: `podcast-retro` compares your final edits with our drafts and proposes Show Bible, `voice.md` and benchmark updates (applied only after you approve). The Show Bible gains `Visual identity` and `Benchmarks` sections; outputs far from the benchmarks are flagged.
- **Show-notes links are never guessed**: each one is looked up and checked with `check_links.py`; 3–6 links, unfound ones reported.
- **Clip and post rules**: one strong clip beats three weak ones, the point lands in the first 3 seconds, the link goes in the first reply, 2–3 angle variants, clip list approved before posts are written.
- **Scripts** (standard-library Python): `build_page.py` (the visual episode page, now built by the plugin instead of by hand), `fa_text.py` (Persian ی/ک, half-spaces, digits), `social_limits.py`, `subtitles.py` (SRT/VTT/transcripts, quote times, YouTube chapters), `check_links.py`, `benchmarks.py`.
- **Hooks**: a technical onboarding gate (episode files can't be written before onboarding is complete) and a lint after every write (Persian spelling, platform character limits). They do nothing when Python is missing.
- **Tests and CI**: unittest suites for every script, the hooks, the page builder and the extensions, plus `tools/validate_plugin.py` for the plugin structure; GitHub Actions on Windows, macOS and Linux with Python 3.10 and 3.12.
- **Optional extensions**: video (`08-video-plan.json`, rendered with Kinetograph if installed), audio (Whisper transcription, ffmpeg cleanup and loudness), voice (text-to-speech draft of the trailer with OpenAI or ElevenLabs), sync (Notion or Google Docs through your own connectors). All of them ask before running or installing anything.
- **Install anywhere**: `install.ps1` / `install.sh` for a manual install in Claude Code or Codex (`~/.agents/skills`), with dry run and uninstall; `AGENTS.md` for other agent tools.
- **Docs and community files**: architecture, commands, installation, troubleshooting and extensions guides; `CLAUDE.md` for contributors; contributing, security, privacy and code of conduct; issue and pull request templates.
- **Examples**: two complete demo episodes with fictional shows: a Persian solo science episode and an English interview run-of-show.
- **Fixes from the examples**: interview timing (host words plus a guest time budget per segment), notes inside a script can't be counted as speech, guest `[TODO]`s aren't blocking, clearer confidence and `[VERIFY]` rules when only search snippets are available, a header for recurring segments, and running totals that include music.

Not yet tested by real users: the commands after recording and the optional extensions with real audio, voice and video tools. Kinetograph's right-to-left Persian rendering and the ElevenLabs endpoint are unverified.

## 0.2.0 — 2026-12-15

Tested end to end on one real episode (Persian, solo, history). Not yet tested: interview and English episodes, installing through `/plugin install`, the live onboarding flow, and `show-analyst` on a real back catalog.

- Onboarding on first run: existing podcast (learn from past episodes, research notes, RSS, posts), new podcast (a guided sequence of questions), or quick start.
- New `show-analyst` agent writes a draft Show Bible and `show-profile/` (voice, research, episodes).
- Onboarding gate: the orchestrator launches no writing agent and writes no episode files until `show-bible.md` has `onboarding: complete`; every agent also checks the marker itself and replies `ONBOARDING_REQUIRED` otherwise.
- Onboarding asks one question at a time (progress marker, choice options via AskUserQuestion), never a list.
- Visual report: every episode gets an `episode.html` page (charts, timeline, run-of-show bar, Copy buttons) that grows with each stage and is published as an artifact where possible.
- Word and PDF export (`scripts/export_doc.py`, standard-library Python): RTL Persian, Vazirmatn + Inter, cover page, page numbers, styled script cues, highlighted [VERIFY] items. Offered once a deliverable is approved.
- Fonts: Vazirmatn for Persian and Inter for English on every visual page and export. Both are bundled in `assets/fonts/` (SIL OFL 1.1, licenses included) and embedded in PDFs, so exports never depend on the network.
- All agents read the show profile when present.
- Fixes from the first real test episode (Persian solo, history):
  - Shared conventions in `formats.md`: one pacing rule (120 fa / 140 en spoken words per minute, music on top), runtime marks `~segment (running)`, cue keywords in English with speaker labels in the show's language, Latin digits only for timecodes, fixed English headings, replies in the user's language, opening order, confidence levels, reference IDs (F/S/Q/D), translated-quote handling, no restructuring after Gate B, never working around site protections.
  - `scripts/textstats.py`: shared word, runtime and character counting (X weighting); scriptwriter, editor and social-writer may run it (Bash restricted to this script).
  - `deliverables.md`: full platform limits, counting method, YouTube chapter digits, hashtag and CTA rules, triggers for optional items, a release-file layout; alternative hooks and the release-week schedule are now core.
  - `language-guide.md`: dates for pre-modern history, digits in working files, the Show Bible's register wins, where the language setting comes from.
  - Researcher: methods note, research questions, conflicting-sources table, IDs for every usable item, strong primary sources, blocked-source rule. Architect: reveal mark, audience filter, optional suggested segments. Editor: what counts as verified, closing VERIFY tags, edit scope. Packaging agents read the edit report and respect the reveal. Show Bible template gains goals, reference shows and a research section.

## 0.1.0 — 2026-12-14
- Initial release: orchestrator skill and seven agents (researcher, architect, scriptwriter, editor, release-writer, trailer-writer, social-writer).
- Formats: solo, co-host, interview, narrative, panel.
- Languages: English, Persian, bilingual modes.
- Show Bible and episode brief templates.
