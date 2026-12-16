---
name: podcast-review
description: Critique and fact-check a podcast script the user wrote themselves (a file path or pasted text) - claims checked against sources, spoken flow, timing against the target length, and fit with the show's voice - and write review-report.md with concrete suggestions. Never rewrites the user's script unless asked; an optional revised copy goes to 03-script.reviewed.md. Use for "review my script", "fact-check my episode", «اسکریپتم رو نقد کن». Do NOT use to write a script (podcast-script, podcast-writer) or for a recorded episode's transcript (podcast-repurpose).
argument-hint: "<script path or pasted text> [target minutes]"
---

# Review the user's own script

The user is the writer here; we are the editor in review mode. The script stays theirs.

## Gate 0

Read `show-bible.md` (working directory or a path the user gives). If it is missing or its frontmatter does not say `onboarding: complete`, do no work and write no files: say in one sentence that the plugin first needs to know the show, and run `/podcast-writer:podcast-bible` (quick start is fine). If an agent replies `ONBOARDING_REQUIRED`, stop and do the same.

## Inputs

- The script: a path or pasted text. Any format (Markdown, plain text, .docx text).
- Target length in minutes (ask once if it is not in the request or a brief), format, language.
- Whether facts may be checked on the web (default: yes if the bible's research mode allows web).

## Steps

1. **Folder.** Use the script's episode folder if it is in one; otherwise create `episodes/<YYYY-MM-DD>-<slug>/` and a minimal `00-brief.md`. Save the user's text as `03-script.md` there (a copy; never move or edit the original file).
2. **Claims.** Extract the factual claims (numbers, dates, names, quotes, causal claims). If `01-research.md` exists, use it. Otherwise, with web allowed, launch `researcher` (`podcast-writer:researcher`) on **the claims only** (each claim is a research question), output `01-research.md`. Without web, claims not backed by the user's sources are reported as "unverified", never as wrong.
3. **Review.** Launch `editor` (`podcast-writer:editor`) with the context block from `../podcast-writer/SKILL.md` Step 2 and these instructions: *review mode: do not edit `03-script.md`; write `review-report.md`*. It covers:
   - Fact-check table: claim, status (verified / disputed / unsupported / outdated), source, suggested wording.
   - Spoken flow: long sentences, unclear pronouns, missing signposts, weak hook, abrupt transitions, with the line quoted and a suggested fix.
   - Timing: `../podcast-writer/scripts/textstats.py runtime 03-script.md` per section and total vs target; where to cut or expand. Compare with the bible's `## Benchmarks` when filled.
   - Voice: tone, register, banned words from the bible and `show-profile/voice.md`; Persian spelling and ZWNJ (`../podcast-writer/references/language-guide.md`).
   - Verdict (READY / NEEDS WORK) and the top five changes, most important first.
4. **Revised copy only on request.** If the user asks ("apply the fixes"), launch the editor again to write `03-script.reviewed.md` with the accepted suggestions. `03-script.md` stays the user's version.
5. Reply with the verdict, runtime vs target, number of claims by status, and the top changes. Offer the page or export (`/podcast-writer:podcast-export`).

## Outputs

`review-report.md`, `01-research.md` (claims only, if run), optional `03-script.reviewed.md`.

Ends at handoff: never publishes or uploads anything.

## Common mistakes

- 2026-12-15: Rewriting the user's script in place during a review. Review mode writes a report; the revised copy is a separate file, on request only.
- 2026-12-15: Calling a claim "false" because our search didn't find it. Not found means "unsupported", with what was searched.
- 2026-12-15: Researching the whole topic instead of the script's claims. Keep the researcher on the claim list.
- 2026-12-15: Judging the user's style against our defaults. The bible and voice profile are the yardstick.
