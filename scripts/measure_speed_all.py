"""CPU time per frame of all four rows of the README table, measured in one run. Run it when nothing else is running.

The models take turns in short blocks, and each block starts with another model, so a warm and slow laptop favours none.
Time = prepare the picture + network + NMS. Reading the file is not included.
Usage: .venv-export/bin/python scripts/measure_speed_all.py COCO.pt MODEL_A.pt MODEL_B.pt MODEL_B_ONNX_FOLDER results/speed_all.json
"""
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np

from boatdet.detector import Detector, decode_image
from boatdet.evaluate import EVAL_CONF, TorchDetector, cpu_name

BLOCKS = 4
coco, a, b, b_onnx, out = sys.argv[1:6]
test = json.loads(Path("splits/split_b.json").read_text())["images"]["test"]
pictures = [decode_image((Path("data/modd2/frames") / i).read_bytes()) for i in test[::11]]  # 40 pictures
result = dict(cpu=cpu_name(), logical_cpus=os.cpu_count(), system=platform.platform(), pictures=len(pictures), blocks=BLOCKS, ms_per_frame={})
for threads in (1, 4):
    models = dict(coco_pytorch=TorchDetector(coco, "boat", threads), a_pytorch=TorchDetector(a, "obstacle", threads),
                  b_pytorch=TorchDetector(b, "obstacle", threads), b_onnx=Detector(b_onnx, threads))
    for m in models.values():
        for img in pictures[:3]:
            m.detect(img, EVAL_CONF)  # warm-up
    names, times = list(models), {k: [] for k in models}
    for block in range(BLOCKS):
        for name in names[block % len(names):] + names[:block % len(names)]:
            ms = []
            for img in pictures:
                t = time.perf_counter()
                models[name].detect(img, EVAL_CONF)
                ms.append((time.perf_counter() - t) * 1000)
            times[name].append(ms)
    for name, blocks in times.items():
        r = dict(median=round(float(np.median(blocks)), 1), median_per_block=[round(float(np.median(x)), 1) for x in blocks])
        result["ms_per_frame"][f"{name}_{threads}_threads"] = r
        print(name, threads, "threads", r, flush=True)
Path(out).write_text(json.dumps(result, indent=1) + "\n")
