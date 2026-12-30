# Changelog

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
