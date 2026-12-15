# Deliverables Catalog

The user can request any subset. Default: everything marked **core**, plus optional items that fit the platforms listed in the Show Bible.

## `01-research.md` — researcher
Core. Key facts with sources, angles, story material, quotes, counterpoints, uncertainties.

## `02-outline.md` — architect
Core. Angle, hook, segment-by-segment structure with timings, transitions, CTA placement.

## `03-script.md` — scriptwriter, revised by editor
Core. Full script (solo, narrative), semi-script with talking points (co-host), or run-of-show with question bank (interview, panel).

## `04-edit-report.md` — editor
Core. Fact-check table, changes made, timing estimate, remaining issues.

## When an optional item is included
An optional item is written when the brief asks for it, **or** when its trigger below is true. Otherwise skip it and list it under "Skipped" in your reply so the user can ask for it.

## `05-release.md` — release-writer (release package)
- **core** Title options (5): mix of curiosity, benefit and keyword-led
- **core** Short description (≤ 160 characters; for podcast apps' previews)
- **core** Full episode description / show notes (summary, key takeaways, guest bio and links, resources mentioned, credits)
- **core** Chapters/timestamps (estimated from script; marked "estimated — adjust after editing audio")
- **core** Release announcement (newsletter/website blurb, 80–150 words)
- optional YouTube title, description and tags. *Trigger:* the bible lists YouTube.
- optional SEO keywords (5–10). *Trigger:* YouTube or a website in the bible.
- optional Guest promo kit: a ready-to-send message and post text for the guest to share. *Trigger:* the episode has a guest.
- optional Transcript notice and accessibility line. *Trigger:* the bible says transcripts are published.

**File layout** (headings in this order, English as written):
`## Titles` → `## Short description` → `## Show notes` (summary, "In this episode", guest, resources, credits, follow) → `## Chapters` → `## Release announcement` → `## YouTube` → `## SEO keywords` → `## Guest promo kit` → `## Notes for the producer`. Leave out headings of skipped optional items.

## `06-trailer.md` — trailer-writer
- **core** Episode trailer (30–60 s) with music and SFX cues
- **core** Teaser (10–15 s) for stories/pre-roll
- **core** Two alternative hooks (first 5 seconds only) for A/B testing
- optional Show trailer (60–90 s). *Trigger:* the show's first published episode (see `formats.md`, Trailers).

## `07-social.md` — social-writer
- **core** Audiogram quotes (3–5 quotable lines with timecode placeholders)
- **core** Short-form video scripts (2–3 clips of 30–60 s for Reels/Shorts/TikTok): hook in the first 2 s, on-screen text, caption
- **core** Posts per platform listed in the Show Bible (default: Instagram, X/Twitter, LinkedIn, Telegram)
- **core** Release-week schedule (day by day). Relative days ("release day, day +1…") when the date is unknown.
- optional Instagram carousel (5–8 slides: text per slide). *Trigger:* Instagram in the bible.
- optional X/Twitter thread (5–8 posts). *Trigger:* X in the bible.
- optional Story sequence (3–5 frames with polls/questions). *Trigger:* Instagram in the bible.
- optional Newsletter section. *Trigger:* a newsletter in the bible.
- optional Community question/poll. *Trigger:* the bible has an episode question segment, or YouTube/Telegram.

## Counting

Count with `scripts/textstats.py chars <file>` (it reads every fenced post) or `--text "…"`. The rules:
- **Characters** = Unicode code points, with spaces, half-spaces (ZWNJ) and emoji.
- **X** uses its own weighting: Persian, Arabic and Latin letters 1, emoji 2, every link or `[LINK]` 23.
- Write the count under each piece: `*count: 256/280 (X weighted) · 2 hashtags*`.

## Platform rules

| Platform | Limit | Notes |
|---|---|---|
| X/Twitter | 280 per post (weighted) | Hook first; **1–2 hashtags max** |
| Instagram caption | 2,200 total; **125 before "more"** | Front-load the hook; 3–8 hashtags at the end; links aren't clickable: write "link in bio", no `[LINK]` |
| Instagram carousel slide | about 120 characters | One idea per slide; last slide = CTA |
| LinkedIn | 3,000 characters; aim for 150–300 words | First two lines decide the click; 3–5 hashtags |
| Telegram | 4,096 characters; aim for 50–200 words | Emoji headers OK; link at the end |
| Threads / Bluesky | 500 / 300 characters | Conversational; 1 hashtag |
| YouTube title | 100 characters; aim for under 60 | Keyword early |
| YouTube description | 5,000 characters; first 2 lines visible | Chapters: **Latin digits, first one `0:00`**, at least 3, each 10 s or longer |
| YouTube Shorts title | 100 characters | |
| YouTube Community post | about 1,000 characters shown | Polls: up to 5 options |
| TikTok caption | 2,200 characters; aim for under 150 | 3–5 hashtags |
| Reels/Shorts/TikTok video | 15–60 s | Hook in 1–2 s, captions burned in, one idea per clip |

**Hashtags:** the platform rule beats the bible's "always" set. Where the platform allows fewer than the set, keep the show's own hashtag first.

**Calls to action:** one CTA per post. The bible's episode question («سؤال اپیزود») is that CTA in posts made for replies (polls, stories, community posts, Telegram); in the other posts the CTA is "listen".
