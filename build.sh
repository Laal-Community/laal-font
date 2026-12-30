#!/bin/sh
# Build Laal's fonts from the committed sources: base/Vazirmatn-Regular.ttf (the letters) and rules/words.tsv
# (the misspellings). Same inputs and same pinned tools (requirements.txt) give the same font files.
#
#   ./build.sh            # fonts/LaalLite-Regular.{ttf,woff2}, fonts/Laal-Regular.{ttf,woff2}, docs/ copies, tests
#   ./build.sh --rules    # also remake rules/words.tsv from the datasets first (downloads them; slower)
set -eu
cd "$(dirname "$0")"
python -m pip install -q -r requirements.txt
if [ "${1:-}" = "--rules" ]; then
  python data/laal_datasets.py
  python data/ext_datasets.py
  python rules/make.py
fi
python build_font.py --lite 60000
python build_font.py
cp fonts/LaalLite-Regular.woff2 fonts/Laal-Regular.woff2 docs/
python rules/export.py
python rules/export.py --lite 60000
python test/test_rules.py
python test/test_sample.py
if command -v node >/dev/null; then node js/fix_cases.mjs; fi
