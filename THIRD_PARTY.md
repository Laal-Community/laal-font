# Third-party material

| What | Where it is used | Licence |
| --- | --- | --- |
| [Vazirmatn](https://github.com/rastikerdar/vazirmatn) by Saber Rastikerdar | All letter shapes in the Laal font (`base/Vazirmatn-Regular.ttf`) | SIL Open Font License 1.1 (`base/OFL.txt`) |
| [Persian Wikipedia](https://fa.wikipedia.org) | Word counts (`data/freq.json.gz`, made by `data/count.py` from the first 25 million words of the article dump) | CC BY-SA 4.0; the counts are shared under the same licence |
| [Laal Community datasets](https://github.com/Laal-Community): dataset-dari-spelling (with its Persian Wikipedia typo list), dataset-dari-persian-differences, dataset-names, dataset-afghanistan-provinces, datasets-afghanistan-woluswali, dataset-afghanistan-cities-villages, dataset-country-codes, dataset-solar-hijri-calendar, dataset-local-units, dataset-history-figures, dataset-proverbs-idioms, dataset-pashto-dictionary (Dari meanings), vajeyab-data, vajehkadeh, afn-currency-text | Curated mistakes (`data/laal-errors.tsv`), correct words (`data/laal-allow.txt`), Dari counts (`data/laal-dari-freq.tsv`), made by `data/laal_datasets.py` | Laal Community's own data, used by Laal Community in its own font. The datasets themselves stay under their own licences (LCRUL; vajeyab-data CC BY-SA 4.0; the Wikipedia typo list CC BY-SA 4.0) |
| [Persian Wikipedia spelling corrections](https://github.com/Fazel94/persian-wikipedia-spelling-corrections) by Mohammad Fazeli | Misspellings people really made (`data/ext-errors.tsv`, kind `wikifix`) and real words that are not mistakes (filter) | CC BY-SA 4.0 (Persian Wikipedia contributors) |
| [FAspell](http://hdl.handle.net/11372/LRT-1547) by Behrang QasemiZadeh | Misspellings by pupils and typists (`data/ext-errors.tsv`, kind `faspell`) | CC BY 4.0 |
| [Lilak](https://github.com/b00f/lilak) by Mostafa Sedaghat Joo | Lexicon and Hunspell dictionary: filter only (`data/ext-valid.txt.gz`; the Hunspell files are downloaded at build time, not shipped) | Apache 2.0 |
| [hazm](https://github.com/roshan-research/hazm) | Word list and verb stems, conjugated: filter only (`data/ext-valid.txt.gz`) | MIT |
| [UD Persian PerDT](https://github.com/UniversalDependencies/UD_Persian-PerDT) | Word forms: filter only (`data/ext-valid.txt.gz`) | CC BY-SA 4.0 |
| Persian Wikipedia article titles | Names and words: filter only (`data/ext-valid.txt.gz`) | CC BY-SA 4.0 |
| [sirpooya/persian-lexicon](https://github.com/sirpooya/persian-lexicon) | 1,797 forms it lists as words that collided with a rule, kept so they are never marked (`data/allow-lexicon.txt`); nothing else copied | no licence stated |
| [spylls](https://github.com/zverok/spylls) | Build tool (Hunspell lookups, not shipped) | MPL 2.0 |
| [TinyASR](https://huggingface.co/TelegramMessenger/TinyASR) by Telegram (code [dkaraush/tinyasr](https://github.com/dkaraush/tinyasr)), with [Silero VAD](https://github.com/snakers4/silero-vad) | Voice typing on the demo page (`docs/asr/`: the unchanged WebAssembly builds, the Persian model `fa.tzf.gz` and `silero_vad.onnx.gz`). Trained mainly on YODAS v3 (CC BY 3.0) | Apache 2.0 (`docs/asr/LICENSE-tinyasr.txt`); Silero VAD MIT |
| [fontTools](https://github.com/fonttools/fonttools), [uharfbuzz](https://github.com/harfbuzz/uharfbuzz) | Build tools (not shipped) | MIT, Apache 2.0 |

Inspiration, no code or data taken: [Ghalatyab](https://github.com/mallahyari/ghalatyab) by Mehdi Allahyari and
[Geist Proof](https://geist-proof.sam.ink/). Laal's build code was written from scratch for this project.
