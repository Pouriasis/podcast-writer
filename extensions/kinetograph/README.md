# Kinetograph extension (optional video rendering)

[Kinetograph](https://github.com/0xS4N4TG/kinetograph) is a third-party, Apache-2.0, **beta** video engine "made for agents": you write a video as TSX (Remotion's API) or as a plain HTML page, and it renders MP4 without a browser. podcast-writer does **not** bundle, copy or modify Kinetograph or its agent skills. You install it yourself; the `podcast-video` skill only detects it and drives it with your approval.

Without Kinetograph everything still works: `08-video-plan.json` is a complete plan you can build by hand in CapCut, Canva or any editor (see `skills/podcast-video/references/video-plan.md`).

## What we verified (2026-12-15, from the project README on GitHub)
- License Apache-2.0; version 0.4.0, beta ("APIs can change between versions").
- Requires **Node.js 22 or newer**. Prebuilt for macOS Apple Silicon, Linux x64, Windows x64.
- Commands, verbatim from its README:
  ```
  npm install kinetograph
  npx kinetograph doctor
  npx kinetograph skills update     # agent skills for Claude Code, Codex and Cursor, user-wide
  npx kinetograph init              # TSX, Remotion-style
  npx kinetograph init --html       # or an HTML / HyperFrames page
  npm install
  npx kinetograph render src/index.tsx      # writes out/renders/Main.mp4
  npx kinetograph render html/index.html    # for an HTML project
  ```
- Project layout after `init`: `src/` (or `html/`), `public/` for images, fonts, audio and video, `out/` for renders.

**Not verified:** a `--version` flag (not in its README; we detect with `npx --no-install kinetograph doctor` instead), output resolution/fps options, caption features, and anything about right-to-left text or Arabic-script shaping. Nothing here was rendered by us; treat render behavior as untested until you run the Persian test below.

## Setup
1. Install Node.js 22+ (`node --version`).
2. In a folder for your show's videos (not inside the plugin): `npm install kinetograph`, then `npx kinetograph doctor`.
3. Optional: `npx kinetograph skills update` installs Kinetograph's own agent skills user-wide so Claude knows its API. This writes to your user skills folder; it is your choice.
4. `npx kinetograph init` (or `init --html`), then `npm install`.

The `podcast-video` skill asks before running any of these.

## Mapping the plan to Kinetograph

| Plan field | Kinetograph |
|---|---|
| one `videos[]` entry | one composition (TSX) or one HTML page |
| `aspect` | composition width × height: 9:16 → 1080×1920, 1:1 → 1080×1080, 4:5 → 1080×1350, 16:9 → 1920×1080 |
| `duration_s` | duration in frames = `duration_s × fps` (30 fps is a safe default); stills: render one frame or a 1 s clip |
| `audio.file` + `start`/`end` | cut the file first (ffmpeg `-ss START -to END`) into `public/<id>.wav`, then reference it as the composition's audio |
| `captions.lines[]` | timed text layers; `start`/`end` seconds × fps = frame ranges; `words[]` for active-word highlight |
| `on_screen_text[]` | static or timed text layers at `position` inside the safe area |
| `brand.fonts` | copy `skills/podcast-writer/assets/fonts/*.ttf` into `public/` and load them with `@font-face` |
| `brand.colors`, `logo`, `caption_style` | styles; logo image in `public/` |
| `brand.direction: rtl` | `dir="rtl"` on Persian text containers, `unicode-bidi: plaintext` for mixed lines |

Ask Claude (with Kinetograph's skills installed) to "build the composition for `clip-01` from 08-video-plan.json"; the plan is the spec.

## Persian (RTL) test procedure — do this first
Kinetograph's README says nothing about right-to-left text or Arabic-script shaping, so assume nothing.
1. Make one 1080×1080 title card: background brand color, Vazirmatn 800, the text `پادکست فارسی، اپیزود ۱۲ — می‌خواهیم بدانیم «چرا؟»` (joined letters, ZWNJ in می‌خواهیم, Persian digits, guillemets, a dash, a question mark).
2. Render it in TSX mode. Open the frame and check: letters joined (not isolated forms), words in right-to-left order, half-space kept, `؟` and `«»` on the correct side, digits correct.
3. If anything is wrong, repeat in HTML mode (`init --html`) with `<html dir="rtl" lang="fa">` and the font loaded via `@font-face`.
4. If both fail: do not render Persian captions with Kinetograph. Use it for audio/waveform and non-text visuals only, or make the videos by hand from the plan. Report the result honestly (and consider opening an issue upstream).
Record the result and the Kinetograph version in the episode's `08-video-plan.md` notes.

## Common mistakes
- Running `npx kinetograph …` without `--no-install` to "check" it: npx may download the package. Detection must not install.
- Fonts referenced by name but not copied into `public/`: the render silently falls back to another font (Persian then breaks).
- Text placed in the bottom 250 px of a 9:16 video: hidden by platform UI.
- Rendering all videos before checking one: render one, check frames, overflow and loudness (~-14 LUFS), get approval, then batch.
- Using estimated caption timings for burned-in captions: get real times from a transcript first.
