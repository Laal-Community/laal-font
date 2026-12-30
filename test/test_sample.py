"""Check the built fonts on samples of real words and of the new misspellings.

    python test/test_sample.py            # fonts/Laal-Regular.ttf, and fonts/LaalLite-Regular.ttf when built

  * 200 common correct words (Persian Wikipedia's commonest words that a lexicon knows, and Vajeyab's commonest
    Dari words), drawn at random with a fixed seed: none may carry a line.
  * 200 misspellings added in 0.3.0 (every kind but Laal's curated list), drawn the same way: each must carry the
    red line.
  * A wider scan: every correct word in the lists Laal uses as a filter that is also among the 100,000 commonest
    words of the Wikipedia count, plus all of Laal's Dari words, shaped with the font. A generated rule may never
    mark one; the few curated or observed mistakes that collide with a list are printed for review.
Writes docs/sample.html, a page that shows both samples in the font for a look by eye.
"""
import gzip, json, pathlib, random, sys, bisect
import uharfbuzz as hb

ROOT = pathlib.Path(__file__).resolve().parent.parent


def lines(p):
    opener = gzip.open(p, "rt", encoding="utf-8") if str(p).endswith(".gz") else open(p, encoding="utf-8")
    with opener as f:
        return [l.rstrip("\n") for l in f if l.strip() and not l.startswith("#")]


def flagged(font, words):
    """Indexes of words (shaped in one line, space-separated) that carry a red or blue line."""
    out = set()
    for start in range(0, len(words), 4000):
        chunk = words[start:start + 4000]
        b = hb.Buffer(); b.add_str(" ".join(chunk)); b.guess_segment_properties(); hb.shape(font, b, {})
        starts, pos = [], 0
        for w in chunk:
            starts.append(pos); pos += len(w) + 1
        for info in b.glyph_infos:
            n = font.glyph_to_string(info.codepoint)
            if n.endswith((".e", ".a")):
                out.add(start + bisect.bisect_right(starts, info.cluster) - 1)
    return out


LOOSE = {"می", "نمی", "ها", "های", "هایی", "ترین"}  # marked on purpose when they stand alone


def main():
    rules = [l.split("\t") for l in lines(ROOT / "rules/words.tsv")]
    wrong_kind = {w: k for w, _r, k in rules}
    d = json.load(gzip.open(ROOT / "data/freq.json.gz", "rt", encoding="utf-8"))
    valid = set(lines(ROOT / "data/ext-valid.txt.gz")) | {l.strip() for l in lines(ROOT / "data/laal-allow.txt")}
    dari = [l.split("\t")[0] for l in lines(ROOT / "data/laal-dari-freq.tsv")]
    def ok_word(w):
        return w not in wrong_kind and w not in LOOSE and " " not in w and not set(w) & set("يكة") and len(w) >= 2
    common = [w for w, _c in d["words"][:100000] if w in valid and ok_word(w)]
    dari_ok = [w for w in dari if ok_word(w)]
    rnd = random.Random(2026)
    valid_sample = rnd.sample(common[:20000], 150) + rnd.sample(dari_ok[:3000], 50)
    bad = 0
    fonts = [("Laal-Regular", None)]
    if (ROOT / "fonts/LaalLite-Regular.ttf").exists():
        fonts.append(("LaalLite-Regular", 60000))
    for name, limit in fonts:
        font = hb.Font(hb.Face(hb.Blob.from_file_path(str(ROOT / f"fonts/{name}.ttf"))))
        new = [w for w, _r, k in rules[:limit] if k != "laal" and " " not in w]
        wrong_sample = random.Random(2027).sample(new, 200)
        fv = flagged(font, valid_sample)
        fw = flagged(font, wrong_sample)
        missed = [wrong_sample[i] for i in range(200) if i not in fw]
        print(f"{name}: correct words marked {len(fv)}/200 {[valid_sample[i] for i in fv]}; "
              f"new misspellings marked {len(fw)}/200 {missed}")
        bad += len(fv) + len(missed)
        # Wider scan.
        pool = sorted(set(common) | set(dari_ok))
        fp = [pool[i] for i in flagged(font, pool)]
        print(f"{name}: wide scan, {len(pool)} correct words, {len(fp)} marked", fp[:40])
        bad += len(fp)
        if name == "Laal-Regular":
            html = ["<!doctype html><meta charset=utf-8><title>Laal sample</title><style>@font-face{font-family:Laal;"
                    "src:url(../fonts/Laal-Regular.woff2)}body{font-family:Laal;direction:rtl;line-height:2.4;"
                    "font-size:22px;max-width:60em;margin:2em auto}</style>",
                    "<h2>۲۰۰ واژهٔ درست (بی خط)</h2><p>", " ".join(valid_sample), "</p>",
                    "<h2>۲۰۰ غلط تازه (با خط سرخ)</h2><p>", " ".join(wrong_sample), "</p>"]
            (ROOT / "docs/sample.html").write_text("\n".join(html).replace("../fonts/", ""), encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
