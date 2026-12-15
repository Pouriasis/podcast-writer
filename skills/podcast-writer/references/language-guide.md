# Language Guide

Settings: `fa` (Persian only), `en` (English only), `bilingual` (see below).

## English (`en`)

- Contractions are good ("it's", "we'll"). They sound natural aloud.
- Prefer Anglo-Saxon verbs to Latinate nouns ("we found out", not "the determination was made").
- Spell out numbers and abbreviations the way they should be read when ambiguous: "twenty twenty-six", "N-A-S-A" vs "NASA".
- Titles: sentence case unless the Show Bible says otherwise.

## Persian (`fa`)

### Register
- **Scripts (spoken):** use natural, polished spoken Persian (محاوره‌ی معیار), unless the Show Bible asks for formal (رسمی). Example: «امروز می‌خوایم درباره‌ی … حرف بزنیم» rather than «امروز قصد داریم در خصوص … صحبت کنیم».
- **Written deliverables** (show notes, descriptions, captions): standard written Persian, friendly but not slangy. Social posts can be more casual if the bible's tone allows.
- Avoid heavy Arabic-origin formal phrases in scripts (به منظورِ، در راستایِ، مذکور، فلذا). They sound stiff when spoken.

### Orthography
- Use **half-space (ZWNJ, U+200C)** correctly: «می‌خواهیم»، «کتاب‌ها»، «خانه‌ای»، «نمی‌دانم»، «بزرگ‌تر».
- Use Persian characters: «ی» (U+06CC) not Arabic «ي», «ک» (U+06A9) not Arabic «ك».
- Persian punctuation: «،» «؛» «؟» and guillemets « » for quotes.
- Numbers: Persian digits (۱۲۳) in written deliverables unless the bible says otherwise; in scripts, write numbers **as they should be spoken** when it helps the host (e.g. «حدود سی درصد»).
- Dates: use the calendar the bible specifies (Solar Hijri / Gregorian). If unspecified, use Solar Hijri for Persian audiences and add Gregorian in parentheses when it matters.

### Loanwords and technical terms
- Keep widely used loanwords that listeners actually say (پادکست، اینستاگرام، استارتاپ).
- For technical terms, say the Persian equivalent once with the English term in parentheses in written content; in scripts, use whichever the audience says aloud and stay consistent.

### Hashtags
- Persian hashtags use underscores for spaces: #پادکست_فارسی. Mix Persian and English hashtags only when the audience is mixed.

## Bilingual (`bilingual`)

Ask (or read from the bible) which of these modes applies:

1. **Parallel**: every deliverable in both languages, as separate sections (`## فارسی` / `## English`). Not a literal translation: adapt idioms, examples and jokes to each audience.
2. **Primary + secondary**: script in the primary language; release notes and social posts in both.
3. **Code-switching show**: hosts mix languages naturally. Script in the primary language with marked English phrases where hosts would actually switch. Keep it natural, not forced.

Default if unspecified: **primary + secondary**, with the primary language being the language the user wrote the request in.

## RTL in Markdown files
- Put Persian and English in separate paragraphs or sections when possible; mixed-direction lines render poorly.
- Keep speaker labels in the script's language (مجری: / HOST:).
