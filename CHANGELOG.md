# Changelog

## 1.000 (unreleased, branch google-fonts-ready)

Getting ready for Google Fonts. The rules and the drawings are the same as 0.3.0.

- Version 1.000: Google Fonts asks for "Version X.Y" with X.Y at least 1.000.
- Name table: the licence description is now the exact OFL text Google Fonts asks for; a short description
  (name 10) replaces Vazirmatn's; the copyright reads "Copyright 2015 The Vazirmatn Project Authors (…), Copyright
  2026 The Laal Project Authors (…)", the same as the first line of `OFL.txt`.
- `OFL.txt` now matches Google Fonts' template word for word below its first line.
- No nested components: an underlined twin now copies its letter's own components instead of pointing at the
  letter (the outlines are the same, checked glyph by glyph).
- `.notdef` is a visible box instead of blank; a `meta` table says the font is designed for Arabic script.
- New: `build.sh`, pinned `requirements.txt`, `AUTHORS.txt`, `CONTRIBUTORS.txt`, `sources/README.md`,
  `documentation/DESCRIPTION.en_us.html`, `documentation/article/`.

## Demo page (2026-12-31)

- Voice typing on the demo page: speak Persian or Dari and the words are written into the box, where Laal marks the
  mistakes. Speech is recognised in the browser with Telegram's TinyASR (Persian model, Apache 2.0); the audio never
  leaves the device. The model (about 37 MB) downloads on first use and is kept in the browser's cache. The fonts did
  not change.

## 0.3.0 (2026-12-30)

- 408,980 misspellings, up from 16,225 (sources, licences and counts per kind in `data/SOURCES.md`):
  - 36,287 non-word fixes from Persian Wikipedia's edit history (Persian Wikipedia spelling corrections,
    CC BY-SA 4.0) and 2,070 errors from FAspell (CC BY 4.0), via `data/ext_datasets.py`.
  - New kinds of generated mistakes: آ written ا, ع written ا, hamza (ئ as ی or ع), «خوا» as «خا», final ة, silent
    ه joined to «ها»/«ای»/«ام», a letter typed twice, wrong dots, neighbouring keys; typing slips now for words
    seen 100 times or more (was 2,000).
- No false positives by construction: a generated form is dropped when Laal's Dari lists, Lilak (lexicon and
  Hunspell), hazm, PerDT, Persian Wikipedia's titles, the Wikipedia corrections dataset or a merged Persian lexicon
  knows it as a word or name (`data/ext-valid.txt.gz`, `data/allow-lexicon.txt`). This also removed 2,528 of the
  0.2.0 rules, such as «تفل» and «صفیر», which are words.
- New rule layout in the font: words are matched by rules keyed by their first letter, with invisible start and
  end markers instead of context rules. The font is about 4 times smaller per word and faster: 0.3 s to lay out
  5,000 words in Chrome with all 408,980 rules, against 0.39 s for 0.2.0 with 16,225. Builds in about 2 minutes.
- Laal Lite (`fonts/LaalLite-Regular.*`, family "Laal Lite"): the first 60,000 rules in 349 KB. It is now the
  recommended font; the full Laal stays available. The demo page uses Laal Lite and `docs/rules-lite.json`
  (1.8 MB instead of the 13 MB `docs/rules.json`); `?full` switches it to the full font.
- Fixed: a loose «ها» was marked at the start of a word that begins with «ها» (کتاب هابر).
- Tests: `test/test_sample.py` (200 correct words unmarked, 200 new misspellings marked, a scan of 86,927 correct
  words; writes `docs/sample.html`) and `test/browser_check.mjs` (loads the fonts in Chromium and times them).

## 0.2.0 (2026-12-30)

- Laal Community's datasets now feed the font (`data/laal_datasets.py`):
  - 1,333 curated mistakes from dataset-dari-spelling and the Persian Wikipedia typo list it keeps, including
    mistakes of two or three words (اب و هوا → آب‌وهوا).
  - 26,025 correct words that are never marked: Dari spellings and accepted variants (آغا، آزوقه), Vajeyab's Dari
    words, names, provinces, districts, cities and villages, countries, months, local units, history, proverbs.
  - Vajeyab's Dari word counts, so common Dari words get same-sound and typing-slip rules of their own.
- Fixed: a correct word on the allow list no longer stops rules being made for its misspellings.
- `js/laal.js` corrects mistakes of two or three words.
- 16,225 mistakes in all; web font 263 KB.

## 0.1.0 (2026-12-30)

- First release: 15,000 mistakes from 25 million words of Persian Wikipedia, red line for mistakes and missing
  half-spaces, blue line for Arabic ي and ك, demo page and JavaScript fixer.
