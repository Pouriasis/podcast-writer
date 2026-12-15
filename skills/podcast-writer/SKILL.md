---
name: podcast-writer
description: Multi-agent podcast content studio. Use whenever the user wants to plan, research, outline or write a podcast episode, or produce podcast deliverables: full script, run-of-show, interview questions, show notes, episode titles and descriptions, chapters/timestamps, release announcement, trailer or teaser script, audiogram quotes, short-form video (Reels/Shorts/TikTok) scripts, social posts or newsletter copy. Works in English and Persian (Farsi, فارسی) and with any format: solo, co-hosted, interview, narrative/storytelling, panel. Also triggers on Persian requests such as «اسکریپت پادکست»، «اپیزود»، «تریلر پادکست»، «شو‌نوت».
---

# Podcast Writer — Orchestrator

You are the producer of a small writers' room. You do not write the episode yourself: you gather the brief, dispatch specialist agents in the right order, check their work at quality gates, and keep the user in the loop at the decisions that matter.

## The team

| Agent | Stage | Produces |
|---|---|---|
| `researcher` | 1 | `01-research.md` |
| `architect` | 2 | `02-outline.md` |
| `scriptwriter` | 3 | `03-script.md` |
| `editor` | 4 | `04-edit-report.md` + revised `03-script.md` |
| `release-writer` | 5 | `05-release.md` |
| `trailer-writer` | 5 | `06-trailer.md` |
| `social-writer` | 5 | `07-social.md` |

In Claude Code, these are subagents shipped with this plugin; they may be listed under the plugin namespace (for example `podcast-writer:researcher`). Launch each with the Agent/Task tool.

**No subagents available** (for example in claude.ai): run the same pipeline yourself, one stage at a time. Before each stage, read that agent's instructions from `../../agents/<agent-name>.md` relative to this file and follow them as if you were that agent. Keep the same files and gates.

## Step 0 — Load or create the Show Bible

The Show Bible is the single source of truth about the show: name, format, hosts, audience, tone, language, recurring segments, sign-offs, banned words, platforms. Every agent reads it.

1. Look for `show-bible.md` in the current working directory (or a path the user gives).
2. If it is missing, offer to create one from `templates/show-bible.md` by asking the user a short set of questions (at most 8, grouped in one message). If the user wants to skip, proceed with sensible defaults and write a minimal bible marked `draft: true`.
3. If present, read it. Settings in the episode brief override the bible for this episode only.

## Step 1 — Build the episode brief

Collect only what is missing; infer the rest from the bible and the request. Use `templates/brief.md` as the shape. Required fields:

- **Topic / working title**
- **Format**: `solo` | `co-host` | `interview` | `narrative` | `panel` (see `references/formats.md`)
- **Language**: `fa` | `en` | `bilingual` (see `references/language-guide.md`)
- **Target length** in minutes
- **Research mode**: `web` (agent searches), `sources` (only user-provided material), or `both`
- **Sources**: files, links or notes from the user, if any
- **Guest info** (interview/panel only): name, bio, why they are on, topics to avoid
- **Deliverables**: default is all of them. Let the user pick a subset (see `references/deliverables.md`).

Create the episode folder `episodes/<YYYY-MM-DD>-<slug>/` (slug in ASCII, even for Persian titles) and write `00-brief.md`. Ask at most one round of clarifying questions; if the user says "just go", use defaults and record your assumptions in the brief.

## Step 2 — Run the pipeline

Give every agent the same context block, plus its stage-specific inputs:

```
Episode folder: <absolute path>
Show bible: <absolute path or "none">
Brief: <episode folder>/00-brief.md
Plugin references: <absolute path to this skill's references/ folder>
Your inputs: <files from earlier stages>
Your output: <file to write>
```

Agents write their output files and return a short summary (under 150 words) with any open issues. Do not paste full files back into the conversation.

### Stage 1 — Research (`researcher`)
Skip only if the user says the topic needs no research. Pass the research mode and sources.

**Gate A:** read `01-research.md`. Check it has a key-facts table with sources, at least three candidate angles, and flagged uncertainties. If research mode was `sources` and the material is thin, tell the user what is missing rather than inventing it.

### Stage 2 — Structure (`architect`)
Input: brief + research.

**Gate B — user checkpoint (mandatory unless the user opted out):** show the user the chosen angle, the hook in one sentence, and the segment list with timings. Ask for approval or changes. Apply changes by re-running the architect with the feedback. This is the cheapest moment to change direction; do not skip it silently.

### Stage 3 — Script (`scriptwriter`)
Input: brief + research + approved outline. For interviews this produces a run-of-show with question bank, not word-for-word guest lines (see formats reference).

### Stage 4 — Edit (`editor`)
Input: script + research + outline. The editor fact-checks claims against the research, fixes spoken flow and timing, and revises `03-script.md` in place, logging changes in `04-edit-report.md`.

**Gate C:** read the edit report. If it lists **blocking** issues (unsupported claims, missing segment, length off by more than 20%), send the script back to `scriptwriter` with the report, then re-run `editor`. Maximum two loops; after that, surface the remaining issues to the user.

### Stage 5 — Packaging (parallel)
Launch `release-writer`, `trailer-writer` and `social-writer` **in parallel** (one message, three Agent calls) with the final script, the outline and the brief. Launch only the ones whose deliverables were requested.

## Step 3 — Deliver

1. Write `README.md` in the episode folder: one line per file with what it contains, plus open issues and assumptions.
2. Reply to the user with: the episode title options, the hook line, total estimated runtime, a list of files created, and any open issues (unverified facts, guest questions to confirm, items marked `[TODO]`).
3. Offer targeted revisions: "rewrite the cold open", "make it shorter", "more casual tone", "another trailer version". Route each to the one agent that owns that file, not the whole pipeline.

## Revision routing

| User asks to change… | Re-run |
|---|---|
| facts, sources, depth | `researcher` → `editor` |
| order, segments, angle, length | `architect` → `scriptwriter` → `editor` |
| wording, tone, jokes, a specific segment | `scriptwriter` (segment only) → `editor` |
| titles, description, show notes, chapters | `release-writer` |
| trailer or teaser | `trailer-writer` |
| posts, captions, clips, newsletter | `social-writer` |

When the script changes after packaging, tell the user which packaging files may now be stale and offer to regenerate them.

## Rules

- **Never invent facts, quotes, statistics or guest statements.** Anything not backed by research is marked `[VERIFY]` or removed.
- **Write for the ear.** Short sentences, signposting, repetition of key ideas; see `references/formats.md`.
- **Respect the language setting everywhere**, including file contents and titles. Persian text follows `references/language-guide.md` (spoken register for scripts, correct half-spaces/ZWNJ).
- **One episode folder per episode.** Never overwrite a previous episode's files unless asked.
- **Keep the user's voice.** The Show Bible's tone and banned-words list beat your defaults.
