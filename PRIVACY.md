# Privacy

**The podcast-writer plugin collects nothing.** It has no analytics, no telemetry, no accounts and no server of its own. The maintainer never sees your shows, scripts or usage.

## What stays on your machine

- Your Show Bible (`show-bible.md`), `show-profile/`, `episodes/` and `seasons/` folders, exports and the episode page. They are ordinary files in your project.
- Everything the hooks and Python scripts do, except the link checker (below).

## What can leave your machine

The plugin runs inside Claude Code (or another agent tool), so your conversation and the files Claude reads are processed by that tool's model provider, under that provider's terms. Beyond that, data leaves your machine only in these cases:

| When | What is sent | To whom |
|---|---|---|
| Web research (researcher, guest-researcher, editor, show-analyst) | Search queries and page requests about your topic or guest | The search and web-fetch services your agent tool uses, and the sites visited |
| Show analysis from an RSS feed | A request for the feed | The feed's host |
| Link check (`check_links.py`) | A request to each URL in the research file | Each of those sites |
| TTS voice (optional, `podcast-voice`) | The trailer or teaser text | The TTS provider you configure |
| Audio transcription (optional, `podcast-audio`) | Your audio, only if you choose a cloud Whisper API | That API's provider. A local Whisper sends nothing. |
| Docs sync (optional, `podcast-sync`) | The deliverables you choose to send | Your own Notion or Google workspace, through your connector |
| Video render (optional, Kinetograph) | Whatever Kinetograph's own settings send | See Kinetograph's documentation |

Research mode `sources` uses only the material you give it and makes no web searches.

Nothing is published, posted, uploaded or emailed on your behalf. Guest pitches and posts are drafts for you to send.

## Your choices

- Use research mode `sources` to keep research offline (apart from the model provider).
- Don't install the optional extensions you don't need.
- Keep API keys in environment variables, never in show or episode files.
- If your show material is confidential, don't put it in public GitHub issues.

## Questions

Open an [issue](https://github.com/Pouriasis/podcast-writer/issues) for general questions. For anything sensitive, use the private reporting described in [SECURITY.md](SECURITY.md).
