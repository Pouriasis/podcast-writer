# Example: English interview episode

A complete run of the podcast-writer pipeline for an **interview** episode in **English**, produced on the "no subagents" path (each stage written by following that agent's instructions in `agents/`).

**The show is fictional.** "The Long Table" and its host "Maya" are invented for this demo. The guest is a placeholder role, "a professional baker": every personal fact about the guest is `[TODO]`, and no guest answer, quote or statement is written anywhere. Guest moments in trailers and social posts are `[CLIP: guest answer — choose in edit]` placeholders.

What it shows:
- A Show Bible from the new-podcast onboarding path, with Visual identity and Benchmarks sections.
- Research from the web with sources and confidence levels (page fetching was unavailable, so everything is marked medium or low and says why).
- An interview run-of-show: scripted host lines, a question bank with why we ask / expected direction / follow-up probes, and guest time budgets per segment.
- An editor pass that removed an unsupported line and softened weak claims.
- A release package, trailers (including a show trailer for a first episode) and a week of social posts, all keeping the episode's reveal secret.

## Files
- `show-bible.md` — the demo show's bible
- `episodes/2026-12-15-sourdough-starters/`
  - `00-brief.md` — brief and assumptions (Gate B approval simulated)
  - `01-research.md` — research dossier
  - `guest-dossier.md` — question research for the guest, personal facts `[TODO]`
  - `02-outline.md` — outline
  - `03-script.md` — run-of-show (edited)
  - `04-edit-report.md` — edit report
  - `05-release.md` — release package
  - `06-trailer.md` — trailers and teaser
  - `07-social.md` — social content
  - `README.md` — episode summary and open issues
