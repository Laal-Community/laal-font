"""Gather Laal Community's own datasets into what the font needs.

    python data/laal_datasets.py        # clones the datasets into build/datasets, writes the three files below

Writes
  data/laal-errors.tsv  wrong -> right pairs: the common mistakes in dataset-dari-spelling, and the Persian
                        Wikipedia typo list kept in that dataset (data-raw/fawiki-typo-list.txt)
  data/laal-allow.txt   correct words Laal must never mark: Dari spellings and their accepted variants and
                        homophones, Dari words from Vajeyab's frequency list and entries, names, provinces,
                        districts, cities and villages, countries, months, local units, history, proverbs and
                        the Dari text of every other dataset
  data/laal-dari-freq.tsv  Vajeyab's Dari word counts, so common Dari words get their own same-sound rules
"""
import glob, json, pathlib, re, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "build/datasets"
ORG = "https://github.com/Laal-Community/"
REPOS = [
    "dataset-dari-spelling", "dataset-dari-persian-differences", "dataset-names", "dataset-afghanistan-provinces",
    "datasets-afghanistan-woluswali", "dataset-afghanistan-cities-villages", "dataset-country-codes",
    "dataset-solar-hijri-calendar", "dataset-local-units", "dataset-history-figures", "dataset-proverbs-idioms",
    "dataset-pashto-dictionary", "vajeyab-data", "vajehkadeh", "afn-currency-text",
]
WORD = re.compile(r"[\u0621-\u063A\u0641-\u064A\u067E\u0686\u0698\u06A9\u06AF\u06CC\u0622\u200c]+")
DIACRITICS = re.compile(r"[\u064B-\u0652\u0670]")
PASHTO_ONLY = set("ټډړږښځڅڼۍېګ")  # letters Dari does not use: words with them are Pashto


def clone():
    SRC.mkdir(parents=True, exist_ok=True)
    for r in REPOS:
        if not (SRC / r).exists():
            subprocess.run(["git", "clone", "-q", "--depth", "1", ORG + r + ".git", str(SRC / r)], check=True)


def pages(repo):
    for f in sorted(glob.glob(str(SRC / repo / "api/data/page-*.json"))):
        yield from json.load(open(f, encoding="utf-8"))


def words(text):
    text = DIACRITICS.sub("", text or "")
    return [w.strip("\u200c") for w in WORD.findall(text) if w.strip("\u200c") and not set(w) & PASHTO_ONLY]


def strings(obj, skip=("ps", "pashto", "en", "latin", "roman", "url", "id", "sources", "wikidata")):
    """Every string in a record, leaving out Pashto, English and Latin fields."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k not in skip and not k.endswith(("Latin", "Ps")):
                yield from strings(v, skip)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v, skip)


def main():
    clone()
    allow, errors = set(), {}

    # Spelling: mistakes become rules; accepted variants and homophones are correct words.
    for r in pages("dataset-dari-spelling"):
        std = DIACRITICS.sub("", r["standard"])
        others = [DIACRITICS.sub("", o) for o in r["others"]]
        if r["type"] == "error":
            for o in others:
                if " " not in o and o != std:
                    errors[o] = std
            allow.add(std)
        else:
            allow.update([std, *others])
    for line in (SRC / "dataset-dari-spelling/data-raw/fawiki-typo-list.txt").read_text(encoding="utf-8").splitlines():
        if "||" in line and not line.lstrip().startswith(("{", "=", "<")):
            wrong, right = (DIACRITICS.sub("", x).strip() for x in line.split("||", 1))
            if wrong and right and wrong != right and WORD.fullmatch(wrong.replace(" ", "")):
                errors.setdefault(wrong, right)
    text = (SRC / "dataset-dari-spelling/data-raw/farhangpress-shiwanama-9.txt").read_text(encoding="utf-8")
    allow.update(words(text))

    # Every other dataset: its Dari text holds correct words.
    for repo in REPOS:
        if repo in ("dataset-dari-spelling", "vajeyab-data", "vajehkadeh", "afn-currency-text"):
            continue
        for rec in pages(repo):
            if repo == "dataset-pashto-dictionary":
                rec = {"meaning": rec.get("meaning", {}).get("fa", "")}
            if repo == "dataset-proverbs-idioms" and rec.get("lang") != "fa":
                rec = {"meaning": rec.get("meaning", {}).get("fa", "")}
            for s in strings(rec):
                allow.update(words(s))

    # Vajeyab: Dari dictionary entries and Dari word counts.
    for f in glob.glob(str(SRC / "vajeyab-data/entries/*.json")):
        e = json.load(open(f, encoding="utf-8"))
        for s in strings({k: v for k, v in e.items() if k not in ("etymology",)}):
            allow.update(words(s))
    dari_freq = {}
    for line in (SRC / "vajeyab-data/frequency/dari-frequency.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        _rank, w, c, _pm = line.split("\t")
        w = DIACRITICS.sub("", w)
        if WORD.fullmatch(w) and not set(w) & PASHTO_ONLY:
            dari_freq[w] = dari_freq.get(w, 0) + int(c)
    allow.update(w for w, c in dari_freq.items() if c >= 2)

    # The Dari text of Vajehkadeh and the AFN number words.
    for path in ["vajehkadeh/app.js", "vajehkadeh/index.html", *glob.glob(str(SRC / "afn-currency-text/src/**/*.ts"), recursive=True)]:
        p = SRC / path if not str(path).startswith("/") else pathlib.Path(path)
        allow.update(words(p.read_text(encoding="utf-8")))

    # A curated mistake is never allowed, even when some text in a dataset happens to spell it that way.
    allow -= set(errors)
    allow = {w for w in allow if len(w) >= 2}

    (ROOT / "data/laal-errors.tsv").write_text(
        "# wrong\tright  (from dataset-dari-spelling and the Persian Wikipedia typo list it keeps)\n"
        + "".join(f"{w}\t{r}\n" for w, r in sorted(errors.items())), encoding="utf-8")
    (ROOT / "data/laal-allow.txt").write_text(
        "# Correct words from Laal Community's datasets (made by data/laal_datasets.py)\n"
        + "".join(w + "\n" for w in sorted(allow)), encoding="utf-8")
    (ROOT / "data/laal-dari-freq.tsv").write_text(
        "# word\tcount  (Vajeyab Dari frequency list)\n"
        + "".join(f"{w}\t{c}\n" for w, c in sorted(dari_freq.items(), key=lambda kv: -kv[1])), encoding="utf-8")
    print("errors", len(errors), "allow", len(allow), "dari words", len(dari_freq))


if __name__ == "__main__":
    main()
