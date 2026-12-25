"""Draw chosen failures: the whole frame on the left, a zoom on the right. Green = label, orange = model.
Pictures go to data/failures/ (never in git). Usage: python scripts/draw_failures.py "missed:13817:0" ... (kind:frame:which one)
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

from boatdet.evaluate import SHOW_CONF

GREEN, ORANGE = (0, 220, 0), (0, 140, 255)
load = lambda p: json.loads(Path(p).read_text())
found, pred, frames = load("data/failures.json"), load("data/pred_b0_onnx.json"), {f["image"]: f for f in load("data/labels.json")}
out = Path("data/failures")
out.mkdir(exist_ok=True)
for old in out.glob("*.jpg"):
    old.unlink()
rows = []
for n, choice in enumerate(sys.argv[1:], 1):
    kind, frame, which = choice.split(":")
    x = [f for f in found if f["kind"] == kind and f["frame"] == int(frame)][int(which)]
    img = cv2.imread("data/modd2/frames/" + x["image"])
    b = np.array(x["label"] or x["model"])
    centre, side = (b[:2] + b[2:]) / 2, max(120, 2.2 * max(b[2] - b[0], b[3] - b[1]))
    side = min(side, 720)
    left, top = (int(np.clip(c - side / 2, 0, m - side)) for c, m in zip(centre, (960, 720)))
    zoom = 720 / side
    big = cv2.resize(img[top:top + int(side), left:left + int(side)], (720, 720), interpolation=cv2.INTER_CUBIC)
    p = pred[x["image"]]
    boxes = [(list(g[k] for k in ("x1", "y1", "x2", "y2")), GREEN, "label") for g in frames[x["image"]]["boxes"]]
    boxes += [(d, ORANGE, f"model {s:.2f}") for d, s in zip(p["boxes"], p["scores"]) if s >= SHOW_CONF]
    for box, colour, text in boxes:
        q = [round(v) for v in box]
        cv2.rectangle(img, (q[0] - 2, q[1] - 2), (q[2] + 2, q[3] + 2), colour, 1)
        z = [round((v - o) * zoom) for v, o in zip(box, (left, top, left, top))]
        if z[2] < 0 or z[3] < 0 or z[0] > 720 or z[1] > 720:
            continue  # outside the zoom
        cv2.rectangle(big, (z[0], z[1]), (z[2], z[3]), colour, 2)
        cv2.putText(big, text, (max(2, z[0]), z[1] - 6 if colour == GREEN else z[3] + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, 2)
    cv2.rectangle(img, (left, top), (left + int(side), top + int(side)), (255, 255, 255), 1)
    title = f"{n}: {kind}, {x['seq']} frame {x['frame']}"
    cv2.putText(img, title, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    cv2.imwrite(str(out / f"{n:02d}_{kind.replace(' ', '_')}_{x['seq'][:6]}_{x['frame']}.jpg"), np.hstack([img, big]))
    size = lambda r: f"{r[2] - r[0]:.0f}x{r[3] - r[1]:.0f} px at ({(r[0] + r[2]) / 2:.0f}, {(r[1] + r[3]) / 2:.0f})" if r else "nothing"
    others = sum(c == ORANGE for _, c, _ in boxes) - (x["model"] is not None)
    rows.append(f"{n}. {title.split(': ')[1]} | label: {size(x['label'])}{' ' + x['size'] if x['size'] else ''} | model: {size(x['model'])}, score {x['score']}, IoU {x['iou']} | other model boxes in the frame: {others}, labels in the frame: {len(frames[x['image']]['boxes'])}")
(out / "list.txt").write_text("\n".join(rows) + "\n")
print("\n".join(rows))
