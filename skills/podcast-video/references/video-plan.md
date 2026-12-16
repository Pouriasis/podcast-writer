# Video plan guide (08-video-plan.json)

The plan is tool-agnostic: it says *what* each video is, not *how* a tool draws it. Schema: `video-plan.schema.json` (JSON Schema 2020-12) in this folder.

## Asset types

| type | aspect | duration | audio | from |
|---|---|---|---|---|
| `audiogram` | 1:1 (or 9:16) | 5–30 s | episode cut | audiogram quotes in `07-social.md` |
| `vertical_clip` | 9:16 | 15–60 s | episode cut | short-form scripts in `07-social.md`, `clips.md` |
| `trailer` | 16:9 + 9:16 | 30–60 s | trailer mix | `06-trailer.md` |
| `title_card` | 16:9 / 1:1 | 0 or 3–5 s | none or sting | episode title |
| `chapter_card` | 16:9 | 0 or 2–3 s | none | chapters in `05-release.md` |
| `quote_card` | 1:1 / 4:5 | 0 | none | audiogram quotes |
| `carousel_slide` | 4:5 | 0 | none | carousel in `07-social.md` |

## Caption timing estimates
- Pacing rule from `../../podcast-writer/references/formats.md`: about 140 words/min English (2.3 words/s), 120 words/min Persian (2 words/s).
- One screen = one or two lines; at most ~42 Latin / ~35 Persian characters per line; 1–3 seconds per screen.
- Word timings are spread evenly across the line, with a 0.2 s pause after commas and 0.4 s after full stops.
- Estimated timings get `"timing": "estimated"`. Replace them with real ones from a transcript (`/podcast-writer:podcast-audio` then `/podcast-writer:podcast-repurpose`) before rendering burned-in captions.

## Safe areas
- 9:16 (1080×1920): keep text inside x 90–990, y 250–1670 (platform buttons and captions cover the rest).
- 1:1 (1080×1080) and 4:5 (1080×1350): 60 px margin.
- 16:9 (1920×1080): 96 px margin.

## Making the videos by hand (CapCut, Canva, any editor)
1. Set the canvas to the entry's `aspect`; import brand fonts (Vazirmatn / Inter are in `../../podcast-writer/assets/fonts/`) and colors.
2. Cut the audio from `audio.file` between `audio.start` and `audio.end`. If `timing` is `estimated`, find the exact words by ear first.
3. Use the editor's auto-captions, then correct them to match `captions.lines[].text` word for word. For Persian, check the editor shows right-to-left text with joined letters; if not, put captions in as images exported from Canva or the episode page.
4. Add `on_screen_text` items at their `position`; add the logo.
5. Export: MP4, H.264, AAC, about -14 LUFS for social platforms.
