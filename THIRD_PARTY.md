# Third-party material

| What | Where it is used | Licence |
| --- | --- | --- |
| [Vazirmatn](https://github.com/rastikerdar/vazirmatn) by Saber Rastikerdar | All letter shapes in the Laal font (`base/Vazirmatn-Regular.ttf`) | SIL Open Font License 1.1 (`base/OFL.txt`) |
| [Persian Wikipedia](https://fa.wikipedia.org) | Word counts (`data/freq.json.gz`, made by `data/count.py` from the first 25 million words of the article dump) | CC BY-SA 4.0; the counts are shared under the same licence |
| [Laal Community datasets](https://github.com/Laal-Community): dataset-dari-spelling (with its Persian Wikipedia typo list), dataset-dari-persian-differences, dataset-names, dataset-afghanistan-provinces, datasets-afghanistan-woluswali, dataset-afghanistan-cities-villages, dataset-country-codes, dataset-solar-hijri-calendar, dataset-local-units, dataset-history-figures, dataset-proverbs-idioms, dataset-pashto-dictionary (Dari meanings), vajeyab-data, vajehkadeh, afn-currency-text | Curated mistakes (`data/laal-errors.tsv`), correct words (`data/laal-allow.txt`), Dari counts (`data/laal-dari-freq.tsv`), made by `data/laal_datasets.py` | Laal Community's own data, used by Laal Community in its own font. The datasets themselves stay under their own licences (LCRUL; vajeyab-data CC BY-SA 4.0; the Wikipedia typo list CC BY-SA 4.0) |
| [fontTools](https://github.com/fonttools/fonttools), [uharfbuzz](https://github.com/harfbuzz/uharfbuzz) | Build tools (not shipped) | MIT, Apache 2.0 |

Inspiration, no code or data taken: [Ghalatyab](https://github.com/mallahyari/ghalatyab) by Mehdi Allahyari and
[Geist Proof](https://geist-proof.sam.ink/). Laal's build code was written from scratch for this project.
