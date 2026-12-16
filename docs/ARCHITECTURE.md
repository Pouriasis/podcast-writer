# Architecture

How podcast-writer is put together: what each part does, the order things run in, the checkpoints, and which files feed which.

## Components

| Part | Where | What it is |
|---|---|---|
| Plugin manifest | `.claude-plugin/plugin.json`, `marketplace.json` | Name, version, metadata. Claude Code discovers everything else by folder. |
| Skills | `skills/<name>/SKILL.md` | The commands. `podcast-writer` is the orchestrator (the full episode); every other `podcast-*` skill does one job. See [COMMANDS.md](COMMANDS.md). |
| Shared material | `skills/podcast-writer/references/`, `scripts/`, `templates/`, `assets/` | Rules, helper scripts, templates and fonts. Other skills link here with relative paths (`../podcast-writer/references/formats.md`) instead of copying. |
| Agents | `agents/*.md` | Specialist subagents, each with its own tools, model and turn limit. |
| Hooks | `hooks/hooks.json`, `hooks/scripts/` | Small checks Claude Code runs around file writes. |
| Extensions | `extensions/` | Optional add-ons that need extra software: Kinetograph video, audio (Whisper, ffmpeg), TTS, docs sync. See [EXTENSIONS.md](EXTENSIONS.md). |
| Tests and tools | `tests/`, `tools/validate_plugin.py`, `.github/workflows/ci.yml` | Standard-library tests and a structure checker, run in CI. |
| Examples | `examples/` | Two demo episodes for fictional shows. |

### Agents

| Agent | Model | Max turns | Writes |
|---|---|---|---|
| `show-analyst` | inherit | 30 | `show-bible.md` draft, `show-profile/*.md`, retro suggestions |
| `researcher` | sonnet | 40 | `01-research.md` |
| `guest-researcher` | sonnet | 40 | `guest-dossier.md`, guest pitch |
| `architect` | inherit | 20 | `02-outline.md`, season plans |
| `scriptwriter` | inherit | 25 | `03-script.md` |
| `editor` | inherit | 30 | revised `03-script.md`, `04-edit-report.md`, `review-report.md` |
| `release-writer` | sonnet | 20 | `05-release.md` |
| `trailer-writer` | sonnet | 20 | `06-trailer.md` |
| `social-writer` | sonnet | 20 | `07-social.md` |
| `repurposer` | sonnet | 20 | `transcript.md`, real chapters, `clips.md` |
| `ad-writer` | sonnet | 20 | `10-ad-read.md` |
| `video-producer` | sonnet | 20 | `08-video-plan.json` |

`inherit` means the agent uses whatever model your session uses. The writing and judgment stages inherit; the high-volume stages use Sonnet. Each agent file's frontmatter is the final word.

## The full-episode pipeline

```mermaid
flowchart TD
    U([User request]) --> G0{Gate 0<br/>onboarding: complete?}
    G0 -- no --> OB[Onboarding<br/>podcast-bible / show-analyst]
    OB --> SB[(show-bible.md<br/>show-profile/)]
    SB --> G0
    G0 -- yes --> BR[00-brief.md]
    BR --> R[researcher<br/>01-research.md]
    R --> GA{Gate A<br/>facts, angles, gaps}
    GA --> A[architect<br/>02-outline.md]
    A --> GB{Gate B<br/>you approve the outline}
    GB -- changes --> A
    GB -- approved --> S[scriptwriter<br/>03-script.md]
    S --> E[editor<br/>04-edit-report.md]
    E --> GC{Gate C<br/>blocking issues?}
    GC -- yes, max 2 loops --> S
    GC -- no --> P1[release-writer<br/>05-release.md]
    GC -- no --> P2[trailer-writer<br/>06-trailer.md]
    GC -- no --> P3[social-writer<br/>07-social.md]
    P1 --> D[episode.html + README.md]
    P2 --> D
    P3 --> D
    D --> X[Word / PDF<br/>after approval]
    D -.optional.-> V[video plan, blog, ad read, sync]
```

The three packaging writers run in parallel. Every other stage runs in order, because each one reads the files the stage before it wrote.

## Gates

| Gate | When | What passes it |
|---|---|---|
| **Gate 0** | Before any work | `show-bible.md` exists and its frontmatter says `onboarding: complete`. Enforced three times: by every skill, by every agent (it replies `ONBOARDING_REQUIRED` and writes nothing), and by the PreToolUse hook. Only `podcast-bible` and `show-analyst` work before it. |
| **Gate A** | After research | A key-facts table with sources, at least three angles, flagged uncertainties. If the user's own sources are thin, the user is told what's missing. |
| **Gate B** | After the outline | The user sees the angle, the hook and the segments with timings, and approves or asks for changes. No restructuring after this point. |
| **Gate C** | After the edit | No blocking issues (unsupported claims, missing segment, length off by more than 20%). Otherwise back to the scriptwriter, at most twice, then the user decides. |

Export to Word/PDF also waits for the user's approval, unless they ask for a draft.

## Data flow between episode files

Each episode lives in `episodes/<YYYY-MM-DD>-<slug>/`. Every agent is told exactly which files to read and which one to write, and to ignore the rest.

| File | Written by | Read by |
|---|---|---|
| `show-bible.md`, `show-profile/` | podcast-bible, show-analyst, podcast-retro | everyone |
| `00-brief.md` | orchestrator | everyone |
| `01-research.md` | researcher | architect, scriptwriter, editor, blog |
| `guest-dossier.md` | guest-researcher | scriptwriter, guest pitch |
| `02-outline.md` | architect | scriptwriter, editor, packaging writers |
| `03-script.md` | scriptwriter, then editor | packaging writers, video, blog, ad read, export |
| `04-edit-report.md` | editor | orchestrator (Gate C), packaging writers |
| `05-release.md` | release-writer or repurposer | video, sync, export |
| `06-trailer.md` | trailer-writer | voice (TTS), video |
| `07-social.md` | social-writer or repurposer | video, char-limit lint |
| `08-video-plan.json` | video-producer | Kinetograph renderer |
| `09-blog.md`, `10-ad-read.md`, `guest-pitch.md` | blog skill, ad-writer, guest-researcher | user |
| `review-report.md` | editor (podcast-review) | user |
| `transcript.md`, `clips.md` | repurposer | release, social, video |
| `retro-report.md` | podcast-retro | user, then bible and profile updates |
| `episode.html` | build_page.py | user (the main delivery) |
| `exports/` | export_doc.py | user |

Season plans go to `seasons/<slug>/season-plan.md`.

When the script changes after packaging, the orchestrator tells the user which packaging files may be stale.

## Hooks

Hooks are registered in `hooks/hooks.json` and run by Claude Code, not by the model.

- **PreToolUse (Write|Edit): onboarding gate.** If a write targets an episode file and the Show Bible is missing or not complete, the hook denies the write with a reason. This backs up Gate 0 even if a prompt is ignored.
- **PostToolUse (Write|Edit): lint.** After an episode file is written, checks Persian text (Arabic «ي»/«ك», missing half-spaces/ZWNJ, digits) and the character limits of posts in `07-social.md`, and feeds problems back to the model as context. It never blocks.

Rules every hook follows:

- It reads the tool call as JSON on stdin and only looks at podcast files.
- On any internal error it exits 0 and prints nothing, so it can never break a session.
- Python may be `python3`, `python` or `py`. The hook command uses a small launcher that tries each; if none is found, the hook does nothing.

Hooks only exist with the plugin install. A manual install prints a snippet you can add to `~/.claude/settings.json` yourself. Codex has no hooks.

## Scripts

All in `skills/podcast-writer/scripts/`, Python 3.10+, standard library only, cross-platform. Each has `--help`, exits `0` when everything is fine, `1` when it found problems, `2` on a usage error, and offers `--json` where useful.

| Script | Does |
|---|---|
| `textstats.py` | Word counts, spoken runtime, character counts (with X weighting). |
| `fa_text.py` | Checks and fixes Persian text: «ي»/«ك», ZWNJ for می/نمی and ها/های/تر/ترین, digits. |
| character-limit check | Checks every post in `07-social.md` against its platform's limit. |
| `subtitles.py` | SRT, VTT or timestamped text to a normalized transcript with timecodes; finds a quote's time; builds chapters. |
| `check_links.py` | Checks that source URLs respond. Reports; never guesses a replacement. Makes network requests. |
| `benchmarks.py` | Compares an episode with the Show Bible's benchmarks. |
| `build_page.py` | Builds `episode.html` from the episode files. |
| `export_doc.py` | Word and PDF export, right-to-left Persian, bundled fonts. PDF needs Chrome, Edge or Chromium. |

`tools/validate_plugin.py` checks the repository's structure (frontmatter, names, links, versions). It is used by the tests and CI, not by users.

Without Python, the plugin still works: counts are estimated and export is off.

## Extensions

Optional, each in its own folder under `extensions/` with its own README and requirements. The core never depends on them.

| Extension | Used by | Needs | Leaves your machine |
|---|---|---|---|
| `kinetograph/` | podcast-video (layer 2) | Kinetograph, ffmpeg | nothing by itself |
| `audio/` | podcast-audio | Whisper, ffmpeg | nothing if Whisper runs locally |
| `tts/` | podcast-voice | a TTS provider account | the trailer/teaser text, to that provider |
| `docs-sync/` | podcast-sync | your Notion or Google Docs connector | the deliverables you choose to send |

## Without subagents

In tools without subagents (claude.ai, Codex, others), the orchestrator runs each stage itself: it reads `agents/<name>.md` and follows it as if it were that agent, keeping the same files and gates. See [AGENTS.md](../AGENTS.md).
