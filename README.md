# 🎙️ Podcast Writer

**A multi-agent podcast content studio for Claude Code.** Give it a topic; a team of seven specialist agents researches it, structures the episode, writes the script, fact-checks it, and packages it with release notes, a trailer and a week of social content.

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
| `researcher` | `01-research.md`: sourced facts, stories, quotes, angles, gaps |
| `architect` | `02-outline.md`: angle, hook options, run of show with timings |
| `scriptwriter` | `03-script.md`: full script, talking points, or interview run-of-show |
| `editor` | revised script + `04-edit-report.md`: fact-check table, timing |
| `release-writer` | `05-release.md`: titles, descriptions, show notes, chapters, announcement |
| `trailer-writer` | `06-trailer.md`: 30–60 s trailer, 10–15 s teaser, alternative hooks |
| `social-writer` | `07-social.md`: audiogram quotes, Reels/Shorts scripts, posts per platform, carousel, thread, release-week schedule |

A **Show Bible** (`show-bible.md` in your project) holds your show's name, hosts, audience, tone and platforms, so every episode sounds like *your* show. The skill helps you create it on first use.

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

[MIT](LICENSE)
