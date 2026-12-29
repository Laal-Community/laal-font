"""Write docs/rules.json (wrong word -> right word) for the JavaScript fixer and the demo page."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
words = {}
for line in (ROOT / "rules/words.tsv").read_text(encoding="utf-8").splitlines():
    if line and not line.startswith("#"):
        wrong, right, _ = line.split("\t")
        words[wrong] = right
(ROOT / "docs").mkdir(exist_ok=True)
json.dump({"version": (ROOT / "VERSION").read_text().strip(), "words": words}, open(ROOT / "docs/rules.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(words))
