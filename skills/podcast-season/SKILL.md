---
name: podcast-season
description: Plan a podcast season of 6–12 episodes - the season arc, an episode list with angles, a release calendar that fits the show's cadence, and a guest wishlist - without repeating what the show already covered. Use when the user wants to plan a season, a series or the next batch of episodes. Not for writing one episode (use podcast-writer or podcast-outline) and not for researching one topic in depth (use podcast-research).
argument-hint: "[season theme] [number of episodes] [start date]"
---

# Plan a season

A season is a promise to the listener: a reason to hear episode 1 and still be there for the last one.

Paths starting with `../podcast-writer/` are relative to this skill's folder (shared references and scripts live there). On Windows run scripts with `py` if `python` opens the Store.

## Gate 0 — onboarding
Read `show-bible.md` (working directory or a path the user gives). Until its frontmatter says `onboarding: complete`, do no work, launch no agent and write no files: say in one sentence that the plugin first needs to know the show, and start onboarding with `/podcast-writer:podcast-bible` (see `../podcast-writer/references/onboarding.md`).

## Inputs
- From the bible: format, length, cadence and release day, audience, recurring segments, language.
- `show-profile/episodes.md` (if present): what the show already covered. No episode repeats a past angle; a return to a past topic needs a new angle and says so.
- From the user (ask only what is missing, one question at a time): theme or goal of the season, number of episodes (6–12; default 8), start date, any fixed episodes or guests.

## Steps
1. Write the **season arc**: the one question or promise the season answers, how it builds, and what the finale pays off.
2. Draft **6–12 episodes**: working title, one-line angle, format, why it belongs at this point in the arc, guest (if any). Mix formats only where the bible allows it.
3. Build the **calendar** from the bible's cadence and release day; mark holidays and dates the user names. Unknown start date: relative weeks.
4. **Guest wishlist:** for interview episodes, 2–3 names or profiles per slot, with why. Names only from the user or from research; mark unverified ones.
5. **Research is optional.** Only when the user asks (for example "check these topics have enough material"), launch `researcher` with the context block from `../podcast-writer/SKILL.md` (Step 2), research mode `web`, a short brief per topic, and output `seasons/<slug>/research-notes.md`. Keep it light: feasibility and 1–2 sources per episode, not full dossiers.
6. Show the user the arc and the episode list; apply changes; then write the file.

## Output
`seasons/<slug>/season-plan.md` (slug in ASCII):

```markdown
# Season plan — <season title>
## Arc
## Episodes
| # | Working title | Angle | Format | Guest | Why here |
## Calendar
| Week | Date | Episode | Notes |
## Guest wishlist
## Repeats avoided
Past episodes this season deliberately does not repeat, or revisits with a new angle.
## Open questions
```

Each episode later runs through `/podcast-writer:podcast-writer` with its row as the starting brief.

Ends at handoff: never publishes or uploads anything, and never contacts guests.

## Common mistakes
- 2026-12-15: Twelve episodes that are twelve separate topics. A season needs an arc; if there isn't one, say "a batch of episodes" and plan it as such.
- 2026-12-15: Front-loading the best episodes. Put a strong one first, keep one for the finale, and avoid a weak run in the middle.
- 2026-12-15: Ignoring `show-profile/episodes.md` and re-proposing a topic the show already did.
- 2026-12-15: A calendar that ignores the bible's cadence or the release day.
- 2026-12-15: Listing famous guests nobody can reach. Mark each wishlist name realistic or stretch, and never present a name as confirmed.
