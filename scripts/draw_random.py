"""Draw random frames with their boxes, to check the labels by eye. The pictures stay in data/ (never in the repo).

Usage: python scripts/draw_random.py [how many] [seed]
Large objects are orange, small objects are green.
"""
import json
import random
import sys
from pathlib import Path

import cv2

n, seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20, int(sys.argv[2]) if len(sys.argv) > 2 else 0
frames = json.loads(Path("data/labels.json").read_text())
out = Path("data/check")
out.mkdir(exist_ok=True)
for old in out.glob("*.jpg"):
    old.unlink()
for k, f in enumerate(random.Random(seed).sample(frames, n), 1):
    img = cv2.imread(str(Path("data/modd2/frames") / f["image"]))
    for b in f["boxes"]:
        p1, p2 = (round(b["x1"]) - 2, round(b["y1"]) - 2), (round(b["x2"]) + 2, round(b["y2"]) + 2)  # 2 px outside, so small objects stay visible
        cv2.rectangle(img, p1, p2, (0, 140, 255) if b["size"] == "large" else (0, 220, 0), 1)
    cv2.putText(img, f"{k}: {f['seq']} frame {f['frame']}, {len(f['boxes'])} boxes", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    cv2.imwrite(str(out / f"{k:02d}.jpg"), img)
print(f"{n} pictures in {out}/")
