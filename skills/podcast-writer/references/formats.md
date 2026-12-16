# Podcast Formats

Every agent reads this file. It defines how each format is structured and how its script is written.

## Universal principles (all formats)

- **Hook in the first 30 seconds.** Open with a question, a surprising fact, a tension or a moment from the story, not with "welcome to episode 42".
- **Write for the ear, not the eye.** One idea per sentence. Avoid nested clauses, parentheses, long lists and numbers the listener has to hold in memory. Round numbers when precision does not matter ("almost a third", not "32.7%").
- **Signpost.** Tell listeners where they are: "First…", "Here's where it gets strange…", "Before the break…", "So, to sum up…".
- **Repeat the core idea** at the start, middle and end in different words.
- **Pacing:** size every segment with the pacing rule under "Shared conventions" below (one number per language).
- **Name things concretely.** Stories and specific examples beat abstractions.
- **End with a clear takeaway and one call to action** (subscribe, reply, visit, next episode). Never more than two CTAs.

## Shared conventions (every agent follows these)

### Files and replies
- Read only the files your instructions and the context block name. Ignore anything else in the episode folder (test notes, `episode.html`, `exports/`).
- **Headings** of the output templates stay exactly as written in English (`## Key facts`, `## Writer's notes`, `**Verdict:**`), so tools and other agents can find them. Everything under them is in the show's language.
- **Verdict tokens** stay in English: `READY`, `NEEDS REVISION`.
- Reply to the orchestrator **in the user's language**, with what your instructions ask for plus open `[TODO]`s and any judgment call the user should know about.
- **Register:** the Show Bible beats every default in these references. Where the bible is silent, `language-guide.md` applies.

### Pacing and runtime
- **One number per language:** Persian **120** spoken words per minute, English **140**. A show's own rate in `show-profile/voice.md` overrides it.
- **Spoken words only** count: not cues, speaker labels, tags, timing marks or delivery notes. Music, stings and pauses are added on top. Default: about **1 minute** for a 20-minute episode with a theme in and out.
- **Runtime = spoken words ÷ wpm + music.** The ±10% target applies to the **total** runtime, and the hook and outro count.
- **Interviews and panels:** only the host's scripted lines can be counted. The outline gives every segment a **guest time budget** (minutes of answers and follow-ups). Planned runtime = host words ÷ wpm + guest budgets + music, and the ±10% rule applies to that planned total. Outline targets of the form "≈ N words" count host words only.
- **Notes inside a script** (why we ask, expected direction, probes, producer notes) go in bullet lists or `>` lines, never as plain lines under a speaker label, so the counter doesn't read them as speech.
- **Count with the tool** whenever you can run it, so every agent gets the same numbers. It lives in `scripts/textstats.py`, next to this `references/` folder: `python <skill folder>/scripts/textstats.py runtime <episode folder>/03-script.md` (on Windows `py` if `python` opens the Store). `textstats.py chars <file>` counts social posts. Without a shell, estimate and write "estimated".

### Script notation

```
[COLD OPEN]            section header (English, fixed names: COLD OPEN, INTRO, SEGMENT n: <title>,
                       SEGMENT: <recurring segment name>, AD BREAK, RECAP, OUTRO)
سارا: / HOST:          speaker label, in the script's language, real names from the Show Bible
(beat) (laughs)        delivery cues, used sparingly
[SFX: door creak]      sound effect      } cue keywords stay in English so tools can parse them;
[MUSIC: theme up]      music cue         } the description after the colon is in the show's language
[AD BREAK: mid-roll]   sponsor slot
[CLIP: …]              audio from elsewhere (see Trailers below for episode clips)
[VERIFY: claim]        fact the editor must confirm
[TODO: …]              missing info the user must supply
~6:13 (7:35)           end of each segment: segment length, then running total in parentheses;
                       both include music and stings placed in that segment, so the running
                       total estimates the clock of the final audio (and the chapter times)
```

**Digits:** timing marks and timecodes use Latin digits (`~6:13 (7:35)`, `0:00–0:04`) so tools can read them. All other written text follows the bible (Persian digits for a Persian show). Spoken lines write numbers the way the host says them.

### Facts, sources and quotes
- **Reference IDs** from the research dossier: `F#` key facts, `S#` story material, `Q#` quotable lines, `D#` debates. Scripts tag claims with an invisible comment: `<!-- F3 -->`, `<!-- S2 -->`. Never invent an ID.
- **Confidence:** *high* = a fetched page of a reliable source, or two independent sources each read on a fetched page. *medium* = one secondary source, or text seen only in search snippets or abstracts, however many (say so). *low* = weak or conflicting sources.
- **`[VERIFY]` inline** for low-confidence facts, and for exact numbers, dates, names or quotes known only from snippets. Other medium facts (a fetched secondary page, or a general claim seen in several snippets) stay without a tag, in cautious on-air wording, and are listed in the notes for the editor. When fetching is unavailable for a whole run, say so in the research methods note instead of tagging every line.
- **Translated quotes:** a quote that was translated, especially through a chain (Persian → English → Persian), is a paraphrase. On air, say who said it and where, and that it's the gist ("something like…"). Tag it `<!-- Q4 translated, gist -->`. Never use it as a word-for-word quote card on social media.
- **The research dossier beats the outline.** If an outline line claims more than the dossier supports, write what the dossier supports and note the change.
- **Never work around a site's protection** (CAPTCHA, bot wall, login). Use WebSearch and WebFetch only; if a page is blocked, try another copy or edition of the same source, otherwise lower the confidence and say why.

### Who may change what
- After the user approves the outline (Gate B), **no agent restructures it**. The editor may fix sentences, facts, and timing inside segments; structural ideas go under "Suggestions".
- Each agent edits only its own output file, except the editor, who revises `03-script.md` in place.

## Formats

### `solo`
One host speaking directly to the listener.
- **Structure:** cold open hook → theme music → the bible's fixed intro line → main segments (count: see the length guide; each: point, example/story, so-what) → recurring segments → recap → CTA → outro.
- **Script style:** fully scripted, word-for-word, but conversational. Add natural asides and rhetorical questions. Mark places where the host may improvise with `(ad-lib)`.
- **Risk:** monotony. Vary rhythm with stories, questions to the listener and short recaps.

### `co-host`
Two (or three) hosts in conversation.
- **Structure:** cold open banter or hook → intro → segments → a "hot take" or disagreement moment → recap → outro.
- **Script style:** semi-scripted. Script the hook, transitions, key facts and the ending word-for-word; for discussion parts write **talking points per host** plus a few scripted lines so the chemistry stays natural.
- Give hosts distinct roles (from the Show Bible, e.g. the expert and the curious one). Avoid both hosts agreeing on everything; plan at least one friendly disagreement.

### `interview`
Host plus one guest.
- **Never write the guest's answers.** The deliverable is a **run-of-show**:
  1. Scripted cold open (can be a placeholder for a guest highlight clip: `[CLIP: best guest line — choose in edit]`).
  2. Scripted guest introduction (verified bio facts only).
  3. **Question bank** grouped by segment: 1 opener (easy, personal), core questions (ordered to build a story arc), 2–3 "spicy" or deeper questions, 1 rapid-fire or signature segment (if the show has one), 1 closer ("Where can people find you?", "What's one thing…").
  4. For each core question: **why we ask it**, the **expected direction**, and **1–2 follow-up probes**.
  5. Scripted transitions and the scripted outro.
- Mark topics to avoid from the brief clearly at the top.
- Guest facts come only from `guest-dossier.md` (written by the `guest-researcher` agent) or the brief. Missing guest details stay `[TODO]`; they are open items for the user, not blocking issues for the editor.

### `narrative`
Story-driven, documentary or audio-essay style.
- **Structure:** scene-based. Cold open in a moment of tension → set-up → rising complications → turning point → resolution → reflection/meaning → outro. Optional cliffhanger for series.
- **Script style:** fully scripted narration with scene markers, sound design cues and planned tape/interview clips. Use present tense in scenes for immediacy.
- Show, don't tell: sensory detail, characters, dialogue from real sources (quoted only if verified).

### `panel`
Host moderating three or more guests or co-hosts.
- **Structure:** hook → panel introductions (short) → 3–4 discussion rounds, each with a framing question → lightning round → closing thoughts from each panelist → outro.
- **Script style:** moderator script plus **question rounds** with who-answers-first rotation and time boxes. Plan how to bring in quiet panelists and how to cut off tangents.

## Opening order (all formats)

1. **Cold open hook** (under 45 s): the recommended hook option. The other option goes in the outline's notes as a spare; it is not used elsewhere unless the user picks it.
2. **Theme music.**
3. **The bible's fixed intro line**, word for word, then one or two lines of roadmap.

## Trailers and teasers

- Trailers reuse **exact lines from the episode** where possible. Mark each: `[CLIP: episode, <segment>]` for a line cut from the episode audio; `(new VO)` for a line written fresh. A script sentence may be trimmed, but the words that remain must be exactly the host's.
- **The reveal** is the moment the outline marks as the reveal or answer. It never appears in a trailer, teaser or social post. Secondary twists may be teased; flag each one you use.
- **A show trailer** is due only for the show's first published episode (the bible says the show is new and no episodes exist), or when the brief asks for one.
- **Unknown release day or platforms:** write `[TODO: release day]` and "wherever you listen". Name only platforms the bible confirms.

## Length guide

"Segments" here means main segments. The cold open, intro, recurring segments, recap and outro don't count.

| Target | Segments | Notes |
|---|---|---|
| 5–10 min | 1–2 | One idea; daily/news-brief style |
| 15–25 min | 2–3 | Most solo shows |
| 30–45 min | 3–5 | Typical co-host or interview |
| 60+ min | 5–7 | Add a mid-point recap and clear chapter breaks |
