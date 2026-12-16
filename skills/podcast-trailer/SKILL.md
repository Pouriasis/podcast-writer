---
name: podcast-trailer
description: Write a podcast trailer or teaser only - 30-60 second episode trailer, 10-15 second teaser, alternative hooks, and a show trailer for a launch - with music, SFX and clip cues, into 06-trailer.md. Use for "write a trailer", "a teaser for stories", «تریلر اپیزود». Do NOT use for social captions or short-form video scripts (podcast-social), for a recorded voice (podcast-voice), or for a full episode (podcast-writer).
argument-hint: "[episode folder] [trailer | teaser | hooks | show trailer]"
---

# Trailer and teaser only

The `trailer-writer` agent writes `06-trailer.md`.

## Gate 0

Read `show-bible.md` (working directory or a path the user gives). If it is missing or its frontmatter does not say `onboarding: complete`, do no work and write no files: say in one sentence that the plugin first needs to know the show, and run `/podcast-writer:podcast-bible` (quick start is fine). If an agent replies `ONBOARDING_REQUIRED`, stop and do the same.

## Inputs

Episode folder with `00-brief.md`, `02-outline.md` (the marked reveal), final `03-script.md`, `04-edit-report.md`. A **show trailer** (for the show, not an episode) needs only the bible.

## Steps

1. **Missing upstream.** No script: ask. Recorded episode: use the transcript (run `/podcast-writer:podcast-repurpose` first, or pass `transcript.md`) so clip lines are real. Not written yet: offer `/podcast-writer:podcast-script`. Never write clip lines the host never said.
2. **Scope.** All core items by default (`../podcast-writer/references/deliverables.md`, `formats.md` Trailers); "just a teaser" means the teaser only.
3. **Launch `trailer-writer`** (`podcast-writer:trailer-writer`) with the context block from `../podcast-writer/SKILL.md` Step 2, plus `Items: <list>`. Output: `06-trailer.md`; when it exists and only one item was asked for, update that item only.
4. Rebuild the page (`build_page.py`). Offer `/podcast-writer:podcast-voice` if the user wants a TTS draft of the trailer (optional extension).

## Outputs

`06-trailer.md`, updated `episode.html`.

Ends at handoff: never publishes or uploads anything.

## Common mistakes

- 2026-12-15: Spoiling the outline's marked reveal in the trailer. The reveal is off-limits; flag any secondary twist used.
- 2026-12-15: Lines labelled as episode clips that are not word-for-word in the script. Use `[CLIP: episode, <segment>]` only for exact words; trimming is fine, rewording is not.
- 2026-12-15: Naming a release day or platforms the bible hasn't confirmed. Use `[TODO]`.
