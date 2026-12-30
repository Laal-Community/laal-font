"""Make Laal's misspelling list: rules/words.tsv (wrong, right, kind).

    python rules/make.py            # every rule that passes the checks
    python rules/make.py 200000     # at most this many (curated and observed mistakes always come first)

Where the mistakes come from
  * laal      curated by Laal Community (data/laal-errors.tsv, from data/laal_datasets.py)
  * wikifix   fixes Persian Wikipedia editors made to misspelt words, and
    faspell   FAspell's pupils' and typists' errors (data/ext-errors.tsv, from data/ext_datasets.py)
  * generated from common correct words (Persian Wikipedia counts, data/freq.json.gz, and Vajeyab's Dari counts):
      sound / sound2  a letter swapped for one with the same sound (ز ذ ض ظ, س ص ث, ت ط, ه ح, غ ق)
      alef            آ written as ا (اینده)
      alef2           ع written as ا (امومی for عمومی)
      hamza           ئ written as ی or ع (مسیول، مسعله)
      ta              final ه written as Arabic ة (مدرسة)
      khwa            «خوا» written «خا» (خاهش)
      halfspace       «می»/«نمی» joined with no half-space (میروم), or a word ending in silent ه joined to
                      «ها»، «های»، «ای»، «ام» (خانهها)
      swap / drop / double / key / dots   typing slips in common words: two letters swapped, a letter dropped or
                      typed twice, a neighbouring key on the Persian keyboard, a letter with its dots wrong
  A generated form is thrown away when it is a correct word anywhere we can check: Laal's Dari words, names and
  places (data/allow.txt, data/laal-allow.txt), Vajeyab's Dari counts, open Persian lexicons and names
  (data/ext-valid.txt.gz), Lilak's Hunspell dictionary (when spylls and build/ext/lilak are there), or a form the
  Wikipedia corpus writes often enough to be a word in its own right.
"""
import gzip, json, sys, pathlib
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 9
src = ROOT / "data/freq.json"
d = json.load(open(src) if src.exists() else gzip.open(ROOT / "data/freq.json.gz", "rt", encoding="utf-8"))
freq = dict(d["words"])


def lines(name):
    p = ROOT / "data" / name
    if not p.exists():
        return []
    opener = gzip.open(p, "rt", encoding="utf-8") if name.endswith(".gz") else open(p, encoding="utf-8")
    with opener as f:
        return [l.rstrip("\n") for l in f if l.strip() and not l.startswith("#")]


ZWNJ = "\u200c"
# Correct words: hand-kept ones plus everything in Laal Community's datasets (data/laal_datasets.py).
allow = {l.strip() for l in lines("allow.txt") + lines("laal-allow.txt") + lines("allow-lexicon.txt")}
# Curated mistakes from Laal's spelling dataset and the Wikipedia typo list it keeps: always in the font.
curated = dict(l.split("\t") for l in lines("laal-errors.tsv"))
# Mistakes people really made, from open datasets (data/ext_datasets.py).
observed = {w: (r, s) for w, r, s in (l.split("\t") for l in lines("ext-errors.tsv"))}
# Correct words from open lexicons, names and titles: a filter only.
valid = set(lines("ext-valid.txt.gz"))
# Dari word counts (Vajeyab), scaled to the size of the Wikipedia count, so common Dari words get rules too.
dari = {w: int(c) for w, c in (l.split("\t") for l in lines("laal-dari-freq.tsv"))}
DARI_SCALE = d["total"] / 477000
for w, c in dari.items():
    if c >= 10:
        freq[w] = max(freq.get(w, 0), int(c * DARI_SCALE))
known = allow | valid | set(dari)

try:  # Lilak's Hunspell dictionary knows inflected forms the word lists do not.
    from spylls.hunspell import Dictionary
    _hun = Dictionary.from_files(str(ROOT / "build/ext/lilak/fa-IR"))
    _cache = {}
    def hunspell(w):
        if w not in _cache:
            _cache[w] = bool(_hun.lookup(w))
        return _cache[w]
    HAVE_HUNSPELL = True
    print("hunspell: Lilak")
except Exception as e:  # noqa: BLE001
    HAVE_HUNSPELL = False
    print("hunspell: not used (", type(e).__name__, ")")
    def hunspell(w):
        return False

GROUPS = ["زذضظ", "سصث", "تط", "هح", "غق"]
COMMON = set("زسته")  # people write the common letter of a group in place of a rare one far more than the reverse
SAME = {c: g for g in GROUPS for c in g}
DOTS = ["بپتثنی", "جچحخ", "دذ", "رزژ", "سش", "صض", "طظ", "عغ", "فق", "کگ"]
DOT = {c: g for g in DOTS for c in g}
ROWS = ["ضصثقفغعهخحجچ", "شسیبلاتنمکگ", "ظطزرذدپو"]
KEYS = {}
for r, row in enumerate(ROWS):
    for i, ch in enumerate(row):
        near = {row[j] for j in (i - 1, i + 1) if 0 <= j < len(row)}
        for rr, off in ((r - 1, (0, 1)), (r + 1, (-1, 0))):
            if 0 <= rr < len(ROWS):
                near |= {ROWS[rr][i + o] for o in off if 0 <= i + o < len(ROWS[rr])}
        KEYS[ch] = near - {ch}
ARABIC_YK = set("يك")
LETTERS = set("ءآأؤإئابتثجحخدذرزسشصضطظعغفقلمنهوپچژکگیة")


def is_word(v):
    return v in known or hunspell(v)


def rare(v, w, share=0.004):
    """v is written far less often than w (at most `share` as often) and is not a word in any list we have."""
    return freq.get(v, 0) <= max(3, freq[w] * share) and not is_word(v)


def unseen(v):
    """A typing slip: the corpus never writes it and no list knows it."""
    return freq.get(v, 0) == 0 and not is_word(v)


SLIP_MIN, KEY_MIN = 100, 300  # how common a word must be for typing slips (and neighbouring keys) to be made
PRIOR = {"sound": 1.0, "alef": 1.0, "halfspace": 1.0, "hamza": 0.8, "khwa": 0.8, "swap": 0.5, "drop": 0.5,
         "dots": 0.4, "sound2": 0.3, "alef2": 0.3, "ta": 0.3, "double": 0.3, "key": 0.25}
out = {}  # wrong -> (right, kind, weight)


def add(v, w, kind):
    if v == w or len(v) < 3 or not set(v) <= LETTERS | {ZWNJ} or v.startswith(ZWNJ) or v.endswith(ZWNJ):
        return
    weight = freq[w] * PRIOR[kind]
    if v in out and out[v][2] >= weight:
        return
    out[v] = (w, kind, weight)


def good_base(w, c):
    """A common word we trust to be spelt right."""
    return c >= 20 and len(w) >= 3 and not set(w) & ARABIC_YK and set(w) <= LETTERS | {ZWNJ} and (
        w in dari or (hunspell(w) if HAVE_HUNSPELL else w in valid))


base_words = [(w, c) for w, c in sorted(freq.items(), key=lambda kv: -kv[1]) if c >= 20]
n_base = 0
for w, c in base_words:
    if not good_base(w, c):
        continue
    n_base += 1
    plain = ZWNJ not in w
    # same sound
    for i, ch in enumerate(w):
        for alt in SAME.get(ch, ""):
            if alt != ch:
                v = w[:i] + alt + w[i + 1:]
                if rare(v, w):
                    add(v, w, "sound" if alt in COMMON or alt + ch in ("غق", "قغ") else "sound2")
    # آ / ا / ع
    for i, ch in enumerate(w):
        alts = {"آ": "ا", "ع": "ا"}.get(ch, "")
        for alt in alts:
            v = w[:i] + alt + w[i + 1:]
            if rare(v, w):
                add(v, w, "alef" if ch == "آ" else "alef2")
    # hamza and ة
    for i, ch in enumerate(w):
        if ch == "ئ":
            for alt in ("ی", "ع"):
                v = w[:i] + alt + w[i + 1:]
                if rare(v, w):
                    add(v, w, "hamza")
    if w.endswith("ه") and len(w) >= 4 and "ال" not in w:
        v = w[:-1] + "ة"
        if freq.get(v, 0) <= 1 and not is_word(v):
            add(v, w, "ta")
    if "خوا" in w:
        v = w.replace("خوا", "خا", 1)
        if rare(v, w):
            add(v, w, "khwa")
    # «می‌» / «نمی‌» joined without a half-space; silent ه joined to a suffix
    for pre in ("می" + ZWNJ, "نمی" + ZWNJ):
        if w.startswith(pre) and len(w) > len(pre) + 1:
            v = w.replace(ZWNJ, "", 1)
            if freq.get(v, 0) <= max(3, freq[w] * 0.5) and v not in allow and v not in dari:
                add(v, w, "halfspace")
    for suf in ("ها", "های", "هایی", "ای", "ام", "ات", "اش"):
        if w.endswith("ه" + ZWNJ + suf) and w.count(ZWNJ) == 1:
            v = w.replace(ZWNJ, "")
            if rare(v, w, 0.02):
                add(v, w, "halfspace")
    # typing slips in common words
    if c >= SLIP_MIN and len(w) >= 4 and plain:
        for i in range(len(w) - 1):
            v = w[:i] + w[i + 1] + w[i] + w[i + 2:]
            if w[i] != w[i + 1] and unseen(v):
                add(v, w, "swap")
        for i in range(1, len(w) - 1):
            v = w[:i] + w[i + 1:]
            if len(v) >= 4 and unseen(v):
                add(v, w, "drop")
        for i in range(1, len(w)):
            v = w[:i] + w[i] + w[i:]
            if not v.endswith("یی") and unseen(v):  # «-یی» can be an old spelling of «-ی‌ای»
                add(v, w, "double")
        for i, ch in enumerate(w):
            for alt in DOT.get(ch, ""):
                if alt != ch and not (i == len(w) - 1 and "ی" in (ch, alt)):
                    v = w[:i] + alt + w[i + 1:]
                    if unseen(v):
                        add(v, w, "dots")
        if c >= KEY_MIN:
            for i, ch in enumerate(w):
                for alt in KEYS.get(ch, ()):
                    v = w[:i] + alt + w[i + 1:]
                    if unseen(v):
                        add(v, w, "key")
print("base words", n_base, "generated", len(out))

# Order: curated, then mistakes people really made, then half-spaces, then same-sound and similar spelling
# mistakes, then typing slips, then the rarer kinds; within each, by how common the word is times how likely the
# kind of mistake is. The Lite font takes the head of this list.
rows = [(v, curated[v], "laal") for v in curated]
seen = set(curated)
for v, (w, s) in sorted(observed.items(), key=lambda kv: -freq.get(kv[1][0], 0)):
    if v not in seen and v not in allow and v not in dari:
        rows.append((v, w, s)); seen.add(v)
TIER = {"halfspace": 0, "sound": 1, "alef": 1, "hamza": 1, "khwa": 1, "ta": 2, "alef2": 2, "swap": 2, "drop": 2,
        "dots": 2, "sound2": 3, "double": 3, "key": 3}
gen = sorted(((v, w, k, wt) for v, (w, k, wt) in out.items() if v not in seen), key=lambda r: (TIER[r[2]], -r[3]))
rows += [(v, w, k) for v, w, k, _ in gen]
rows = rows[:LIMIT]
with open(ROOT / "rules/words.tsv", "w", encoding="utf-8") as f:
    f.write("# wrong\tright\tkind  (generated by rules/make.py; edit data/allow.txt, not this file)\n")
    for v, w, kind in rows:
        f.write(f"{v}\t{w}\t{kind}\n")
print(len(rows), Counter(k for _, _, k in rows))
