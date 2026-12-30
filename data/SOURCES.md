# Where Laal's misspellings come from (version 0.3.0)

Every rule in `rules/words.tsv` has a kind in its third column. This table gives, for each kind, where it comes
from, its licence and how many rules it gives. Counts are for the full font (`fonts/Laal-Regular.*`); the Lite font
takes the first 60,000 rules of the same list.

| Kind | Rules | Source | Licence |
| --- | ---: | --- | --- |
| `laal` | 1,333 | Laal Community: dataset-dari-spelling and the Persian Wikipedia typo list it keeps (`data/laal-errors.tsv`, `data/laal_datasets.py`) | LCRUL / CC BY-SA 4.0 |
| `wikifix` | 36,287 | [Persian Wikipedia spelling corrections](https://github.com/Fazel94/persian-wikipedia-spelling-corrections) (Fazeli 2026, doi:10.57967/hf/11806): fixes editors made to non-words, `confidence = high` or `p_fix ≥ 0.9`, not reverted more than a third of the time, 3 letters or more (`data/ext-errors.tsv`, `data/ext_datasets.py`) | CC BY-SA 4.0 (Persian Wikipedia contributors) |
| `faspell` | 2,070 | [FAspell](http://hdl.handle.net/11372/LRT-1547) main part: errors by pupils and professional typists (QasemiZadeh 2015), via [AlirezaF138/FAspell](https://huggingface.co/datasets/AlirezaF138/FAspell) | CC BY 4.0 |
| `halfspace` | 1,288 | Generated: «می»/«نمی» joined with no half-space, or a word ending in silent ه joined to «ها»، «های»، «ای»، «ام»، «ات»، «اش» | from the counts below |
| `sound` | 5,367 | Generated: a letter written as the common letter that sounds the same (ز for ذ ض ظ, س for ص ث, ت for ط, ه for ح, غ/ق) | from the counts below |
| `sound2` | 43,639 | Generated: the same, in the rarer direction (ذ for ز, ح for ه …) | from the counts below |
| `alef` | 164 | Generated: آ written as ا (اینده) | from the counts below |
| `alef2` | 1,615 | Generated: ع written as ا (امومی) | from the counts below |
| `hamza` | 288 | Generated: ئ written as ی or ع (مسیول، مسعله) | from the counts below |
| `khwa` | 151 | Generated: «خوا» written «خا» (خاهش) | from the counts below |
| `ta` | 2,088 | Generated: final ه written as Arabic ة (مدرسة), not in words with «ال» | from the counts below |
| `swap` | 41,073 | Generated: two neighbouring letters swapped | from the counts below |
| `drop` | 16,128 | Generated: one letter left out | from the counts below |
| `double` | 46,295 | Generated: one letter typed twice (never a final «یی», an old spelling of «ی‌ای») | from the counts below |
| `dots` | 89,228 | Generated: a letter with its dots wrong (ب پ ت ث ن ی، ج چ ح خ، د ذ، ر ز ژ، س ش، ص ض، ط ظ، ع غ، ف ق، ک گ) | from the counts below |
| `key` | 121,966 | Generated: a neighbouring key on the standard Persian keyboard | from the counts below |
| **All** | **408,980** | | |

## What the generators start from

Common words spelt right: words that occur at least 20 times in the Persian Wikipedia count (`data/freq.json.gz`,
CC BY-SA 4.0) or Vajeyab's Dari count (`data/laal-dari-freq.tsv`, CC BY-SA 4.0), and that Lilak's Hunspell
dictionary or Vajeyab knows: 31,794 words. Same-sound, alef, hamza, half-space and ة mistakes are made for all of
them; typing slips for words seen at least 100 times, neighbouring keys for words seen at least 300 times.

## What throws a generated form away (no false positives)

A generated form is never kept when it is a correct word or a name in any of these:

| List | Words | Licence | Used as |
| --- | ---: | --- | --- |
| Laal's Dari words, names, places (`data/laal-allow.txt`, `data/allow.txt`) and Vajeyab's Dari counts | 26,025 + 11,726 | Laal Community's own | filter |
| [Lilak](https://github.com/b00f/lilak) lexicon (lemmas) | 85,708 | Apache 2.0 | filter (`data/ext-valid.txt.gz`) |
| Lilak's Hunspell dictionary, fa-IR v3.3 (asked about every candidate with spylls) | 104,024 stems with affixes | Apache 2.0 | filter, at build time |
| [hazm](https://github.com/roshan-research/hazm) v0.10.0 `words.dat` and every conjugation of `verbs.dat` | | MIT | filter (`data/ext-valid.txt.gz`) |
| [UD Persian PerDT](https://github.com/UniversalDependencies/UD_Persian-PerDT) word forms (names included) | | CC BY-SA 4.0 | filter (`data/ext-valid.txt.gz`) |
| Persian Wikipedia article titles, every word (names of people, places, works) | | CC BY-SA 4.0 | filter (`data/ext-valid.txt.gz`) |
| The Wikipedia corrections dataset: every corrected word, and both words of every edit that is not a non-word fix | | CC BY-SA 4.0 | filter (`data/ext-valid.txt.gz`) |
| [sirpooya/persian-lexicon](https://github.com/sirpooya/persian-lexicon) v0.1.0 `persian-dictionary.tsv` (583,539 words with lexical support) | 1,797 kept | no licence stated | the 1,797 forms that collided with a rule are kept in `data/allow-lexicon.txt`; the lexicon itself is not copied |
| The Wikipedia count itself | 356,225 forms | CC BY-SA 4.0 | same-sound and similar kinds: dropped when written more than 0.4% as often as the right word (half-space: 50%); typing slips: dropped when written even once |

`data/ext-valid.txt.gz` holds 805,713 words. The observed mistakes (`wikifix`, `faspell`) are dropped when Laal's
Dari lists, Lilak's lexicon, hazm's conjugations or PerDT list them as words.

Not used: the Leipzig Corpora Collection (its download server answered 502 on 2026-12-30) and
Persian-Words-Database (a corpus dump that holds common typos such as «برگذار» and «حاظر», so it cannot tell a
word from a typo).
