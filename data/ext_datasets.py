"""Gather open Persian spelling data from outside Laal Community into what the font needs.

    python data/ext_datasets.py        # downloads into build/ext, writes the two files below

Writes
  data/ext-errors.tsv     wrong -> right pairs people really typed and others fixed:
                            * Persian Wikipedia spelling corrections (Fazeli 2026), the non-word fixes that are
                              high-confidence or have p_fix >= 0.9 (CC BY-SA 4.0)
                            * FAspell, errors by pupils and typists (QasemiZadeh 2015, CC BY 4.0)
  data/ext-valid.txt.gz   correct words used only to throw away generated misspellings that are real words or
                          names (nothing in this list is ever marked): Lilak lexicon (Apache 2.0), hazm words and
                          verb conjugations (MIT), UD Persian PerDT word forms (CC BY-SA 4.0), Persian Wikipedia
                          article titles (CC BY-SA 4.0), and every word the Wikipedia corrections dataset knows
                          as a real word. Sources and licences per batch: data/SOURCES.md.

Lilak's Hunspell dictionary is also unpacked into build/ext/lilak; rules/make.py asks it about every generated
misspelling when spylls is installed.
"""
import csv, gzip, io, pathlib, re, subprocess, sys, unicodedata, urllib.request, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT = ROOT / "build/ext"
FAZEL = "https://raw.githubusercontent.com/Fazel94/persian-wikipedia-spelling-corrections/main/"
URLS = {
    "fazel-train.tsv": FAZEL + "pairs/train.tsv",
    "fazel-test.tsv": FAZEL + "pairs/test.tsv",
    "faspell_main.csv": "https://huggingface.co/datasets/AlirezaF138/FAspell/resolve/main/faspell_main.csv",
    "lilak.zip": "https://github.com/b00f/lilak/releases/download/v3.3/fa-IR.zip",
    "lilak_lexicon": "https://raw.githubusercontent.com/b00f/lilak/master/src/data/lexicon",
    "hazm-words.dat": "https://raw.githubusercontent.com/roshan-research/hazm/v0.10.0/hazm/data/words.dat",
    "hazm-verbs.dat": "https://raw.githubusercontent.com/roshan-research/hazm/v0.10.0/hazm/data/verbs.dat",
    "fawiki-titles.gz": "https://dumps.wikimedia.org/fawiki/latest/fawiki-latest-all-titles-in-ns0.gz",
    **{f"perdt-{s}.conllu": f"https://raw.githubusercontent.com/UniversalDependencies/UD_Persian-PerDT/master/fa_perdt-ud-{s}.conllu"
       for s in ("train", "dev", "test")},
}
ZWNJ = "\u200c"
WORD = re.compile(r"[\u0621-\u063A\u0641-\u064A\u067E\u0686\u0698\u06A9\u06AF\u06CC\u200c]+")
STRIP = re.compile(r"[\u064B-\u065F\u0670\u0640\u200e\u200f\u200d]")


def norm(w):
    """Persian letters for Arabic ي ى ك, no diacritics or tatweel, no stray half-spaces."""
    w = unicodedata.normalize("NFC", w or "").strip()
    w = STRIP.sub("", w).replace("ي", "ی").replace("ى", "ی").replace("ك", "ک")
    w = re.sub(ZWNJ + "+", ZWNJ, w).strip(ZWNJ)
    return w if WORD.fullmatch(w) else None


def fetch():
    EXT.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        dest = EXT / name
        if not dest.exists():
            print("fetch", url)
            subprocess.run(["curl", "-sSL", "--fail", "--retry", "3", "-o", str(dest), url], check=True)
    if not (EXT / "lilak/fa-IR.dic").exists():
        with zipfile.ZipFile(EXT / "lilak.zip") as z:
            for n in z.namelist():
                if n.endswith((".dic", ".aff")):
                    (EXT / "lilak").mkdir(exist_ok=True)
                    (EXT / "lilak" / pathlib.Path(n).name).write_bytes(z.read(n))


# hazm-style conjugation, so every inflected form of a simple verb counts as a word.
PAST_ENDS, PRESENT_ENDS = ("م", "ی", "", "یم", "ید", "ند"), ("م", "ی", "د", "یم", "ید", "ند")
CHAT_PAST, CHAT_PRESENT = ("م", "ی", "", "یم", "ین", "ن"), ("م", "ی", "ه", "یم", "ین", "ن")
CLITICS = ("ام", "ای", "ایم", "اید", "اند")


def neg(prefix, stem):
    return prefix + ("یا" + stem[1:] if stem[0] == "آ" else "ی" + stem[1:] if stem[0] == "ا" else stem)


def conjugate(past, present):
    out = set()
    if past:
        for ends in (PAST_ENDS, CHAT_PAST):
            base = [past + e for e in ends]
            out.update(base)
            out.update(neg("ن", f) for f in base)
            for pre in ("می", "نمی"):
                out.update(pre + ZWNJ + f for f in base)
                out.update(pre + f for f in base)  # Dari and much Iranian text join «می»
        part = past + "ه"
        for p in (part, neg("ن", part)):
            out.add(p)
            out.update(p + ZWNJ + c for c in CLITICS)
        out.update({past + "ن", past + "نی", neg("ن", past + "ن")})
    if present:
        for ends, chat in ((PRESENT_ENDS, False), (CHAT_PRESENT, True)):
            stem = present + ("ی" if not chat and present[-1] in "اآ" else "")
            base = [stem + ("د" if chat and e == "ه" and stem[-1] == "ا" else e) for e in ends]
            out.update(base)
            for pre in ("می", "نمی"):
                out.update(pre + ZWNJ + f for f in base)
                out.update(pre + f for f in base)
            out.update(neg("ب", f) if not f.startswith("ب") else f for f in base)
            out.update(neg("ن", f) for f in base)
        out.update({neg("ب", present), neg("ن", present), present + "نده"})
    return {w for w in (norm(x) for x in out) if w}


def main():
    fetch()
    valid = set()

    # Lilak lexicon: lemma,POS,...
    for line in (EXT / "lilak_lexicon").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            w = norm(line.split(",")[0])
            if w:
                valid.add(w)
    n_lilak = len(valid)
    # hazm: word list and verb conjugations.
    for line in (EXT / "hazm-words.dat").read_text(encoding="utf-8").splitlines():
        w = norm(line.split("\t")[0])
        if w:
            valid.add(w)
    for line in (EXT / "hazm-verbs.dat").read_text(encoding="utf-8").splitlines():
        if "#" in line:
            past, present = (norm(x) or "" for x in line.split("#", 1))
            valid |= conjugate(past, present)
    # PerDT treebank word forms (names included).
    for s in ("train", "dev", "test"):
        for line in open(EXT / f"perdt-{s}.conllu", encoding="utf-8"):
            if line[:1].isdigit():
                cols = line.split("\t")
                if "-" not in cols[0] and "." not in cols[0]:
                    w = norm(cols[1])
                    if w:
                        valid.add(w)
    strong = set(valid)  # lexicons: a misspelling found here is not a misspelling
    # Persian Wikipedia article titles: names of people, places, works (and some redirects from typos, which
    # only makes the filter stricter).
    for line in gzip.open(EXT / "fawiki-titles.gz", "rt", encoding="utf-8"):
        for part in re.split(r"[_\s()\[\],.:;«»\"'\-/]+", line.strip()):
            w = norm(part)
            if w:
                valid.add(w)

    # Wikipedia corrections: real words on both sides of every non-spelling edit; the misspellings of the
    # non-word fixes we trust become rules.
    errors = {}
    rows = []
    for s in ("train", "test"):
        with open(EXT / f"fazel-{s}.tsv", encoding="utf-8") as f:
            rows += list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    for r in rows:
        w, right = norm(r["wrong"]), norm(r["right"])
        if not w or not right:
            continue
        valid.add(right)
        if r["error_type"] in ("variant", "context_dependent", "disputed", "unverified"):
            valid.add(w)
    n_fazel = 0
    for r in rows:
        w, right = norm(r["wrong"]), norm(r["right"])
        if not w or not right or w == right or len(w) < 3 or r["error_type"] != "non_word":
            continue
        if r["confidence"] == "high" or float(r["p_fix"] or 0) >= 0.9:
            if int(r["reverse_edits"] or 0) == 0 or int(r["edits"]) >= 3 * int(r["reverse_edits"]):
                errors.setdefault(w, (right, "wikifix"))
                n_fazel += 1
    # FAspell (main part: pupils and typists; the OCR part is left out).
    n_fa = 0
    with open(EXT / "faspell_main.csv", encoding="utf-8") as f:
        for row in csv.reader(f):
            if not row or row[0].startswith("#") or len(row) < 2:
                continue
            w, right = norm(row[0]), norm(row[1])
            if w and right and w != right and len(w) >= 3 and " " not in w:
                valid.add(right)
                if w not in errors:
                    errors[w] = (right, "faspell")
                    n_fa += 1

    # A fix whose "misspelling" is a word in a lexicon, or one of Laal's Dari words, is dropped. Titles alone do
    # not save it: they include redirects made from common typos.
    laal = set()
    for name in ("laal-allow.txt", "allow.txt", "laal-dari-freq.tsv"):
        p = ROOT / "data" / name
        if p.exists():
            laal |= {l.split("\t")[0].strip() for l in p.read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")}
    for w in list(errors):
        if w in strong or w in laal:
            del errors[w]
        else:
            valid.discard(w)
    (ROOT / "data/ext-errors.tsv").write_text(
        "# wrong\tright\tsource  (made by data/ext_datasets.py; wikifix = Persian Wikipedia spelling corrections,"
        " CC BY-SA 4.0; faspell = FAspell, CC BY 4.0)\n"
        + "".join(f"{w}\t{r}\t{s}\n" for w, (r, s) in sorted(errors.items())), encoding="utf-8")
    with gzip.open(ROOT / "data/ext-valid.txt.gz", "wt", encoding="utf-8", compresslevel=9) as f:
        f.write("# Correct words from open Persian lexicons, used only as a filter (made by data/ext_datasets.py)\n")
        f.writelines(w + "\n" for w in sorted(valid))
    print("lilak lemmas", n_lilak, "valid words", len(valid), "wikifix", n_fazel, "faspell", n_fa, "errors", len(errors))


if __name__ == "__main__":
    sys.exit(main())
