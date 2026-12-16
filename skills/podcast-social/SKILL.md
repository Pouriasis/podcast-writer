---
name: podcast-social
description: Write a podcast episode's social pack only - audiogram quotes, short-form video scripts (Reels/Shorts/TikTok), platform posts (Instagram, X, LinkedIn, Telegram, Threads, YouTube community), carousels, newsletter copy and a release-week schedule - into 07-social.md, with character counts checked against platform limits. Small asks stay small ("one LinkedIn post", «یه کپشن اینستاگرام»). Do NOT use for picking timed clips from a recording (podcast-clips), titles and show notes (podcast-release), or video rendering (podcast-video).
argument-hint: "[episode folder] [platforms or items]"
---

# Social pack only

The `social-writer` agent writes `07-social.md`.

## Gate 0

Read `show-bible.md` (working directory or a path the user gives). If it is missing or its frontmatter does not say `onboarding: complete`, do no work and write no files: say in one sentence that the plugin first needs to know the show, and run `/podcast-writer:podcast-bible` (quick start is fine). If an agent replies `ONBOARDING_REQUIRED`, stop and do the same.

## Inputs

Episode folder with final `03-script.md` (or `transcript.md` for a recorded episode), `00-brief.md`, `04-edit-report.md`, and `05-release.md` if it exists (so posts use the chosen title). Platforms: the bible's list unless the user names others.

## Steps

1. **Missing upstream.** No script or transcript: ask; offer `/podcast-writer:podcast-script` or, for a recorded episode, `/podcast-writer:podcast-repurpose`. Never quote lines nobody wrote or said. No release file: ask for the chosen title or run release first, so posts and titles match.
2. **Scope.** Full pack by default (`../podcast-writer/references/deliverables.md`); a named platform or item means only that.
3. **Launch `social-writer`** (`podcast-writer:social-writer`) with the context block from `../podcast-writer/SKILL.md` Step 2, plus `Items: <list>`. Output: `07-social.md`; when it exists and one item was asked for, update that item only.
4. **Check limits:** `python <scripts>/textstats.py chars 07-social.md` (`<scripts>` = absolute path of `../podcast-writer/scripts/`; also the platform limit checker in scripts/ if present). Anything over a limit goes back to the agent.
5. Rebuild the page (`build_page.py`) with Copy buttons and character counts; for a single post, also give it in chat.

## Outputs

`07-social.md`, updated `episode.html`.

Ends at handoff: never publishes, schedules or posts anything.

## Common mistakes

- 2026-12-15: A translated paraphrase used as a quote card. Only exact words go on quote cards.
- 2026-12-15: `[LINK]` in Instagram captions, where links aren't clickable. Use "link in bio".
- 2026-12-15: The bible's "always" hashtag set breaking a platform rule (X: two at most). The platform rule wins.
- 2026-12-15: Counting characters by eye. Use `textstats.py chars`; ZWNJ and emoji count.
- 2026-12-15: Writing social before the title is chosen, so posts name a different title. Pass the chosen title.
