# Sources

Laal is not drawn in a font editor. It is built by a script from two inputs, and those inputs are its sources:

| Source | What it is |
| --- | --- |
| `../base/Vazirmatn-Regular.ttf` | The letters: Vazirmatn 33.003 Regular by Saber Rastikerdar ([rastikerdar/vazirmatn](https://github.com/rastikerdar/vazirmatn), SIL OFL 1.1, no Reserved Font Name), unchanged. Laal takes no outline decisions of its own; the Vazirmatn design sources are upstream. sha256 `b69fd4c680b8f3f225feabcc655a2c585d97627b8f5f5c0f9985e894069f3a56` |
| `../rules/words.tsv` | The misspellings (wrong, right, kind), made by `../rules/make.py` from the files in `../data/` |
| `../build_font.py` | Adds the underlined twin of each letter (a composite of the letter's own components and a bar), the `calt` lookups, the `COLR`/`CPAL` colour, the names and the `meta` table |

`../build.sh` rebuilds both fonts and runs the tests; `../build.sh --rules` also remakes `rules/words.tsv`.
Tool versions are pinned in `../requirements.txt`.

Laal does not use UFO or fontmake: every outline is Vazirmatn's, and what Laal adds (one bar per advance width,
composite twins and OpenType lookups) is generated. Converting the result to UFO would make an interchange copy,
not a true source. This is one of the points on which Laal asks Google Fonts for an exception.
