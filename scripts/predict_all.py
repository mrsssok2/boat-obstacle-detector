"""Run a model once on the pictures of some split parts and save the boxes. score_saved.py then computes the scores.

Usage: python scripts/predict_all.py --model FOLDER_OR_PT --out data/pred_NAME.json [--parts a:test fair] [--threads 2]
       (.pt files need .venv-export; without --parts all pictures are used)
"""
import argparse
import json
from pathlib import Path

from boatdet.detector import Detector
from boatdet.evaluate import EVAL_CONF, TorchDetector, predict_file

p = argparse.ArgumentParser()
p.add_argument("--model", required=True)
p.add_argument("--class-name", default="obstacle", help="only for .pt files; use 'boat' for the COCO model")
p.add_argument("--imgsz", type=int, default=640, help="only for .pt files")
p.add_argument("--parts", nargs="*", help="for example a:test b:test fair")
p.add_argument("--threads", type=int, default=2)
p.add_argument("--out", required=True)
a = p.parse_args()
images = [f["image"] for f in json.loads(Path("data/labels.json").read_text())]
if a.parts:
    load = lambda s: {k: set(v) for k, v in json.loads(Path(f"splits/split_{s}.json").read_text())["images"].items()}
    chosen = set()
    for part in a.parts:
        if part == "fair":  # test frames of B that model A was not trained on
            chosen |= load("b")["test"] - load("a")["train"]
        else:
            split, name = part.split(":")
            chosen |= load(split)[name]
    images = [i for i in images if i in chosen]
detector = TorchDetector(a.model, a.class_name, a.threads, a.imgsz) if a.model.endswith(".pt") else Detector(a.model, a.threads)
result = {}
for image in images:
    boxes, scores = predict_file(detector, Path("data/modd2/frames") / image, EVAL_CONF)
    result[image] = dict(boxes=boxes.tolist(), scores=scores.tolist())
Path(a.out).write_text(json.dumps(result))
print(f"{len(result)} pictures -> {a.out}")
