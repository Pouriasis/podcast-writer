# Visual report: `episode.html`

Every episode gets one visual page that grows as the pipeline runs. The Markdown files stay the working source for the agents; the page is what the person looks at, approves and shares.

## Built by `scripts/build_page.py`

The page is generated, not hand-written:

```
python <plugin scripts>/build_page.py <episode-folder> [--out episode.html] [--bible show-bible.md]
```

It reads whichever episode files exist (`00`–`07`, `review-report.md`, `guest-dossier.md`, `exports/`) and the bible's `## Visual identity`, and rebuilds the whole page on each run, so it can run after every stage. The rest of this file is the specification for that script: what the page contains and how it looks. Skills and agents never hand-edit `episode.html`; to change the page, change the episode files (or the script) and rebuild. If the script is missing or fails, say so and deliver the Markdown files; do not improvise a page.

## When to build or update it

| After | Add to the page |
|---|---|
| Onboarding | Show summary card (a separate `show.html` at the project root, same style) |
| Stage 1, research | Hero, key figures, timeline, confidence chart, data charts, angles, myths vs facts, fact table, stories and quotes, sources |
| Stage 2, outline (Gate B) | Outline section with the run-of-show bar, hook options, segment cards, "left out and why". Mark it "awaiting approval". |
| Stage 3–4, script and edit | Script reader (segments, speaker labels, cues styled), runtime vs target, edit report: fact-check table and verdict |
| Stage 5, packaging | Titles with a recommendation, show notes with a Copy button, trailer timing table, social posts per platform with character counts and Copy buttons, release-week schedule |

Rebuild after every stage so the pipeline progress row at the top stays current. Keep one file per episode: `episodes/<slug>/episode.html`.

## Where to show it

1. If the environment can publish artifacts (a `publish_files` or `publish_version` tool is available), publish the page and give the person the link. On later stages, republish to the same artifact so the link stays the same.
2. Otherwise write the file and tell the person its path; it opens in any browser.

Show the page at both checkpoints: Gate B (outline approval) and final delivery.

## Content rules

- Everything on the page comes from the episode files. Never add facts, numbers or quotes that aren't in them.
- Keep confidence labels and `[VERIFY]` items visible next to the claims they qualify.
- Where sources disagree, say so in one line beside the chart, and leave the conflicting number out of the chart.

## Charts: use one when the content has a shape

Add a chart only when it tells something faster than text:

| Content | Chart |
|---|---|
| History, dates, eras | Vertical timeline with era colors and labels (works in RTL and on phones) |
| Numbers over time (imports, users, prices) | Bars or a line with the source under each value |
| Fact confidence | One stacked bar: high / medium |
| Where facts came from | Horizontal bars by source type |
| Episode structure | Run-of-show bar, segment widths proportional to minutes |
| Social posts | Character count against each platform's limit |
| Comparisons (A vs B) | Side-by-side bars or a two-column card |

Rules: one axis per chart; a direct label or legend for every series, so color is never the only cue; a hover tooltip on bars and segments; a data table (`<details>`) for every numeric chart; never a chart for one number (use a large figure instead). Follow a data-visualization skill if one is available.

## Look

- Colors: the Show Bible's `## Visual identity` brand colors when set (plus its logo and fonts); otherwise colors taken from the subject (for example, a history of tea: tea red and porcelain blue).
- One illustration in the first screen, drawn from the subject (inline SVG).
- Fonts, on every page and export: **Vazirmatn** for all Persian text and **Inter** for English text, loaded together from Google Fonts. Use the stack `Inter, Vazirmatn, Tahoma, system-ui, sans-serif`. Inter has no Persian letters, so Persian falls through to Vazirmatn and mixed lines get the right font for each script. Never ship a page in a default system font.
- Persian pages: `<html lang="fa" dir="rtl">`, Persian digits, logical CSS properties (`margin-inline-start`, not `margin-left`).
- Light and dark themes, readable at 360px wide, no horizontal page scroll, tables in their own scroll container.
- Copy buttons beside anything the person will paste somewhere else (show notes, posts, titles).
- Once a deliverable is approved and exported (`export.md`), a download card with Word and PDF buttons next to it.
