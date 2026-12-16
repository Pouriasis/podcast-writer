# Commands

Every feature of podcast-writer is a **skill**. You can call a skill by name, or just ask in plain English or Persian and Claude picks the right one.

- **Plugin install:** skills are namespaced, so you type `/podcast-writer:podcast-review`.
- **Manual install** (`install.ps1` / `install.sh`): skills are not namespaced, so you type `/podcast-review`.
- **Codex and other tools:** run `/skills` to see how your tool lists them.

The names below use the short form. Add `podcast-writer:` in front if you installed the plugin.

**Before anything else:** every skill except `podcast-bible` checks that your Show Bible (`show-bible.md`) has `onboarding: complete`. If it doesn't, the skill starts onboarding first. This is "Gate 0". See [ARCHITECTURE.md](ARCHITECTURE.md#gates).

**Nothing is published for you.** No skill posts, uploads, emails or publishes anything. Work ends where you take over.

**Small asks stay small.** "Just give me five titles" writes five titles. It does not run the whole pipeline.

## The menu: `/podcast`

Type **`/podcast`** on its own to see every command on one screen, with a status line for your show (set up or not, last episode, what's next). Add a word to start one directly:

```
/podcast
```

```
/podcast new the history of tea in Iran
```

```
/podcast trailer
```

Command words: `new`, `setup`, `research`, `outline`, `script`, `review`, `interview`, `release`, `trailer`, `social`, `export`, `repurpose`, `clips`, `retro`, `season`, `blog`, `ad`, `pitch`, `video`, `audio`, `voice`, `sync`. Each one hands off to the matching skill below. Persian works too (`/podcast تحقیق ...`). If you installed the plugin and `/podcast` clashes with another plugin, use `/podcast-writer:podcast`.

## At a glance

| Skill | What it does | Main output | Agents |
|---|---|---|---|
| `podcast` | Menu of every command; routes `/podcast <word>` | (chat reply) | none |
| `podcast-writer` | Full episode, start to finish | `00`–`07` files, `episode.html` | all |
| `podcast-bible` | Create or edit the Show Bible | `show-bible.md`, `show-profile/` | show-analyst |
| `podcast-research` | Research only (stage 1) | `01-research.md` | researcher |
| `podcast-outline` | Outline only (stage 2) + approval | `02-outline.md` | architect |
| `podcast-script` | Script + edit (stages 3 and 4) | `03-script.md`, `04-edit-report.md` | scriptwriter, editor |
| `podcast-review` | Critique your own script | `review-report.md` | editor |
| `podcast-interview-prep` | Guest research + question bank | `guest-dossier.md`, `03-script.md` | guest-researcher, scriptwriter |
| `podcast-release` | Release package | `05-release.md` | release-writer |
| `podcast-trailer` | Trailer and teaser | `06-trailer.md` | trailer-writer |
| `podcast-social` | Social pack | `07-social.md` | social-writer |
| `podcast-repurpose` | Recorded episode to show notes, quotes, posts | `transcript.md`, `05-release.md`, `07-social.md` | repurposer |
| `podcast-clips` | Pick clip moments with exact times | `clips.md` | repurposer |
| `podcast-season` | Plan a season | `seasons/<slug>/season-plan.md` | (skill itself; researcher on request) |
| `podcast-ad-read` | Sponsor ad copy | `10-ad-read.md` | ad-writer |
| `podcast-guest-pitch` | Guest invitation + follow-up | `guest-pitch.md` | guest-researcher (if no dossier) |
| `podcast-blog` | Episode to blog article | `09-blog.md` | (skill itself) |
| `podcast-retro` | Learn from your final edits | `retro-report.md`, Show Bible updates | (skill itself) |
| `podcast-video` | Video plan, optional render | `08-video-plan.json` | video-producer |
| `podcast-audio` | Transcribe and clean audio (optional) | transcript, cleaned audio | (extension scripts) |
| `podcast-voice` | TTS voice for trailer/teaser (optional) | audio file | (extension script) |
| `podcast-sync` | Send deliverables to Notion / Google Docs (optional) | pages in your workspace | (your connectors) |
| `podcast-export` | Word, PDF and the visual page | `exports/*.docx`, `exports/*.pdf`, `episode.html` | (scripts) |

Episode files live in `episodes/<YYYY-MM-DD>-<slug>/` in your project. The exact agent list for a skill can change between versions; each `SKILL.md` is the final word.

---

## podcast-writer (full episode)

The orchestrator. Builds the brief, then runs research, outline (you approve it), script, edit, and the packaging writers in parallel. Ends with the visual page and, once you approve, Word/PDF.

- "Write a 30-minute interview episode with Dr. Sara Ahmadi about sleep science. Use the web plus my notes in notes/sleep.md."
- «یه اپیزود ۲۰ دقیقه‌ای تک‌نفره درباره‌ی تاریخ چای در ایران بنویس، با تریلر و پست‌های اینستاگرام.»

**Outputs:** `00-brief.md` to `07-social.md`, `README.md` in the episode folder, `episode.html`.
**Agents:** researcher, architect, scriptwriter, editor, release-writer, trailer-writer, social-writer.

## podcast-bible

Onboarding and re-onboarding. Learns an existing show from its material, walks a new show through guided questions, or does a four-question quick start. Also edits one field, the visual identity (brand colors, fonts, logo, caption style) and the benchmarks.

- "Set up my show. It's an existing podcast; here's the RSS feed."
- "Change our sign-off and add LinkedIn to the platforms."
- «شو بایبل رو از اول بساز، برنامه‌مون جدیده.»

**Outputs:** `show-bible.md`, `show-profile/voice.md`, `research.md`, `episodes.md`.
**Agents:** show-analyst (existing shows only).

## podcast-research

Stage 1 only. A sourced dossier: key facts with confidence levels, stories, quotes, angles and open questions.

- "Research the history of the shipping container for an episode. Web only."
- «برای این موضوع تحقیق کن، فقط از فایل‌های پوشه‌ی notes استفاده کن.»

**Outputs:** `01-research.md`. **Agent:** researcher.

## podcast-outline

Stage 2 only. Angle, two hook options, segments with timings, transitions and CTA placement. Ends at Gate B: you approve or ask for changes.

- "Outline this episode as a 25-minute narrative."
- «ساختار اپیزود رو بچین، ولی هوک رو از یه داستان شروع کن.»

**Outputs:** `02-outline.md`, the outline section of `episode.html`. **Agent:** architect.

## podcast-script

Stages 3 and 4. The scriptwriter writes for the ear, then the editor fact-checks, fixes flow and times every segment. Also rewrites one segment.

- "Write the script from the approved outline."
- "Rewrite the cold open, punchier."
- «اینتروش رو دوباره بنویس، خودمونی‌تر.»

**Outputs:** `03-script.md`, `04-edit-report.md`. **Agents:** scriptwriter, editor.

## podcast-review

For a script **you** wrote. Checks claims against sources, spoken flow, timing against your target length, and fit with the show's voice. It does not rewrite your script unless you ask; an optional revised copy goes to `03-script.reviewed.md`.

- "Review my script in drafts/ep12.md. Target is 18 minutes."
- «اسکریپتی که خودم نوشتم رو نقد کن و ادعاهاش رو چک کن.»

**Outputs:** `review-report.md`. **Agent:** editor.

## podcast-interview-prep

For a booked guest. Researches the guest (verified bio, past interviews, positions, topics to avoid) and writes a run-of-show with a question bank and follow-ups. Never writes the guest's answers.

- "I have Maya Chen on next week to talk about urban heat. Prep me."
- «برای مصاحبه با مهمونم سؤال آماده کن؛ اسمش و لینک‌هاش این‌هاست.»

**Outputs:** `guest-dossier.md`, `03-script.md` (run-of-show). **Agents:** guest-researcher, scriptwriter.

## podcast-release

Release package only: title options, short and full description, show notes, estimated chapters, release announcement, optional YouTube metadata, SEO keywords and guest promo kit.

- "Just five title options for this episode."
- «شونوت و توضیح کوتاه اپیزود رو بنویس.»

**Outputs:** `05-release.md`. **Agent:** release-writer.

## podcast-trailer

Trailer (30–60 s), teaser (10–15 s), alternative hooks, and a show trailer for a launch, with music, SFX and clip cues.

- "Write a trailer and a teaser for stories."
- «یه تریلر برای کل برنامه بنویس، برای لانچ.»

**Outputs:** `06-trailer.md`. **Agent:** trailer-writer.

## podcast-social

Audiogram quotes, Reels/Shorts/TikTok scripts, platform posts, carousels, newsletter copy and a release-week schedule. Every post is checked against the platform's character limit.

- "One LinkedIn post and two X posts."
- «یه کپشن اینستاگرام و یه پست تلگرام بنویس.»

**Outputs:** `07-social.md`. **Agent:** social-writer.

## podcast-repurpose

For an episode you already recorded. Give it a transcript, SRT or VTT file. It normalizes the transcript with timecodes, then writes show notes with **real** chapters (from the timecodes, not estimates), quotes with their times, and posts.

- "Here's the SRT of last week's episode. Make show notes and chapters."
- «فایل زیرنویس اپیزود ضبط‌شده رو بهت دادم؛ فصل‌بندی واقعی و پست‌ها رو دربیار.»

**Outputs:** `transcript.md`, `05-release.md`, `07-social.md`. **Agent:** repurposer.

## podcast-clips

Picks clip moments from a transcript with exact start and end times and a reason for each. Shows you the list for approval before anything else uses it.

- "Find five 30–60 second clips for Shorts."
- «سه تا لحظه‌ی خوب برای ریلز پیدا کن با زمان دقیق شروع و پایان.»

**Outputs:** `clips.md`. **Agent:** repurposer.

## podcast-season

Plans a season: episode list, arcs, guests to book, and a release calendar.

- "Plan a 10-episode season on the history of money."
- «یه فصل ۸ اپیزودی برنامه‌ریزی کن با تقویم انتشار.»

**Outputs:** `seasons/<slug>/season-plan.md`. **Agents:** none by default (the skill plans it itself); researcher only when you ask for research.

## podcast-ad-read

Sponsor ad copy: host-read scripts in several lengths, in the show's voice, with the sponsor's required claims kept exact.

- "A 60-second host-read ad for Acme Notebooks, mid-roll."
- «یه متن تبلیغ ۳۰ ثانیه‌ای برای اسپانسر بنویس، با لحن خود برنامه.»

**Outputs:** `10-ad-read.md`. **Agent:** ad-writer.

## podcast-guest-pitch

A guest invitation email or DM and a follow-up. It drafts; you send.

- "Draft an invitation email to Dr. Lee and a short follow-up."
- «یه پیام دعوت برای مهمون بنویس که توی اینستاگرام بفرستم.»

**Outputs:** `guest-pitch.md`. **Agent:** guest-researcher, only when there is no guest dossier yet.

## podcast-blog

Turns an episode into a blog article, written for reading rather than listening, with the episode's sources.

- "Turn this episode into a 1,200-word blog post."
- «این اپیزود رو به یه مقاله‌ی وبلاگ تبدیل کن.»

**Outputs:** `09-blog.md`.

## podcast-retro

After an episode is out. Compares your final edits with what the plugin wrote, and proposes updates to the Show Bible, `show-profile/voice.md`, the benchmarks and the skills' common-mistakes lists. You approve each change.

- "I edited the script before recording. Here's the final version; learn from it."
- «نسخه‌ی نهایی که ضبط کردم اینه؛ ببین چی رو عوض کردم و یاد بگیر.»

**Outputs:** `retro-report.md`, approved updates. **Agents:** none (the skill compares the files itself).

## podcast-video

Layer 1 (always): a video plan with audiograms, vertical clips, trailer video, title and quote cards, timed captions and your brand. Layer 2 (optional): renders the plan with Kinetograph if it is installed, after checks.

- "Plan the videos for this episode."
- «برای این اپیزود ویدیوی عمودی بساز.»

**Outputs:** `08-video-plan.json`, `08-video-plan.md`, rendered videos if Kinetograph is installed. **Agent:** video-producer. See [EXTENSIONS.md](EXTENSIONS.md).

## podcast-audio (optional)

Transcribes a recording with Whisper and cleans the audio with ffmpeg, using the audio extension's scripts. Needs those tools installed.

- "Transcribe episode-12.wav."
- «صدای این فایل رو تمیز کن و متنش رو دربیار.»

**Outputs:** a transcript (then `podcast-repurpose` can use it), a cleaned audio file.

## podcast-voice (optional)

A text-to-speech voice for the trailer or teaser, through the TTS extension. **The trailer text is sent to the TTS provider you configure.**

- "Make a TTS version of the teaser."
- «تیزر رو با صدای TTS بساز.»

**Outputs:** an audio file next to `06-trailer.md`.

## podcast-sync (optional)

Sends deliverables to Notion or Google Docs through connectors you have already set up in Claude. It asks before sending.

- "Put the show notes in our Notion episodes database."
- «اسکریپت رو بفرست توی گوگل داکس.»

**Outputs:** pages or documents in your own workspace.

## podcast-export

Word and PDF of the script, research, release package or the whole episode (right-to-left Persian, Vazirmatn and Inter, cover page, page numbers), and the visual page `episode.html`. Works for any episode folder.

- "Give me the script as Word and PDF."
- "Rebuild the episode page."
- «پی‌دی‌اف اسکریپت رو بده.»

**Outputs:** `exports/<name>.docx`, `exports/<name>.pdf`, `episode.html`. Needs Python 3; PDF also needs Chrome, Edge or Chromium.
