---
name: podcast-video
description: Plan, and optionally render, an episode's videos. Layer 1 (always) writes 08-video-plan.json + 08-video-plan.md with the video-producer agent - audiograms, vertical 9:16 clips, trailer video, title/chapter/quote cards, carousel slides, with timed captions and brand. Layer 2 (optional) renders the plan with Kinetograph if it is installed, after frame, text-overflow and loudness checks and the user's approval. Use after 06-trailer.md and 07-social.md exist. Not for writing the trailer script (podcast-trailer), social copy (podcast-social), picking clip times from a recording (podcast-clips) or cleaning audio (podcast-audio).
argument-hint: "[episode folder] [plan-only | render]"
---

# Podcast Video

Turn an episode's approved words into videos. Planning is always safe and free; rendering is optional and needs a third-party tool the user installs themselves.

## Gate 0 — onboarding
Read `show-bible.md` (working directory or the path given). If it is missing or its frontmatter does not say `onboarding: complete`, do no work: say in one sentence that the plugin first needs to know the show and run onboarding (`/podcast-writer:podcast-bible`, or the orchestrator's Step 0 in `../podcast-writer/SKILL.md`).

## Inputs
- Episode folder with final `03-script.md`, `06-trailer.md`, `07-social.md`; optional `02-outline.md` (reveal), `05-release.md` (chapters), `clips.md` / `transcript.md` (real times).
- Show Bible `## Visual identity` (colors, fonts, logo, caption style). Missing: ask once, or use the defaults (Vazirmatn / Inter, `[TODO]` colors).
- The recorded episode audio file and the trailer mix, if they exist.
If `06-trailer.md` or `07-social.md` is missing, offer `/podcast-writer:podcast-trailer` or `/podcast-writer:podcast-social` first; don't write them here.

## Layer 1 — the plan (always)
1. Launch the `video-producer` agent with the context block from `../podcast-writer/SKILL.md` Step 2. Its inputs: the files above plus `references/video-plan.schema.json` and `references/video-plan.md`. Its outputs: `08-video-plan.json`, `08-video-plan.md`.
2. Check the JSON parses and every required field is present (read it; if Python is available, `py -c "import json;json.load(open('08-video-plan.json',encoding='utf-8'))"`).
3. Spot-check three captions against the script: exact words, nothing from the `(reveal)` segment.
4. Show the user the summary table from `08-video-plan.md`. They can stop here and make the videos by hand: `references/video-plan.md` has the CapCut / Canva recipe.

## Layer 2 — render with Kinetograph (optional)
Kinetograph (https://github.com/0xS4N4TG/kinetograph, Apache-2.0, beta) renders video from TSX (Remotion-style) or HTML pages. We do not bundle or copy it or its skills; the user installs it. Full mapping and test procedure: `../../extensions/kinetograph/README.md`.

1. **Detect.** Run `npx --no-install kinetograph doctor` (no download; fails if not installed locally) and check for Kinetograph skills in the user's skills folder (`~/.claude/skills/`). Either one present = installed. Also check `node --version` (needs 22+).
2. **Not installed:** explain in two lines what it is, that it needs Node.js 22+, and the commands (`npm install kinetograph`, `npx kinetograph doctor`, `npx kinetograph skills update`). **Ask before installing anything**; never install on your own. If the user declines, stop at Layer 1.
3. **Persian (RTL) first test.** If the show language is `fa` or `bilingual`, render one title card with Vazirmatn before anything else (procedure in the extension README). Check joined letters, right-to-left order, ZWNJ, punctuation side. If it fails in TSX mode, try HTML mode (`npx kinetograph init --html`); if that fails too, say so plainly and fall back to hand-made videos from the plan. Do not ship broken Persian.
4. **Build** one composition per plan entry, using Kinetograph's own skills/docs for the code. Assets go in `public/` (copy fonts from `../podcast-writer/assets/fonts/`).
5. **Before the final render, for every video:**
   - sample frames (first, middle, last, and each caption change for one clip) and look at them;
   - text overflow: no caption or on-screen text runs outside the safe area (9:16: keep 250 px top/bottom clear for platform UI);
   - loudness: about -14 LUFS integrated for social video (`py ../../extensions/audio/clean_audio.py --target video --measure-only <file>` or ffmpeg `loudnorm` measurement);
   - show the user the sample frames and numbers and **get approval**.
6. Render. Outputs go to `<episode>/video/` (Kinetograph writes `out/renders/…`; move or copy the finished files).

## Outputs
`08-video-plan.json`, `08-video-plan.md`; optionally rendered files in `<episode>/video/`.

Ends at handoff: never publishes or uploads anything.

## Common mistakes
- 2026-12-15: Treating script running-time estimates as exact clip times. Only `clips.md` or a transcript gives `"timing": "exact"`; everything else is `estimated` and must be checked against the recording.
- 2026-12-15: Captions paraphrased to fit the screen. Split the line instead; caption text is the speaker's exact words.
- 2026-12-15: Assuming a renderer shapes Persian correctly. Always run the one-card Vazirmatn test before batch rendering.
- 2026-12-15: Installing Node packages without asking. Detection is fine; installation needs a clear yes.
