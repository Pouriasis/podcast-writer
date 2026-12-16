---
name: podcast-blog
description: Turn a finished episode into a blog article written for reading - SEO title, meta description, headings, sources - from the final script and research (or the transcript of a recorded episode). Use when the user wants a blog post, article or website version of an episode. Not for show notes (use podcast-release or podcast-repurpose) and not for newsletter snippets (use podcast-social).
argument-hint: "[episode folder] [target length in words]"
---

# Episode to blog article

The script was written for the ear; the article is written for the eye. Same facts, new shape.

Paths starting with `../podcast-writer/` are relative to this skill's folder (shared references and scripts live there). On Windows run scripts with `py` if `python` opens the Store.

## Gate 0 — onboarding
Read `show-bible.md` (working directory or a path the user gives). Until its frontmatter says `onboarding: complete`, do no work, launch no agent and write no files: say in one sentence that the plugin first needs to know the show, and start onboarding with `/podcast-writer:podcast-bible` (see `../podcast-writer/references/onboarding.md`).

## Inputs
- The episode folder: final `03-script.md` (after the editor) or `transcript.md` for a recorded episode, `01-research.md`, `04-edit-report.md` (which facts survived), `05-release.md` if present (title, links).
- Target length (default 900–1,400 words), keyword focus if the user has one.
- No final script or transcript: say what is missing; do not write from the outline.

## Steps
Write `09-blog.md` yourself (no agent needed):
1. **SEO title** (under 60 characters, keyword early) with 2 alternatives, **meta description** (under 155 characters), **slug** (ASCII), 3–6 keywords.
2. **Lede:** the episode's hook rewritten for reading; the point in the first two sentences.
3. **Body with H2/H3 headings** that each say something (not "Part 2"). Restore precision the ear version rounded off (exact numbers, dates, full names) where the research supports it. Lists and short quotes are fine here.
4. **Facts:** only those that survived the edit report; each links to its source from `01-research.md`. Run `python ../podcast-writer/scripts/check_links.py 09-blog.md`; replace or remove links that fail and say so.
5. **Quotes:** exact, attributed; translated quotes say they are translated. Guest quotes only from the transcript or the guest's own published words.
6. **Close:** takeaway, then a line inviting readers to listen (`[LINK]` to the episode) and the bible's CTA.
7. `## Sources` (numbered) and `## Notes for the producer` (unverified items, image ideas with alt text).
8. Language and register: the show's language, written register per `../podcast-writer/references/language-guide.md` (for Persian: the written register, correct half-spaces). The bible's banned words still apply.

## Output
`09-blog.md` in the episode folder.

Ends at handoff: never publishes or uploads anything.

## Common mistakes
- 2026-12-15: Pasting the script with headings added. Spoken signposts ("Stay with me", "Before the break") and repetition don't belong in an article; rewrite.
- 2026-12-15: Using facts the editor cut. Check `04-edit-report.md`; removed or `[VERIFY]` facts stay out.
- 2026-12-15: An SEO title that promises more than the article delivers. Keyword early, but no clickbait.
- 2026-12-15: Keeping the spoken register in a Persian article. Articles use the written register unless the bible says the blog is conversational.
- 2026-12-15: Links copied without checking. Run `check_links.py`; dead links are replaced or removed, never guessed.
