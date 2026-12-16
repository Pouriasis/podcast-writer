# Example: Persian solo episode («چرا؟»)

A complete episode produced with the podcast-writer plugin's "no subagents" path: the orchestrator ran each stage itself, following `agents/<name>.md` for every role.

**The show is fictional.** «چرا؟» (*Why?*) and its host «سارا» (Sara) were invented for this demo. The science is real: every fact in the episode comes from the research dossier, with sources and confidence levels.

What it shows:
- A new-show Show Bible after onboarding (Persian, solo, popular science, ~15 min, Instagram/Telegram/YouTube), with Visual identity and Benchmarks.
- The full pipeline for one episode: brief → research → outline (Gate B) → script → edit and fact-check → release, trailer and social packages.
- Persian conventions: spoken register in the script, written register in show notes, ZWNJ, Persian digits (Latin only in timecodes and YouTube chapters), hidden source tags (`<!-- F3 -->`), `[VERIFY]` handling.
- Honest research under constraints: the web-fetch tool was unavailable during the run, so facts are from search results and capped at *medium* confidence, as the methods note explains.

## Files
- `show-bible.md` — the demo show's bible
- `episodes/2026-12-15-why-is-the-sky-blue/`
  - `README.md` — episode summary, open issues, assumptions
  - `00-brief.md` — episode brief
  - `01-research.md` — research dossier
  - `02-outline.md` — outline
  - `03-script.md` — final script
  - `04-edit-report.md` — edit and fact-check report
  - `05-release.md` — titles, show notes, chapters, YouTube
  - `06-trailer.md` — trailer, teaser, hooks, show trailer
  - `07-social.md` — audiograms, clips, posts, schedule

Not included: the visual page (`episode.html`) and Word/PDF exports.
