"""Run a model once on every picture and save the boxes. Then any split part can be scored without running the model again.

Usage: python scripts/predict_all.py MODEL_DIR OUT.json [threads] [part k of n, for example 0/3]
"""
import json
import sys
from pathlib import Path

from boatdet.detector import Detector
from boatdet.evaluate import EVAL_CONF, predict_file

model, out = sys.argv[1:3]
threads = int(sys.argv[3]) if len(sys.argv) > 3 else 0
k, n = map(int, sys.argv[4].split("/")) if len(sys.argv) > 4 else (0, 1)
det, result = Detector(model, threads), {}
for f in json.loads(Path("data/labels.json").read_text())[k::n]:
    boxes, scores = predict_file(det, Path("data/modd2/frames") / f["image"], EVAL_CONF)
    result[f["image"]] = dict(boxes=boxes.tolist(), scores=scores.tolist())
Path(out).write_text(json.dumps(result))
