---
name: podcast-release
description: Write a podcast episode's release package only - title options, short description, show notes, estimated chapters, release announcement, and optional YouTube metadata, SEO keywords and guest promo kit - into 05-release.md. Small asks stay small ("just 5 titles", «فقط چند تا عنوان بده»). Use when a script exists and the user wants release copy. Do NOT use for a recorded episode with a transcript (podcast-repurpose gives real chapters), for social posts (podcast-social), or for a blog article (podcast-blog).
argument-hint: "[episode folder] [titles | description | show notes | chapters | announcement]"
---

# Release package only

The `release-writer` agent writes `05-release.md` from the final script.

## Gate 0

Read `show-bible.md` (working directory or a path the user gives). If it is missing or its frontmatter does not say `onboarding: complete`, do no work and write no files: say in one sentence that the plugin first needs to know the show, and run `/podcast-writer:podcast-bible` (quick start is fine). If an agent replies `ONBOARDING_REQUIRED`, stop and do the same.

## Inputs

Episode folder with `00-brief.md`, `02-outline.md`, final `03-script.md`, `04-edit-report.md`, `01-research.md` (for links). Which items: all core items by default (`../podcast-writer/references/deliverables.md`), or only what the user named.

## Steps

1. **Missing upstream.** No script: ask. If the episode is already recorded, use `/podcast-writer:podcast-repurpose` (real chapters from the transcript). If not, offer `/podcast-writer:podcast-script`, or write from the outline only if the user accepts copy marked "from outline, check after recording". Never invent episode content. No edit report: proceed, and say facts were not edited.
2. **Scope.** Map the request to items: "titles" means `## Titles` only; "description" means short description only; and so on.
3. **Launch `release-writer`** (`podcast-writer:release-writer`) with the context block from `../podcast-writer/SKILL.md` Step 2, plus `Items: <list>`. Output: `05-release.md`. If the file exists and only some items were asked for, update only those headings and keep the rest.
4. **Benchmarks:** if the bible's `## Benchmarks` lists posts or items per release, mention a big gap in one line.
5. Rebuild the page (`build_page.py`, see `../podcast-writer/references/visual-report.md`) unless the ask was tiny; for "just titles", reply with the titles and the recommendation in chat too.

## Outputs

`05-release.md` (full or the asked headings), updated `episode.html`.

Ends at handoff: never publishes or uploads anything.

## Common mistakes

- 2026-12-15: Running the whole release package for "give me a title". Titles only.
- 2026-12-15: YouTube chapters in Persian digits or not starting at 0:00. YouTube chapters use Latin digits from 0:00, even on Persian shows.
- 2026-12-15: Chapters presented as exact before the audio is edited. Mark them "estimated" until a transcript gives real times.
- 2026-12-15: Show-notes sources that back facts the editor removed. List only sources behind facts in the final script.
- 2026-12-15: The agent's register beating the bible's. The bible wins.
