# Changelog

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
