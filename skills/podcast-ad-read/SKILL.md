---
name: podcast-ad-read
description: Write host-read sponsor ad copy for a podcast - 30 s and 60 s versions for pre-roll, mid-roll and post-roll, with a disclosure line - in the show's voice, using only claims from the sponsor's brief. Use when the user has a sponsor, a sponsor brief or an ad slot to fill. Not for promoting the show itself (use podcast-trailer or podcast-social).
argument-hint: "<sponsor brief file or text> [episode folder]"
---

# Host-read ad copy

A good host read sounds like the host recommending something, says clearly that it is paid, and promises only what the sponsor can back up.

Paths starting with `../podcast-writer/` are relative to this skill's folder (shared references and scripts live there). On Windows run scripts with `py` if `python` opens the Store.

## Gate 0 — onboarding
Read `show-bible.md` (working directory or a path the user gives). Until its frontmatter says `onboarding: complete`, do no work, launch no agent and write no files: say in one sentence that the plugin first needs to know the show, and start onboarding with `/podcast-writer:podcast-bible` (see `../podcast-writer/references/onboarding.md`).

## Inputs
- **Sponsor brief** (required): product, key messages, required phrases, offer or code, URL, things not to say, legal lines. Without one, ask for it; do not research the sponsor's claims yourself.
- Episode folder (optional): if it has `03-script.md`, the mid-roll gets a bridge from the episode's topic.
- Which slots and lengths the user needs (default: all versions).

## Steps
1. Save the brief as `sponsor-brief.md` in the episode folder (or `sponsors/<slug>/` with no episode).
2. **Launch `ad-writer`** with the context block from `../podcast-writer/SKILL.md` (Step 2). Inputs: bible, voice profile, sponsor brief, `03-script.md` if any. Output: `10-ad-read.md`.
3. **Check:** every version has the disclosure line; every claim is in the brief or marked `[VERIFY]`; times within ±10% of 30 s / 60 s; no banned words from the bible.
4. Reply with the versions and their times, and list every `[VERIFY]` and `[TODO]` for the user to clear with the sponsor.

## Output
`10-ad-read.md` (next to `sponsor-brief.md`).

Ends at handoff: never publishes, uploads or sends anything to the sponsor.

## Common mistakes
- 2026-12-15: Adding a convincing claim the brief never made ("trusted by thousands"). Only the brief's claims; everything else is `[VERIFY]`.
- 2026-12-15: Inventing a personal story about the host using the product. Use it only if the user confirms it is true.
- 2026-12-15: Dropping or burying the disclosure. Every version says clearly that it is sponsored.
- 2026-12-15: A 60 s read that runs 80 s because the URL and code were not counted. Count everything spoken, including the code said twice.
- 2026-12-15: Copying the sponsor's written marketing copy. It is written for the eye; rewrite it for the ear in the host's register.
