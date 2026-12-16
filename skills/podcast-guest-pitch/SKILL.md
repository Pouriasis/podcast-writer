---
name: podcast-guest-pitch
description: Write a personalized guest invitation (email or DM) and one follow-up, in the user's language, from verified facts about the guest. Use when the user wants to invite or pitch a guest to the show. Not for preparing interview questions (use podcast-interview-prep) and not for planning which guests to book across a season (use podcast-season). It never sends anything.
argument-hint: "<guest name> [email|dm] [episode idea]"
---

# Guest pitch

A pitch gets a yes when it shows the guest why this show, why them, why now, and asks for something small and clear.

Paths starting with `../podcast-writer/` are relative to this skill's folder (shared references and scripts live there). On Windows run scripts with `py` if `python` opens the Store.

## Gate 0 — onboarding
Read `show-bible.md` (working directory or a path the user gives). Until its frontmatter says `onboarding: complete`, do no work, launch no agent and write no files: say in one sentence that the plugin first needs to know the show, and start onboarding with `/podcast-writer:podcast-bible` (see `../podcast-writer/references/onboarding.md`).

## Inputs
- Guest name and, if the user has them, links, a bio, how they know the guest.
- Channel: email (default) or DM (which platform).
- The episode idea or season slot, and the practical ask: format, length, recording mode (remote or in person), date window.
- Language: the user's language unless they say the guest needs another one.

## Steps
1. **Facts first.** If `guest-dossier.md` exists in the episode folder, use it. Otherwise launch `guest-researcher` with the context block from `../podcast-writer/SKILL.md` (Step 2); output `guest-dossier.md`. Personalize only with facts marked high or medium confidence.
2. Write `guest-pitch.md` yourself:
   - **Subject line** (email) or opening line (DM): 3 options.
   - **Invitation:** who the host is and the show in one line, one specific reference to the guest's work (with the dossier fact it rests on), the episode idea and why their view matters for this audience, the ask (time, format, dates), an easy next step. Email under 180 words; DM under 80 words.
   - **Follow-up** (one, for 5–7 days later): shorter, adds one new reason, easy to decline.
   - **Personalization sources:** a list mapping each personal line to its dossier fact (G#).
   - **Before you send:** contact route from the dossier (public only), facts the user should double-check, and `[TODO]`s (dates, links to the show).
3. Show the draft; apply the user's changes.

## Output
`guest-pitch.md` (and `guest-dossier.md` if it was created) in the episode folder, or `guests/<slug>/` when there is no episode yet.

Ends at handoff: never sends, schedules or publishes anything. The user sends it.

## Common mistakes
- 2026-12-15: Flattery built on a guessed fact ("loved your book on X" when the book is about Y). Every personal line points to a verified dossier fact.
- 2026-12-15: A pitch about the show instead of about the guest. Lead with why them, keep the show to one line.
- 2026-12-15: No clear ask. Say the length, format and a date window, and make the next step one reply.
- 2026-12-15: A follow-up that repeats the first message or guilt-trips. Add one new reason and make declining easy.
- 2026-12-15: Hunting for a private email or phone number. Use only public professional contact routes, or ask the user.
