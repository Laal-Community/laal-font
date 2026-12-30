"""Shape sample sentences with the built font and check which words get the red (.e) or blue (.a) line."""
import sys, pathlib, uharfbuzz as hb
ROOT = pathlib.Path(__file__).resolve().parent.parent
font = hb.Font(hb.Face(hb.Blob.from_file_path(str(ROOT / "fonts/Laal-Regular.ttf"))))

def marks(text):
    b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(font, b, {})
    infos = b.glyph_infos
    out = []
    for i in infos:
        n = font.glyph_to_string(i.codepoint)
        out.append((i.cluster, "e" if n.endswith(".e") else "a" if n.endswith(".a") else ""))
    return out

def flagged(text):
    """The words of text that carry a red or blue line, with its colour."""
    m = {}
    for c, k in marks(text):
        if k: m[c] = k
    res, pos = [], 0
    for w in text.split(" "):
        ks = {m[c] for c in range(pos, pos + len(w)) if c in m}
        if ks: res.append((w, "".join(sorted(ks))))
        pos += len(w) + 1
    return res

CASES = [
    ("کتاب را روی میز گزاشتم", [("گزاشتم", "e")]),
    ("او حاظر است", [("حاظر", "e")]),
    ("من میروم", [("میروم", "e")]),
    ("من می روم", [("می", "e")]),
    ("کتاب ها را خواندم", [("ها", "e")]),
    ("اين خانه", [("اين", "a")]),
    ("كتاب", [("كتاب", "a")]),
    ("کتاب را روی میز گذاشتم", []),
    ("او حاضر است و می‌رود", []),
    ("آزاد", []),
    ("اثار تاریخی", [("اثار", "e")]),
    ("آغا جان از کابل آمد", []),
    ("ماه حمل", []),
    ("اب و هوا خوب است", [("اب", "e"), ("و", "e"), ("هوا", "e")]),
]
if __name__ == "__main__":
    bad = 0
    for text, want in CASES:
        got = flagged(text)
        ok = got == want
        bad += not ok
        print("ok  " if ok else "FAIL", text, got, "" if ok else f"want {want}")
    sys.exit(1 if bad else 0)
