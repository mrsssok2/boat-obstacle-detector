"""List every failure of the served model on the Split B test frames at confidence 0.25.

missed      = a labelled object with no detection near it (IoU below 0.1)
bad box     = a detection touches the object, but IoU is under 0.5
false alarm = a detection with no labelled object near it (IoU below 0.1)
Usage: python scripts/find_failures.py   (needs data/pred_b0_onnx.json from predict_all.py)
"""
import json
from pathlib import Path

import numpy as np

from boatdet.evaluate import SHOW_CONF
from boatdet.metrics import iou_matrix, match_image


def failures():
    load = lambda p: json.loads(Path(p).read_text())
    test, pred, out = set(load("splits/split_b.json")["images"]["test"]), load("data/pred_b0_onnx.json"), []
    for f in load("data/labels.json"):
        if f["image"] not in test:
            continue
        p = pred[f["image"]]
        keep = [i for i, s in enumerate(p["scores"]) if s >= SHOW_CONF]
        d, s = np.array([p["boxes"][i] for i in keep]).reshape(-1, 4), np.array([p["scores"][i] for i in keep])
        g = np.array([[b[k] for k in ("x1", "y1", "x2", "y2")] for b in f["boxes"]]).reshape(-1, 4)
        hit, iou = match_image(d, s, g), iou_matrix(d, g)
        base = dict(seq=f["seq"], frame=f["frame"], image=f["image"])
        for j in set(range(len(g))) - set(hit.tolist()):
            best = int(iou[:, j].argmax()) if len(d) else -1
            near = float(iou[best, j]) if len(d) else 0.0
            bad = near >= 0.1
            out.append(dict(base, kind="bad box" if bad else "missed", label=g[j].tolist(), size=f["boxes"][j]["size"], iou=round(near, 2),
                            model=d[best].tolist() if bad else None, score=round(float(s[best]), 2) if bad else None))
        for i in np.where(hit < 0)[0]:
            if len(g) == 0 or iou[i].max() < 0.1:
                out.append(dict(base, kind="false alarm", label=None, size=None, iou=0.0, model=d[i].tolist(), score=round(float(s[i]), 2)))
    return out


if __name__ == "__main__":
    found = failures()
    for kind in ("missed", "bad box", "false alarm"):
        print(kind, sum(x["kind"] == kind for x in found))
    Path("data/failures.json").write_text(json.dumps(found, indent=1))
