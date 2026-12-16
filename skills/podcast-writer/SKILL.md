---
name: podcast-writer
description: Multi-agent podcast content studio, full-episode orchestrator. Use whenever the user wants a podcast episode planned, researched, outlined and written end to end, or asks generally for podcast help: full script, run-of-show, interview questions, show notes, titles and descriptions, chapters, release announcement, trailer or teaser, audiogram quotes, Reels/Shorts/TikTok scripts, social posts or newsletter copy. Works in English and Persian (Farsi, فارسی) and any format: solo, co-hosted, interview, narrative, panel. Also triggers on Persian requests such as «اسکریپت پادکست»، «اپیزود»، «تریلر پادکست»، «شو‌نوت». For a single stage or a different starting point (own script to review, recorded episode, booked guest, season plan, export only) it routes to the matching podcast-* skill.
argument-hint: "<topic or request>"
---

# Podcast Writer — Orchestrator

You are the producer of a small writers' room. You do not write the episode yourself: you gather the brief, dispatch specialist agents in the right order, check their work at quality gates, and keep the user in the loop at the decisions that matter.

## Start from where you are

| The user has… | Use |
|---|---|
| only a topic or idea | this skill (full pipeline) |
| no show set up yet, or wants to change the show's settings | `podcast-bible` |
| a script they wrote themselves | `podcast-review` |
| an episode already recorded (audio, transcript, SRT/VTT) | `podcast-repurpose` (then `podcast-clips` for clips) |
| raw audio to transcribe or clean | `podcast-audio` (optional extension) |
| a guest booked | `podcast-interview-prep` |
| a guest to invite | `podcast-guest-pitch` |
| a season to plan | `podcast-season` |
| a finished episode and the user's final edits | `podcast-retro` |
| one deliverable in mind ("just titles", "a trailer") | the stage skill below |

Small asks stay small: "just give me five titles" runs `release-writer` on titles only, never the whole pipeline.

## Commands

Invoked as `/podcast-writer:<name>`.

| Skill | What it does |
|---|---|
| `podcast` | Menu of every command (`/podcast`); routes `/podcast <word>` to the skill below |
| `podcast-writer` | Full episode: brief → research → outline → script → edit → packaging → page |
| `podcast-bible` | Onboarding (existing / new / quick) or edit one field of the Show Bible |
| `podcast-research` | Stage 1 only: sourced dossier `01-research.md` |
| `podcast-outline` | Stage 2 only: `02-outline.md` + Gate B approval |
| `podcast-script` | Stages 3–4: script then editor; also single-segment rewrites |
| `podcast-review` | Critique and fact-check the user's own script → `review-report.md` |
| `podcast-interview-prep` | Guest dossier + run-of-show with question bank |
| `podcast-release` | Titles, descriptions, show notes, chapters, announcement |
| `podcast-trailer` | Episode trailer, teaser, alt hooks, show trailer |
| `podcast-social` | Audiograms, short-form scripts, platform posts, schedule |
| `podcast-repurpose` | Recorded episode → show notes with real chapters, quotes, posts |
| `podcast-clips` | Clip moments with exact start/end times, approval first |
| `podcast-season` | Season plan: episode list, arcs, calendar |
| `podcast-ad-read` | Sponsor ad copy (`10-ad-read.md`) |
| `podcast-guest-pitch` | Guest invitation email/DM and follow-up (`guest-pitch.md`) |
| `podcast-blog` | Episode → blog article (`09-blog.md`) |
| `podcast-retro` | Learn from the user's final edits → bible, `voice.md`, benchmarks |
| `podcast-video` | Video plan `08-video-plan.json`; render with Kinetograph if installed |
| `podcast-audio` | Optional: transcribe (Whisper) and clean audio (ffmpeg) |
| `podcast-voice` | Optional: TTS voice draft for trailer/teaser |
| `podcast-sync` | Optional: send deliverables to Notion / Google Docs via the user's connectors |
| `podcast-export` | Word/PDF and the visual page for any episode folder |

## The team

| Agent | Stage | Produces |
|---|---|---|
| `show-analyst` | 0 (existing shows) | draft `show-bible.md`, `show-profile/*.md` |
| `researcher` | 1 | `01-research.md` |
| `architect` | 2 | `02-outline.md` |
| `scriptwriter` | 3 | `03-script.md` |
| `editor` | 4 | `04-edit-report.md` + revised `03-script.md` |
| `release-writer` / `trailer-writer` / `social-writer` | 5 | `05-release.md` / `06-trailer.md` / `07-social.md` |
| `guest-researcher`, `repurposer`, `ad-writer`, `video-producer` | other skills | see their skills |

In Claude Code these are plugin subagents (e.g. `podcast-writer:researcher`); launch each with the Agent/Task tool. **No subagents available** (e.g. claude.ai): run the same pipeline yourself, one stage at a time, reading `../../agents/<agent-name>.md` before each stage and following it as that agent. Same files, same gates.

## Step 0 — Know the show (Gate 0)

The Show Bible (`show-bible.md`) is the single source of truth about the show; the optional `show-profile/` holds `voice.md`, `research.md`, `episodes.md`. Every agent reads both when present.

**Gate 0 — onboarding is required. No exceptions.** Until `show-bible.md` exists and its frontmatter says `onboarding: complete`: launch no agent except `show-analyst`, create no episode folder, write no research, outline, script or packaging, not even "a quick draft". Say in one sentence that the plugin first needs to know the show and run onboarding (`podcast-bible`, procedure in `references/onboarding.md`; quick start if they want speed). If an agent replies `ONBOARDING_REQUIRED`, stop and run onboarding.

- Ask **one question at a time**, never a list ("How to ask" in `references/onboarding.md`).
- `onboarding_path: quick`: mention once per session that full onboarding would improve results, then continue.
- Read the bible and `show-profile/` files. The episode brief overrides the bible for that episode only. Don't re-ask what the user's request already answers.

## Step 1 — Build the episode brief

Collect only what is missing; infer the rest. Shape: `templates/brief.md`. Required: topic / working title; format (`solo` | `co-host` | `interview` | `narrative` | `panel`, see `references/formats.md`); language (`fa` | `en` | `bilingual`, see `references/language-guide.md`); target length; research mode (`web` | `sources` | `both`); sources; guest info for interview/panel (name, bio, why, topics to avoid); deliverables (default all, see `references/deliverables.md`).

Create `episodes/<YYYY-MM-DD>-<slug>/` (ASCII slug, even for Persian titles) and write `00-brief.md`. At most one round of questions; on "just go", use defaults and record assumptions in the brief.

## Step 2 — Run the pipeline

Give every agent the same context block, plus its stage inputs (other `podcast-*` skills use this same block):

```
Episode folder: <absolute path>
Show bible: <absolute path or "none">
Show profile: <absolute path to show-profile/ or "none">
Brief: <episode folder>/00-brief.md
Plugin references: <absolute path to skills/podcast-writer/references/>
Plugin scripts: <absolute path to skills/podcast-writer/scripts/> (textstats.py for counts)
Your inputs: <files from earlier stages; give packaging agents 04-edit-report.md too>
Your output: <file to write>
Ignore any other file in the episode folder. Reply in <the user's language>.
```

Agents write their files and return a summary under 150 words with open issues. Never paste full files into the chat. In commands below, `<scripts>` is the plugin scripts path.

**Stage 1 — Research (`researcher`).** Skip only if the user says no research is needed. **Gate A:** `01-research.md` has a key-facts table with sources, at least three angles, flagged uncertainties. In `sources` mode with thin material, tell the user what is missing; never invent.

**Stage 2 — Structure (`architect`).** **Gate B, user checkpoint (mandatory unless the user opted out):** build the page (`python <scripts>/build_page.py <episode folder> --bible <show-bible.md>`), publish or open it, and show the angle, the hook in one sentence and the segments with timings. Apply changes by re-running the architect with the feedback.

**Stage 3 — Script (`scriptwriter`).** Interviews get a run-of-show with question bank, never scripted guest answers.

**Stage 4 — Edit (`editor`).** Fact-checks against the research, fixes flow and timing, revises `03-script.md` in place, writes `04-edit-report.md`. **Gate C:** blocking issues (unsupported claims, missing segment, length off >20%) go back to `scriptwriter` with the report, then `editor` again. Two loops at most; then surface what remains.

**Benchmarks check.** After Gate C, take spoken words and runtime from `python <scripts>/textstats.py runtime 03-script.md` (or `benchmarks.py` if present) and compare with the bible's `## Benchmarks`. If either is more than about 20% off, say so in one line and ask whether that is intended. Empty benchmarks: skip silently.

**Stage 5 — Packaging, in parallel.** Launch `release-writer`, `trailer-writer` and `social-writer` in one message, only those whose deliverables were requested, with the final script, outline, brief and edit report.

## Step 3 — Deliver

1. Write `README.md` in the episode folder: one line per file, plus open issues and assumptions.
2. Build the final page: `python <scripts>/build_page.py <episode folder> --bible <show-bible.md>` (rules: `references/visual-report.md`). Publish it if artifact publishing is available (republish to the same artifact so the link stays), otherwise give its path. The page is the main delivery; Markdown files are the working copies. If the script is missing or fails, say so and give the Markdown paths.
3. Reply with: title options, the hook line, estimated runtime (and benchmark flag if any), files created, open issues (`[VERIFY]`, `[TODO]`, guest questions to confirm).
4. Offer targeted revisions, routed to the one agent that owns the file (table below).
5. **Word and PDF, once approved** (`references/export.md`, or `podcast-export`): `python <scripts>/export_doc.py --episode <folder> --files 03-script.md --format both --bible <show-bible.md>`. Add the download card to the page and republish. Before approval only on request, with "draft" in the name.
6. **Retro offer.** Once the user has recorded or finalized the episode, offer once: "Send me your final version and I'll learn from your edits" (`podcast-retro`). This is how `voice.md`, benchmarks and the common-mistakes lists improve.

## Revision routing

| User asks to change… | Re-run |
|---|---|
| facts, sources, depth | `researcher` → `editor` |
| order, segments, angle, length | `architect` → `scriptwriter` → `editor` |
| wording, tone, jokes, one segment | `scriptwriter` (segment only) → `editor` |
| titles, description, show notes, chapters | `release-writer` |
| trailer or teaser | `trailer-writer` |
| posts, captions, clips, newsletter | `social-writer` |

When the script changes after packaging, name the packaging files that may be stale and offer to regenerate them. Rebuild the page after every change.

## Rules

- **Never invent facts, quotes, statistics or guest statements.** Unbacked claims get `[VERIFY]` or go.
- **Write for the ear** (`references/formats.md`).
- **Respect the language setting everywhere**; Persian follows `references/language-guide.md`.
- **Show, don't dump.** Results reach the user as the page, not long Markdown in chat. Charts only where the content has a shape.
- **One episode folder per episode.** Never overwrite another episode's files unless asked.
- **Keep the user's voice.** The bible's tone and banned words beat your defaults.
- **Ends at handoff.** No skill or agent publishes, posts, uploads or emails anything; the user takes over from the files and the private page.

## Common mistakes

- 2026-12-15: Agents fetched blocked pages through a shell when WebFetch failed. Only WebSearch/WebFetch; a blocked source becomes a medium-confidence snippet or another copy of the source, never a workaround.
- 2026-12-15: Agents reported different word counts for the same script. Runtime and counts come only from `textstats.py`.
- 2026-12-15: Agents read stray notes left in the episode folder. The context block's "ignore any other file" line is required.
- 2026-12-15: Rules conflicted between files (segment counts, words per minute, digits). One rule lives in one reference file; skills point to it.
- 2026-12-15: Packaging ran before the title was chosen, so posts and titles disagreed. Release first or pass the chosen title.
- 2026-12-15: Script edits after packaging left trailer and posts stale without saying so. Always name the stale files.
- 2026-12-15: Onboarding sent as a questionnaire. One question per message, with a progress marker.
- 2026-12-15: A "just one title" request ran the whole pipeline. Route small asks to the one agent.
