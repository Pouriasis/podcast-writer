<!--
  Podcast Writer (podcast-writer): free, open-source multi-agent podcast content plugin for Claude Code.
  Research, outline, script, fact-check, show notes, trailer and social posts. English and Persian (Farsi).
  Solo, co-host, interview, narrative and panel shows. MIT licensed.
-->

<img src="assets/readme/hero.svg" width="1200" alt="Podcast Writer: your podcast writers' room inside Claude Code. Topic in; researched script, show notes, trailer, posts and Word/PDF out. English and Persian, twelve agents, 23 commands, every show format." />

<h1 align="center">Podcast Writer</h1>

<p align="center">
  <b>A podcast writers' room inside <a href="https://claude.com/product/claude-code">Claude Code</a>.</b><br />
  Give it a topic. Get a researched, fact-checked script and everything you need to publish it.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#see-it-in-action">Demo</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#start-from-where-you-are">Commands</a> ·
  <a href="#meet-the-team">Team</a> ·
  <a href="#your-first-episode">First episode</a> ·
  <a href="#faq">FAQ</a> ·
  <a href="README.fa.md">فارسی</a>
</p>

<p align="center">
  <a href="https://claude.com/product/claude-code"><img src="https://img.shields.io/badge/Claude%20Code-Plugin-c98a4b" alt="Claude Code plugin" /></a>
  <a href="https://github.com/Pouriasis/podcast-writer/releases"><img src="https://img.shields.io/github/v/tag/Pouriasis/podcast-writer?label=version&color=0b7d80" alt="Version" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT" /></a>
  <img src="https://img.shields.io/badge/languages-English%20%C2%B7%20%D9%81%D8%A7%D8%B1%D8%B3%DB%8C-2a1810" alt="Languages: English and Persian" />
  <a href="https://github.com/Pouriasis/podcast-writer"><img src="https://img.shields.io/github/stars/Pouriasis/podcast-writer?style=flat" alt="GitHub stars" /></a>
</p>

**Podcast Writer is a free plugin for Claude Code.** Tell it what your episode is about. A team of specialist AI agents researches the topic, plans the episode, writes a script made to be spoken, checks every fact, and packages the episode for release. You approve the plan before a word of script is written.

What you get for every episode:

- **A recording script** written for the ear, in your show's voice: full script, talking points for co-hosts, or a run-of-show with a question bank for interviews (it never writes your guest's answers).
- **A fact-check report.** Every claim traced to a source, unverified ones marked so they never get read on air by accident.
- **A release package.** Five title options, show notes, chapters, a release announcement, YouTube metadata.
- **A trailer and a teaser** built from real lines of the episode, without giving away the ending.
- **A week of social content.** Posts for Instagram, X, LinkedIn, Telegram and more, Reels/Shorts scripts, audiogram quotes, a carousel, and a posting schedule, each checked against the platform's character limit.
- **One visual page** with all of it, plus **Word and PDF** files of the script.
- **After you record:** show notes with real chapter times, clips with exact start and end times, and posts, all from your transcript.
- **Around the episode:** interview prep, guest invitations, sponsor reads, a blog post, a season plan, and a video plan for audiograms and Reels.

It works in **English and Persian (فارسی)**, right-to-left included, and with any format: **solo, co-host, interview, narrative, panel**.

## See it in action

A real test episode, made with the plugin: *"It's called a coffeehouse, so why does it serve tea?"*, a 20-minute Persian solo episode on the history of coffee in Iran. Everything below is on one page the plugin builds.

<p align="center">
  <img src="assets/readme/page-research.png" width="49%" alt="The research section: a timeline of four centuries of coffee and tea in Iran with era colors and confidence tags, and a chart showing 20 of 31 facts are high confidence, with where the facts came from." />
  <img src="assets/readme/page-outline.png" width="49%" alt="The outline section: a 20-minute run-of-show bar split into segments, the recommended hook and a second option, and segment cards with timings and cautions." />
</p>
<p align="center">
  <img src="assets/readme/page-script.png" width="49%" alt="The script reader: segments that open and close, the host's name in color, music and sound cues in gray, and the length of each segment." />
  <img src="assets/readme/page-social.png" width="49%" alt="The social section: a chart of how much of each platform's character limit every post uses, the best hook line, and audiogram quotes with timecode placeholders." />
</p>

<p align="center"><sub>Research timeline · outline approval · script reader · social posts with character limits</sub></p>

## How it works

<img src="assets/readme/pipeline.svg" width="1200" alt="How an episode gets made: onboarding once, then researcher, architect, your approval, scriptwriter and editor, then release, trailer and social writers in parallel, ending in a visual page and Word and PDF files." />

1. **It learns your show** (first run only). See [below](#first-run-it-gets-to-know-your-show).
2. **The researcher** digs into the topic from the web, from your own notes and files, or both. Every fact gets a source and a confidence level.
3. **The architect** picks one angle, writes two hook options and plans every segment against your target length.
4. **You approve the outline** on the visual page, or ask for changes.
5. **The scriptwriter** writes it to be spoken: short sentences, signposts, stories before abstractions.
6. **The editor** checks every claim against the research, fixes the flow, and times every segment.
7. **Three writers work in parallel** on the release package, the trailer and the social posts.

After delivery, ask for targeted changes ("make the cold open punchier", "another trailer", "a more formal LinkedIn post"). Only the agent that owns that piece runs again.

## Start from where you are

**Type `/podcast` to see every command.** It shows a menu with your show's status and what to do next. Add a word to start one directly: `/podcast new <topic>`, `/podcast trailer`, `/podcast export`.

Not every episode starts from a blank page. Use the command that fits where you are:

| If you… | Run |
|---|---|
| only have a topic | `/podcast-writer:podcast-writer` (or just ask for an episode) |
| wrote the script yourself | `/podcast-writer:podcast-review` |
| already recorded the episode | `/podcast-writer:podcast-repurpose`, then `podcast-clips` |
| have a guest booked | `/podcast-writer:podcast-interview-prep` |
| want to invite a guest | `/podcast-writer:podcast-guest-pitch` |
| are planning a season | `/podcast-writer:podcast-season` |
| want just one piece | `podcast-research`, `podcast-outline`, `podcast-script`, `podcast-release`, `podcast-trailer`, `podcast-social` |
| need more around the episode | `podcast-ad-read`, `podcast-blog`, `podcast-video`, `podcast-export` |
| finished an episode and edited our draft | `/podcast-writer:podcast-retro`, so the next one sounds more like you |

Small asks stay small: "just give me five titles" runs one agent, not the whole pipeline. All 23 commands, with example prompts in English and Persian: [docs/COMMANDS.md](docs/COMMANDS.md).

**Optional extensions** (they need extra tools and always ask first): `podcast-audio` transcribes recordings with Whisper and cleans audio with ffmpeg, `podcast-voice` makes a draft trailer voice-over with a text-to-speech service, `podcast-video` renders the video plan with [Kinetograph](https://github.com/0xS4N4TG/kinetograph), and `podcast-sync` sends deliverables to Notion or Google Docs through your own connectors. See [docs/EXTENSIONS.md](docs/EXTENSIONS.md).

Nothing is ever published, posted, uploaded or emailed for you. The work stops where you take over.

### First run: it gets to know your show

<img src="assets/readme/onboarding.svg" width="1200" alt="Onboarding asks one question at a time with a progress marker and clickable options. Three paths: existing podcast, new podcast, quick start." />

The first time you use it, it asks one thing: **do you already make this podcast, or is it new?**

- **Existing podcast.** Share past transcripts or scripts, research notes, show notes or your RSS feed, and posts that worked. The `show-analyst` agent learns your voice, structure and research habits, then asks only what it couldn't figure out.
- **New podcast.** A guided conversation about the idea, the show, and how you research and publish: one question at a time, with a progress marker and clickable options.
- **Quick start.** Four questions and straight to writing. Set up the rest later.

The answers become a **Show Bible** (`show-bible.md`) and a `show-profile/` folder in your project. Every agent reads them, so every episode sounds like *your* show. Until onboarding is complete, no writing agent will run, even if you call one directly.

## Meet the team

| Agent | Role | Writes |
|---|---|---|
| `show-analyst` | Learns an existing show | draft Show Bible, voice and research profiles |
| `researcher` | Research desk | `01-research.md`: sourced facts, stories, quotes, angles, gaps |
| `architect` | Story editor | `02-outline.md`: angle, hooks, run-of-show with timings |
| `scriptwriter` | Writer | `03-script.md`: script, talking points or interview run-of-show |
| `editor` | Fact-checker and editor | revised script + `04-edit-report.md` |
| `release-writer` | Release desk | `05-release.md`: titles, show notes, chapters, announcement |
| `trailer-writer` | Promo producer | `06-trailer.md`: trailer, teaser, alternative hooks |
| `social-writer` | Social media | `07-social.md`: posts, clips, carousel, thread, schedule |
| `guest-researcher` | Guest booker | `guest-dossier.md`: verified bio, past interviews, fresh angles, topics to avoid |
| `repurposer` | Post-production | show notes with real chapters, verbatim quotes, clips and posts from a transcript |
| `ad-writer` | Sponsor desk | `10-ad-read.md`: host-read ads in several lengths, with the disclosure |
| `video-producer` | Video desk | `08-video-plan.json`: audiograms, vertical clips, title and quote cards |

Each agent has its own model and step limit. Two hooks keep things safe: one stops episode files from being written before onboarding, the other checks Persian spelling and character limits after every write.

## Install

<img src="assets/readme/install.svg" width="1200" alt="Install in three messages: add the marketplace, install the plugin, then start a new session and ask for an episode. Send each command as its own message." />

You need [Claude Code](https://claude.com/product/claude-code). **Send each command as its own message**: Claude Code accepts one `/plugin` command at a time.

**Step 1. Add the marketplace.** Send this, and wait until it says the marketplace was added:

```
/plugin marketplace add Pouriasis/podcast-writer
```

**Step 2. Install the plugin.** Then send:

```
/plugin install podcast-writer@podcast-writer
```

**Step 3. Start a new session** (or restart Claude Code) so the plugin loads, then send:

```
/podcast
```

You'll see the command menu. On first use it points you to `/podcast setup`, which gets to know your show. See [Your first episode](#your-first-episode).

Without the plugin system, or in Codex and other tools that read Agent Skills, use the manual installer (`install.ps1` on Windows, `install.sh` on macOS and Linux). Details: [docs/INSTALLATION.md](docs/INSTALLATION.md).

<details>
<summary><b>Troubleshooting</b></summary>
<br />

- **`/plugin only works on a single line`**: you sent both commands in one message. Send them one at a time.
- **The agents don't show up after installing**: start a new session or restart Claude Code.
- **Word/PDF export or exact word counts don't work**: install Python 3 and have Chrome, Edge or Chromium on your machine. On Windows, if `python` opens the Microsoft Store, install Python from python.org. Everything else works without them; counts are then estimated.
- **Update to the latest version**: `/plugin marketplace update podcast-writer`, then reinstall.
- More: [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

</details>

## Your first episode

Just ask, in English or Persian:

```
Write a 30-minute interview episode with Dr. Sara Ahmadi about sleep science.
Use the web plus my notes in notes/sleep.md.
```

```
یه اپیزود ۲۰ دقیقه‌ای تک‌نفره درباره‌ی تاریخ قهوه در ایران بنویس، با تریلر و پست‌های اینستاگرام.
```

The first time, it gets to know your show. Then it researches, shows you the outline for approval, and delivers the rest. Each episode gets its own folder: `episodes/<date>-<slug>/`.

When the script is final, say so and ask for **Word or PDF**.

Want to see the output first? Two complete example episodes, made with fictional demo shows, are in [`examples/`](examples/): a Persian solo science episode and an English interview run-of-show.

## Requirements

- [Claude Code](https://claude.com/product/claude-code).
- Optional, for Word/PDF export, the visual page, exact counts and the hooks: Python 3 and Chrome, Edge or Chromium. The fonts are bundled.
- Optional extensions only: ffmpeg and Whisper (audio), a text-to-speech API key (voice), Node.js 22 and Kinetograph (video).

## Customize

- **Your show:** edit `show-bible.md` in your project.
- **The team:** agent prompts live in [`agents/`](agents/). The orchestrator is [`skills/podcast-writer/SKILL.md`](skills/podcast-writer/SKILL.md); every other command is a skill in [`skills/`](skills/).
- **How it fits together:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
- **Formats, language rules, platform limits:** [`skills/podcast-writer/references/`](skills/podcast-writer/references/).

## Principles

- **No invented facts, quotes or guest answers.** Unverifiable claims are marked `[VERIFY]`.
- **Written for the ear,** not the eye.
- **You approve the outline** before the script is written.
- **Your voice wins.** The Show Bible beats every default.

## FAQ

<details>
<summary><b>Is it free?</b></summary>
<br />

Yes. Podcast Writer is MIT licensed and runs on your existing Claude Code plan.

</details>

<details>
<summary><b>Does it record or edit audio?</b></summary>
<br />

Not by default. It writes everything around the recording: research, script, show notes, trailer script and social posts, and it can work from your transcript after you record. The optional `podcast-audio` extension can transcribe a recording (Whisper) and trim silences and even out loudness (ffmpeg), if you have those tools; it asks before running anything.

</details>

<details>
<summary><b>Will it make things up?</b></summary>
<br />

It is built not to. Every claim in the script is tagged with the research item it came from, the editor checks each one, and anything it can't verify is either softened, removed or marked `[VERIFY]` and highlighted in the Word/PDF so you see it before recording.

</details>

<details>
<summary><b>Can it write in my voice?</b></summary>
<br />

Yes. Give it past episodes during onboarding and the `show-analyst` agent learns your openings, humor, pacing and favorite phrases. For a new show, it follows the tone you describe.

</details>

<details>
<summary><b>Does it support Persian properly?</b></summary>
<br />

Yes: spoken Persian for scripts, correct half-spaces (ZWNJ), Persian «ی» and «ک», Persian digits, right-to-left pages, and Word/PDF files set in Vazirmatn.

</details>

<details>
<summary><b>What has been tested?</b></summary>
<br />

Version 0.2.0 was tested end to end on a real Persian solo episode. For 0.3.0, the two example episodes were produced with the agents' instructions (a Persian solo and an English interview), the scripts and hooks have 106 automated tests that run on Windows, macOS and Linux, and the installers were tested on Windows. Not yet tested by real users: the new commands after recording (repurpose, clips, retro), and the optional extensions with real audio, voice or video tools. Reports are very welcome.

</details>

## Contributing

Issues and pull requests are welcome, especially new formats, platforms, languages and example episodes. Start with [CONTRIBUTING.md](CONTRIBUTING.md); security reports go through [SECURITY.md](SECURITY.md), and [PRIVACY.md](PRIVACY.md) explains what leaves your machine.

## License

[MIT](LICENSE). Bundled fonts: [Vazirmatn](https://github.com/rastikerdar/vazirmatn) and [Inter](https://github.com/rsms/inter), both under the SIL Open Font License 1.1 (licenses in `skills/podcast-writer/assets/fonts/`).
