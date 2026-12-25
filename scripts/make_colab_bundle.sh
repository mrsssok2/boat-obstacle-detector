#!/usr/bin/env bash
# Pack the code, the splits and the labels for the Colab notebook. No pictures inside.
set -eu
cd "$(dirname "$0")/.."
for f in data/labels.json splits/split_a.json splits/split_b.json; do
  [ -f "$f" ] || { echo "missing $f: first run boatdet.labels and boatdet.splits"; exit 1; }
done
python3 - <<'PY'
import zipfile
from pathlib import Path
files = [*Path("boatdet").glob("*.py"), Path("scripts/train.py"), Path("scripts/fetch_modd2.py"), *Path("splits").glob("*.json"), Path("data/labels.json")]
with zipfile.ZipFile("colab_bundle.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(f)
print("colab_bundle.zip:", len(files), "files")
PY
