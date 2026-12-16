---
name: podcast-interview-prep
description: Prepare a podcast interview with a booked guest - researches the guest (guest-dossier.md with verified bio, past interviews, positions, topics to avoid) and writes a run-of-show with a question bank and follow-ups (03-script.md). Use for "I have a guest next week", "interview questions for X", «برای مصاحبه با مهمونم سؤال آماده کن». Do NOT use to invite a guest (podcast-guest-pitch), for solo or narrative scripts (podcast-script), or after the interview is recorded (podcast-repurpose).
argument-hint: "<guest name> [topic] [episode folder]"
---

# Interview prep

The `guest-researcher` agent builds a dossier on the guest; the `scriptwriter` turns it into a run-of-show with a question bank. We prepare the host; we never speak for the guest.

## Gate 0

Read `show-bible.md` (working directory or a path the user gives). If it is missing or its frontmatter does not say `onboarding: complete`, do no work and write no files: say in one sentence that the plugin first needs to know the show, and run `/podcast-writer:podcast-bible` (quick start is fine). If an agent replies `ONBOARDING_REQUIRED`, stop and do the same.

## Inputs

- Guest name plus something that identifies them (role, a link, their site), episode topic, length, format (`interview` or `panel`).
- **Topics to avoid** (ask once if not given) and anything the guest asked not to discuss.
- Optional: links to the guest's work, a pre-interview questionnaire, the user's own question ideas.

## Steps

1. **Folder and brief.** Create or reuse `episodes/<YYYY-MM-DD>-<slug>/` and `00-brief.md` with the Guest section filled (`../podcast-writer/templates/brief.md`).
2. **Guest research.** Launch `guest-researcher` (`podcast-writer:guest-researcher`) with the context block from `../podcast-writer/SKILL.md` Step 2. Inputs: brief, guest links. Output: `guest-dossier.md`.
3. **Identity check.** Show the user who the dossier is about (name, role, one or two links) and confirm it is the right person before anything else. Names collide.
4. **Topic research (optional).** If the topic needs facts beyond the guest, launch `researcher` for `01-research.md`.
5. **Run-of-show.** Launch `scriptwriter` (`podcast-writer:scriptwriter`). Inputs: brief, `guest-dossier.md`, research and outline if present. Output: `03-script.md` as an interview run-of-show (`../podcast-writer/references/formats.md`, interview): scripted intro and guest intro (verified bio only), segment blocks with timings, main questions, follow-ups, "if time" questions, the user's own questions merged in, transitions and outro. Topics to avoid go in a box at the top and never appear as questions.
6. Optional `editor` pass for timing and fact claims in the host's lines.
7. Reply with the guest summary, the question count per segment, and open items (`[VERIFY]` bio facts, things to ask the guest beforehand). Offer export of the run-of-show (`/podcast-writer:podcast-export`, name `run-of-show`).

## Outputs

`00-brief.md`, `guest-dossier.md`, optional `01-research.md`, `03-script.md` (run-of-show).

Ends at handoff: never publishes, uploads or contacts the guest.

## Common mistakes

- 2026-12-15: Writing the guest's expected answers into the script. Only questions, follow-ups and host lines.
- 2026-12-15: A guest bio from one unverified page. Bio facts need a reliable source or a `[VERIFY]` tag; ask the user to confirm them with the guest.
- 2026-12-15: Researching a different person with the same name. Confirm identity before writing questions.
- 2026-12-15: Quoting the guest's past statements without a source and date. Every "you once said" needs both.
