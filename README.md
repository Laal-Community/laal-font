# Laal · لعل

**A Persian and Dari font that underlines your spelling mistakes.** No app, no internet, no AI model: the rules
are inside the font. Made by [Laal Community](https://github.com/Laal-Community).

[فارسی](README.fa.md) · [Try it](https://laal-community.github.io/laal-font/)

![Laal underlines mistakes in red and Arabic letters in blue](images/sample.png)

## What it marks

| You type | Line | Correct |
| --- | --- | --- |
| گزاشتم، حاظر | red: a letter that sounds the same | گذاشتم، حاضر |
| میروم، میشود | red: «می» joined with no half-space | می‌روم، می‌شود |
| می روم، کتاب ها، بزرگ ترین | red: a loose «می»، «نمی»، «ها»، «های»، «هایی»، «ترین» | می‌روم، کتاب‌ها، بزرگ‌ترین |
| عونان، ترایخ | red: a typing slip in a common word | عنوان، تاریخ |
| اين، كتاب | blue: Arabic «ي» or «ك» in place of «ی» or «ک» | این، کتاب |

The font only draws. Your text never changes: copy it and you get exactly what you typed.

## Numbers (version 0.2.0)

| | |
| --- | --- |
| Misspellings the font knows | 16,225: 1,333 curated by Laal (Dari spelling dataset and the Persian Wikipedia typo list), 5,099 same-sound, 2,352 same-sound in the rarer direction, 4,841 swapped letters, 2,442 dropped letters, 158 missing half-spaces |
| Correct words it never marks | 26,025 from Laal Community's datasets: Dari spellings and accepted variants, Vajeyab's Dari words, names, provinces, districts, cities and villages, countries, months, local units, history, proverbs |
| Text counted | 25 million words of Persian Wikipedia, plus Vajeyab's 11,726 Dari word counts |
| Web font | 263 KB (woff2) |

## Use it

**On a computer:** install `fonts/Laal-Regular.ttf` and pick *Laal*. The app must support OpenType contextual
rules (`calt`); for the red and blue colour it must also support colour fonts (COLR). Chrome, Firefox and Safari do.
Without colour support the line takes the text colour.

**On a web page:**

```css
@font-face { font-family: Laal; src: url(Laal-Regular.woff2) format("woff2"); }
textarea { font-family: Laal; line-height: 2.4; }
```

In a text box, Chrome can keep an old line after an edit. This makes it lay the text out again:

```js
let flip = false;
box.addEventListener("input", () => {
  flip = !flip;
  box.style.fontFeatureSettings = flip ? '"calt" 1' : '"calt" 1, "kern" 1';
});
```

**To correct text,** `js/laal.js` applies the same rules: `fix(text, rules)` with `docs/rules.json`.

## Honest limits

- No line does not mean correct: the font only knows the mistakes in its list.
- It can mark a correct word, mostly rare words and names. Add those to `data/allow.txt` and rebuild.
- Persian Wikipedia is mostly Iranian Persian; Laal's Dari datasets keep Dari words, names and places unmarked.
  Because Dari text often joins «می» (میشود), the joined forms found in those datasets are not marked; a loose
  «می روم» still is.
- Words with a mark under them lose kerning. Only the Regular weight exists.
- The line sits under the deepest descender: give the text a line height of about 2.4.

## How it works

A font can swap a glyph for another depending on its neighbours; that is how Persian letters join. Laal adds a
twin of every letter with a line under it, and `calt` rules that swap a whole word's letters for their twins when
the word, with no letter before or after it, is in the list. The list comes from word counts: a variant of a
common word that the corpus almost never writes is taken as a misspelling. Each word is shaped with HarfBuzz on
the base font, so the rules match exactly the glyphs the font produces.

## Build

```sh
pip install -r requirements.txt
python data/laal_datasets.py    # Laal Community's datasets -> data/laal-*.{tsv,txt}
python rules/make.py 15000      # rules/words.tsv from data/freq.json.gz and data/allow.txt
python build_font.py            # fonts/Laal-Regular.ttf and .woff2
python rules/export.py          # docs/rules.json for js/laal.js
python test/test_rules.py && node js/fix_cases.mjs
```

`data/count.py` remakes the word counts from a Wikipedia dump.

## Licence

Code (build scripts, rules scripts, JavaScript, tests, demo page): **MIT**, see `LICENSE`.
Font files: **SIL Open Font License 1.1** (`OFL.txt`), because the letters come from
[Vazirmatn](https://github.com/rastikerdar/vazirmatn) by Saber Rastikerdar. Word counts: CC BY-SA 4.0 from
Persian Wikipedia. Word lists from Laal Community's own datasets, used by Laal Community in its own font.
Details in `THIRD_PARTY.md`.

Inspired by [Ghalatyab](https://github.com/mallahyari/ghalatyab) and [Geist Proof](https://geist-proof.sam.ink/);
Laal's code was written from scratch.
