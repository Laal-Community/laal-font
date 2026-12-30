"""Write docs/rules.json (wrong word -> right word) for the JavaScript fixer and the demo page.

    python rules/export.py              # docs/rules.json: every rule (matches fonts/Laal-Regular.*)
    python rules/export.py --lite 60000 # docs/rules-lite.json: the first 60,000 rules (matches Laal Lite)
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
limit, out = None, "docs/rules.json"
if "--lite" in sys.argv:
    limit, out = int(sys.argv[sys.argv.index("--lite") + 1]), "docs/rules-lite.json"
rows = [l for l in (ROOT / "rules/words.tsv").read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
words = {}
for line in rows[:limit]:
    wrong, right, _ = line.split("\t")
    words[wrong] = right
(ROOT / "docs").mkdir(exist_ok=True)
json.dump({"version": (ROOT / "VERSION").read_text().strip(), "words": words}, open(ROOT / out, "w"), ensure_ascii=False, separators=(",", ":"))
print(out, len(words))
