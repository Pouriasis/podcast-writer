---
name: podcast-clips
description: Pick short-form clip moments from a recorded episode's transcript with exact start and end times, get the user's approval, then write the clip posts. Use when the user wants clips, Reels, Shorts, TikToks or audiograms cut from a recording. Not for a full release package from a recording (use podcast-repurpose), not for clips planned from an unrecorded script (use podcast-social), and not for rendering video (use podcast-video).
argument-hint: "<transcript file or episode folder> [how many clips]"
---

# Clips from a recording

Pick the moments worth cutting, prove their times, and let the user choose before writing a single post.

Paths starting with `../podcast-writer/` are relative to this skill's folder (shared references and scripts live there). On Windows run scripts with `py` if `python` opens the Store.

## Gate 0 — onboarding
Read `show-bible.md` (working directory or a path the user gives). Until its frontmatter says `onboarding: complete`, do no work, launch no agent and write no files: say in one sentence that the plugin first needs to know the show, and start onboarding with `/podcast-writer:podcast-bible` (see `../podcast-writer/references/onboarding.md`).

## Inputs
- A transcript with times (.srt, .vtt, timestamped text) or an episode folder with `transcript.md`. Without times there are no exact cuts: say so and suggest `/podcast-writer:podcast-audio` to transcribe with timestamps.
- Optional: how many clips the user wants (a ceiling, not a quota), target platforms.

## Steps
1. If there is no `transcript.md`, normalize: `python ../podcast-writer/scripts/subtitles.py normalize <file> --out <episode folder>/transcript.md`.
2. **Launch `repurposer`** in mode `clips` with the context block from `../podcast-writer/SKILL.md` (Step 2). Output: `clips.md` with ranked candidates, each with `start → end`, first and last sentence verbatim, why it works, the 3-second hook, and risks.
3. **Verify** each candidate's times with `subtitles.py find transcript.md --quote "<first sentence>"` and the same for the last sentence.
4. **Approval gate (mandatory):** show the user the clip list (rank, times, first line, why) and ask which to keep. Use `AskUserQuestion` with multi-select when available. Write no posts before the answer. If the user picks none, stop there.
5. Mark the chosen clips `status: approved` in `clips.md`, then launch `repurposer` in mode `clip-posts`. It writes the posts for the approved clips into `07-social.md` (under `## Clip posts`; keep the rest of an existing file).
6. Reply with the approved clips and their times, and where the posts are.

## Rules for picking (the agent follows them; check them)
- One strong clip beats three weak ones. Sometimes the right answer is no clip.
- The point lands in the first 3 seconds; cut the set-up.
- A clip works with no context and never gives away the episode's main answer.
- Success is replies and shares, not views.
- The link goes in the first reply, not the post. Write 2–3 angle variants per post.

## Outputs
`transcript.md` (if created), `clips.md`, `07-social.md` (clip posts).

Ends at handoff: never publishes or uploads anything, and never cuts audio or video itself.

## Common mistakes
- 2026-12-15: Filling the requested number of clips with weak moments. Propose fewer and say why; the number is a ceiling.
- 2026-12-15: Starting the clip at the question instead of the answer. If the payoff comes after 3 seconds, move the start point.
- 2026-12-15: Writing posts before the user approved the clip list. Approval first; posts for rejected clips are wasted work.
- 2026-12-15: Times taken from the script's running totals. Every start and end comes from the transcript via `subtitles.py find`.
- 2026-12-15: Clips that only make sense to someone who heard the whole episode ("as I said earlier…"). Drop them or pick a later start.
