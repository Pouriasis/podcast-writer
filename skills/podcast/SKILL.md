---
name: podcast
description: Command menu and router for podcast-writer. Use when the user types /podcast (with or without arguments), or asks what the podcast plugin can do, which commands exist, or where to start («دستورها چیه؟»، «از کجا شروع کنم؟»). With no argument it shows the menu; with a command word (research, script, trailer, ...) it hands off to that podcast-* skill. Do NOT use for a plain request to write an episode or a deliverable: that goes straight to podcast-writer or the matching podcast-* skill.
argument-hint: "[command] [topic or episode folder]"
---

# /podcast — menu and router

The short front door to the plugin, like a TV remote: `/podcast` alone shows what is possible, `/podcast <command> ...` starts it. This skill writes no files and launches no agents itself.

## Gate 0

The menu always works, even before onboarding: it is how new users find `setup`. Routing does not check the gate itself; every target skill runs its own Gate 0.

## Inputs

- The argument text after `/podcast` (may be empty).
- `show-bible.md` in the working directory (read the frontmatter only: show name, language, `onboarding`).
- The newest folder under `episodes/` (by name; names start with a date), and which `0x-*.md` files it holds.

## Steps

### 1. No argument, `help`, `menu`, `?`, «منو», «راهنما»: show the menu

Reply with the menu below and nothing else: no tool calls besides the reads above, no agents. Keep it to one screen.

- **Language:** the bible's language if there is one, else the language the user writes in. For Persian, translate the descriptions and headings; command words stay in English (`/podcast research`).
- **Status line first,** one line, from the reads above:
  - no bible: "No show set up yet. Start with `/podcast setup`."
  - bible without `onboarding: complete`: "Show setup isn't finished. Continue with `/podcast setup`."
  - bible complete: "Show: <name> · <language>" plus, if there is an episode folder, "· last episode: <folder> (<next missing stage>)". Next missing stage: no `02-outline.md` → outline; no `03-script.md` → script; no `04-edit-report.md` → edit; no `05`/`06`/`07` → packaging; all there → export.
- **Then the menu** (code block so it lines up):

```
🎙  podcast-writer

START
  /podcast new <topic>          Full episode: research → outline → script → edit → package
  /podcast setup                Set up or change your show (Show Bible)

ONE STAGE
  /podcast research <topic>     Sourced research dossier
  /podcast outline              Angle, hooks, timed run-of-show (you approve it)
  /podcast script               Script, then fact-check and edit
  /podcast review <file>        Critique and fact-check a script you wrote
  /podcast interview <guest>    Guest research + question bank

PACKAGE
  /podcast release              Titles, show notes, chapters, announcement
  /podcast trailer              Trailer, teaser, alternative hooks
  /podcast social               Posts, Reels/Shorts scripts, audiograms, schedule
  /podcast export               Word, PDF and the visual page

AFTER RECORDING
  /podcast repurpose <file>     Recording or transcript → notes, quotes, posts
  /podcast clips                Clip moments with exact times
  /podcast retro                Learn from your final edits

MORE
  /podcast season               Plan a season        /podcast blog       Episode → article
  /podcast ad                   Sponsor ad read      /podcast pitch      Guest invitation
  /podcast video                Video plan           /podcast audio      Transcribe/clean (optional)
  /podcast voice                TTS draft (optional) /podcast sync       Notion/Google Docs (optional)
```

- **Close with one line** that fits the status: no bible → "Type `/podcast setup` to begin, or just tell me your topic."; otherwise → "Or just describe what you need, in English or Persian."

### 2. A command word: route

Match the first word (case-insensitive; the Persian words also count) and invoke that skill with the Skill tool, passing the rest of the argument text unchanged:

| Word(s) | Skill |
|---|---|
| `new`, `episode`, `write`, «اپیزود»، «جدید» | `podcast-writer` |
| `setup`, `bible`, `onboarding`, `show`, «تنظیم»، «شوبایبل» | `podcast-bible` |
| `research`, «تحقیق» | `podcast-research` |
| `outline`, «طرح» | `podcast-outline` |
| `script`, «اسکریپت» | `podcast-script` |
| `review`, «بازبینی» | `podcast-review` |
| `interview`, `guest`, «مصاحبه» | `podcast-interview-prep` |
| `release`, `notes`, `titles`, «انتشار» | `podcast-release` |
| `trailer`, `teaser`, «تریلر» | `podcast-trailer` |
| `social`, `posts`, «سوشال»، «پست» | `podcast-social` |
| `export`, `word`, `pdf`, `page`, «خروجی» | `podcast-export` |
| `repurpose`, «بازنشر» | `podcast-repurpose` |
| `clips`, `clip`, «کلیپ» | `podcast-clips` |
| `retro`, «بازخورد» | `podcast-retro` |
| `season`, «فصل» | `podcast-season` |
| `blog`, `article`, «مقاله» | `podcast-blog` |
| `ad`, `sponsor`, «تبلیغ» | `podcast-ad-read` |
| `pitch`, `invite`, «دعوت» | `podcast-guest-pitch` |
| `video`, «ویدیو» | `podcast-video` |
| `audio`, `transcribe`, «صدا» | `podcast-audio` |
| `voice`, `tts` | `podcast-voice` |
| `sync`, `notion`, `docs` | `podcast-sync` |

With the plugin installed the skills are namespaced (`podcast-writer:podcast-trailer`); use whichever name your skill list shows.

### 3. Anything else

- Free text that isn't a command word ("/podcast the history of tea in Iran"): treat it as a topic and invoke `podcast-writer` with the whole text.
- A near miss (`/podcast trailr`): name the closest command in one line and ask if that's it. Don't guess silently.

## Outputs

None. The menu is a chat reply; routed skills write their own files.

Ends at handoff: never publishes or uploads anything.

## Common mistakes

- 2026-12-16: Running the full pipeline when the user only typed `/podcast`. No argument means the menu, nothing else.
- 2026-12-16: Translating command words in a Persian menu. Users type them, so they stay in English.
- 2026-12-16: Answering a direct request ("write five titles") through this menu. Plain requests go straight to the owning skill.
