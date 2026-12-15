# 🎙️ Podcast Writer

**A multi-agent podcast content studio for Claude Code.** Give it a topic; a team of specialist agents researches it, structures the episode, writes the script, fact-checks it, and packages it with release notes, a trailer and a week of social content. You get it all on one visual page, plus Word and PDF files of the script.

Works in **English and Persian (فارسی)**, and with any show format: **solo, co-hosted, interview, narrative, panel**.

[فارسی ← README.fa.md](README.fa.md)

---

## How it works

```
 topic ─► Researcher ─► Architect ─► ✋ you approve ─► Scriptwriter ─► Editor ─┬─► Release writer
          (web and/or     (angle, hook,                (script for     (fact-check, ├─► Trailer writer
           your sources)   segments, timing)            the ear)        flow, time)  └─► Social writer
                                                                                       (in parallel)
```

| Agent | Output |
|---|---|
| `show-analyst` | learns an existing show from its past episodes: draft Show Bible, voice and research profiles |
| `researcher` | `01-research.md`: sourced facts, stories, quotes, angles, gaps |
| `architect` | `02-outline.md`: angle, hook options, run of show with timings |
| `scriptwriter` | `03-script.md`: full script, talking points, or interview run-of-show |
| `editor` | revised script + `04-edit-report.md`: fact-check table, timing |
| `release-writer` | `05-release.md`: titles, descriptions, show notes, chapters, announcement |
| `trailer-writer` | `06-trailer.md`: 30–60 s trailer, 10–15 s teaser, alternative hooks |
| `social-writer` | `07-social.md`: audiogram quotes, Reels/Shorts scripts, posts per platform, carousel, thread, release-week schedule |

### First run: it gets to know your show

The first time you use it, it asks one question: **do you already make this podcast, or is it new?**

- **Existing podcast:** share past transcripts or scripts, research notes, show notes or your RSS feed, and posts that worked. The `show-analyst` agent learns your voice, structure and research habits, then asks only about what it couldn't figure out.
- **New podcast:** a guided conversation about the idea, the show, and how you research and publish. One question at a time, with a progress marker and clickable options, never a wall of questions.
- **Quick start:** four questions and straight to an episode; set up the show later.

The result is a **Show Bible** (`show-bible.md`) and a `show-profile/` folder in your project, read by every agent, so every episode sounds like *your* show.

Onboarding is required: until it is complete, no writing agent will run, even if you call one directly.

## What you get

- **A visual episode page** that grows with each stage: research timeline and charts, the outline as a run-of-show bar, the script reader, the fact-check report, and every release and social text with Copy buttons and character counts against each platform's limit. Published as a Claude artifact when available, otherwise a local HTML file.
- **Word and PDF** of the approved script: right-to-left Persian, Vazirmatn and Inter fonts (bundled, embedded in the PDF), a cover page, styled cues, and unverified claims highlighted so they never get read on air by accident.
- **Markdown working files** in `episodes/<date>-<slug>/`, one per stage.

## Requirements

- Claude Code.
- For Word/PDF export and exact word counts: Python 3 and Chrome, Edge or Chromium. Without them everything else still works; counts are estimated.

## Status

Version 0.2.0 has been tested end to end on a real Persian solo episode. Interview and English episodes, and the first-run onboarding, haven't been tested yet. Reports are very welcome.

## Install

In Claude Code:

```
/plugin marketplace add Pouriasis/podcast-writer
/plugin install podcast-writer@podcast-writer
```

## Use

Just ask, in English or Persian:

> Write a 30-minute interview episode with Dr. Sara Ahmadi about sleep science. Use the web plus my notes in `notes/sleep.md`.

> یه اپیزود ۲۰ دقیقه‌ای تک‌نفره درباره‌ی تاریخ قهوه در ایران بنویس، با تریلر و پست‌های اینستاگرام.

Each episode gets its own folder: `episodes/<date>-<slug>/`.

After delivery you can ask for targeted changes ("make the cold open punchier", "another trailer version", "LinkedIn post more formal"). Only the agent that owns that file re-runs.

## Customize

- **Your show:** edit `show-bible.md` in your project.
- **The team:** agent prompts live in [`agents/`](agents/). The orchestrator is [`skills/podcast-writer/SKILL.md`](skills/podcast-writer/SKILL.md).
- **Formats, language rules, deliverables:** [`skills/podcast-writer/references/`](skills/podcast-writer/references/).

## Principles

- **No invented facts, quotes or guest answers.** Unverifiable claims are marked `[VERIFY]`.
- **Written for the ear**, not the eye.
- **You approve the outline** before the script is written.

## Contributing

Issues and pull requests are welcome, especially new formats, platforms, languages and example episodes.

## License

[MIT](LICENSE). Bundled fonts: [Vazirmatn](https://github.com/rastikerdar/vazirmatn) and [Inter](https://github.com/rsms/inter), both under the SIL Open Font License 1.1 (licenses in `skills/podcast-writer/assets/fonts/`).
