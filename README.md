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

## Numbers (version 0.3.0)

| | |
| --- | --- |
| Misspellings the font knows | 408,980 (0.2.0: 16,225). 1,333 curated by Laal; 38,357 that people really typed and others fixed (Persian Wikipedia's edit history, FAspell); 1,288 missing half-spaces; 9,673 same-sound, آ/ا, ع/ا, hamza, «خوا» and ة mistakes; 358,329 typing slips and rarer same-sound swaps in common words. Sources and licences: `data/SOURCES.md` |
| Correct words it never marks | Laal's 26,025 Dari words, names and places, plus 805,713 words and names from open lexicons and Persian Wikipedia's titles, plus Lilak's Hunspell dictionary: a generated mistake that any of them knows is thrown away |
| Text counted | 25 million words of Persian Wikipedia, plus Vajeyab's 11,726 Dari word counts |
| Web font | Laal Lite (recommended): 349 KB, the first 60,000 (curated, observed, half-space and same-sound mistakes first). Laal: 1.7 MB (woff2), all 408,980 |
| Speed | Chrome lays out a page of 5,000 words in about 0.3 s with Laal and 0.06 s with Laal Lite (0.2.0: 0.39 s); after that each word is cached |

## Use it

**Laal Lite is the one to use.** It knows the 60,000 mistakes that matter most (Laal's curated list, mistakes
people really typed, missing half-spaces and same-sound letters come first) in 349 KB, a fifth of the size, and lays
out a page five times faster. The full **Laal** knows all 408,980, mostly extra typing slips in less common words,
in 1.7 MB: pick it when size does not matter.

| | Laal Lite (recommended) | Laal (full) |
| --- | --- | --- |
| Files | `fonts/LaalLite-Regular.woff2`, `.ttf` | `fonts/Laal-Regular.woff2`, `.ttf` |
| Font family | *Laal Lite* | *Laal* |
| Misspellings | 60,000 | 408,980 |
| Web font (woff2) | 349 KB | 1.7 MB |
| Rules for `js/laal.js` | `docs/rules-lite.json` (1.8 MB) | `docs/rules.json` (13 MB) |

The files are also attached to each [release](https://github.com/Laal-Community/laal-font/releases).

**On a computer:** install `fonts/LaalLite-Regular.ttf` (or `fonts/Laal-Regular.ttf`) and pick *Laal Lite* (or
*Laal*). The app must support OpenType contextual rules (`calt`); for the red and blue colour it must also support
colour fonts (COLR). Chrome, Firefox and Safari do. Without colour support the line takes the text colour.

**On a web page,** load it from jsDelivr (no files to host):

```css
@font-face {
  font-family: Laal;
  src: url("https://cdn.jsdelivr.net/gh/Laal-Community/laal-font@0.3.0/fonts/LaalLite-Regular.woff2") format("woff2");
}
textarea { font-family: Laal; line-height: 2.4; }
```

`@0.3.0` pins the version; `@latest` follows the newest release. The [site](https://laal-community.github.io/laal-font/#use) has a step-by-step guide.

For every mistake, point `src` at `Laal-Regular.woff2` instead.

In a text box, Chrome can keep an old line after an edit. This makes it lay the text out again:

```js
let flip = false;
box.addEventListener("input", () => {
  flip = !flip;
  box.style.fontFeatureSettings = flip ? '"calt" 1' : '"calt" 1, "kern" 1';
});
```

**To correct text,** `js/laal.js` applies the same rules: `fix(text, rules)` with `docs/rules-lite.json`
(the rules of Laal Lite) or `docs/rules.json` (all of them). The [demo page](https://laal-community.github.io/laal-font/)
uses Laal Lite; add `?full` to its address for the full font.

## Honest limits

- No line does not mean correct: the font only knows the mistakes in its list.
- It can mark a correct word, mostly rare words and names. Add those to `data/allow.txt` and rebuild.
- Persian Wikipedia is mostly Iranian Persian; Laal's Dari datasets keep Dari words, names and places unmarked.
  Because Dari text often joins «می» (میشود), the joined forms found in those datasets are not marked; a loose
  «می روم» still is.
- The typing-slip rules are generated: no person has read all 408,980. Each one was checked against the word
  lists in `data/SOURCES.md` and a random 200 are checked on every test run, but a rare correct word that no list
  knows can still be marked. Add it to `data/allow.txt`.
- Words with a mark under them lose kerning. Only the Regular weight exists.
- The line sits under the deepest descender: give the text a line height of about 2.4.

## How it works

A font can swap a glyph for another depending on its neighbours; that is how Persian letters join. Laal adds a
twin of every letter with a line under it. Its `calt` rules first give the first and last letter of every word an
invisible marker, then look the word up among rules keyed by its first letter (a word in the list matches only as
a whole word, thanks to the markers), put the line under its first letter and let the line run on to the end of
the word, and finally take the markers off again before positioning. The list comes from word counts: a variant of a
common word that the corpus almost never writes is taken as a misspelling. Each word is shaped with HarfBuzz on
the base font, so the rules match exactly the glyphs the font produces.

## Build

`./build.sh` rebuilds both fonts from `base/` and `rules/words.tsv` with the pinned tools in `requirements.txt`
and runs the tests (`./build.sh --rules` also remakes the rules from the datasets). Step by step:

```sh
pip install -r requirements.txt
python data/laal_datasets.py    # Laal Community's datasets -> data/laal-*.{tsv,txt}
python data/ext_datasets.py     # open Persian error lists and lexicons -> data/ext-*, build/ext/lilak
python rules/make.py            # rules/words.tsv (add a number to keep only that many)
python build_font.py            # fonts/Laal-Regular.ttf and .woff2 (about 2 minutes)
python build_font.py --lite 60000   # fonts/LaalLite-Regular.ttf and .woff2
python rules/export.py          # docs/rules.json for js/laal.js
python rules/export.py --lite 60000   # docs/rules-lite.json, the rules of Laal Lite
python test/test_rules.py && python test/test_sample.py && node js/fix_cases.mjs
node test/browser_check.mjs     # optional, needs playwright: loads the fonts in Chromium and times them
```

`test/test_sample.py` checks that 200 random common correct words get no line and 200 random new misspellings
do, scans 86,927 correct words for any line, and writes `docs/sample.html` to look at by eye.

`data/count.py` remakes the word counts from a Wikipedia dump.

## Google Fonts

Laal is being prepared for [Google Fonts](https://fonts.google.com). The edition to submit is **Laal Lite**
(`fonts/LaalLite-Regular.ttf`): Google Fonts serves every font to millions of pages through its API, and Lite is a
fifth of the size (349 KB as woff2, against 1.7 MB) and lays out text five times faster.

What is in place: OFL with no Reserved Font Name and Vazirmatn's copyright kept (`OFL.txt`), `AUTHORS.txt`,
`CONTRIBUTORS.txt`, `documentation/DESCRIPTION.en_us.html` and `documentation/article/`, a one-command build
(`build.sh`) with pinned tools, and a note on what the sources are (`sources/README.md`). Check the fonts with
[Fontspector](https://github.com/fonttools/fontspector) or `fontbakery check-googlefonts`.

What still needs a decision: the remaining check failures come from Vazirmatn itself (Latin combining marks, the
dotted circle, tabular figure widths); Laal is built from a binary font, not UFO sources; and the rules compiled
into the font must all be under the OFL (see `THIRD_PARTY.md`).

## Licence

Code (build scripts, rules scripts, JavaScript, tests, demo page): **MIT**, see `LICENSE`.
Font files: **SIL Open Font License 1.1** (`OFL.txt`), because the letters come from
[Vazirmatn](https://github.com/rastikerdar/vazirmatn) by Saber Rastikerdar. Word counts: CC BY-SA 4.0 from
Persian Wikipedia. Word lists from Laal Community's own datasets, used by Laal Community in its own font.
Details in `THIRD_PARTY.md`.

Inspired by [Ghalatyab](https://github.com/mallahyari/ghalatyab) and [Geist Proof](https://geist-proof.sam.ink/);
Laal's code was written from scratch.
