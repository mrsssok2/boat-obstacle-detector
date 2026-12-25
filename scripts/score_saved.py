"""Score boxes saved by predict_all.py on every part of both splits, without running the model again.

Usage: python scripts/score_saved.py data/pred_NAME.json results/NAME.json "description of the model"
"""
import json
import sys
from pathlib import Path

import numpy as np

from boatdet.evaluate import SHOW_CONF
from boatdet.metrics import ap50, recall_by_size

pred_file, out, model = sys.argv[1:4]
load = lambda p: json.loads(Path(p).read_text())
table = lambda rows: np.array(rows, float).reshape(-1, 4)
frames, pred = {f["image"]: f for f in load("data/labels.json")}, load(pred_file)
a, b = (load(f"splits/split_{s}.json")["images"] for s in "ab")
parts = dict(split_b_val=b["val"], split_b_test=b["test"], split_a_val=a["val"], split_a_test=a["test"],
             b_test_frames_that_a_did_not_train_on=sorted(set(b["test"]) - set(a["train"])), all_frames=list(frames))
NOTES = dict(b_test_frames_that_a_did_not_train_on="ROUGH, few boxes. Same pictures for model A and model B, so neither gets an easier test. "
             "A has trained on neighbouring frames of these sequences, B has not.")
scores = {}
for name, ids in parts.items():
    if not set(ids) <= set(pred):
        continue  # the model was not run on this part
    fs = [frames[i] for i in ids]
    images = [(table(pred[i]["boxes"]), np.array(pred[i]["scores"]),
               table([[x[k] for k in ("x1", "y1", "x2", "y2")] for x in frames[i]["boxes"]])) for i in ids]
    recall = recall_by_size(images, [[x["size"] for x in f["boxes"]] for f in fs], SHOW_CONF)
    scores[name] = dict(frames=len(fs), boxes=sum(len(f["boxes"]) for f in fs), map50=round(ap50(images), 4),
                        recall_at_conf_025={k: round(v, 3) for k, v in recall.items()})
    if name in NOTES:
        scores[name]["note"] = NOTES[name]
    print(name, scores[name])
Path(out).write_text(json.dumps(dict(model=model, scores=scores), indent=1) + "\n")
