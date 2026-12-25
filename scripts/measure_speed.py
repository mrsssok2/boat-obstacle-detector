"""CPU time per frame of the same model in PyTorch and in ONNX. Run it when nothing else is running.

The two take turns in short blocks, so a laptop that gets warm and slow does not favour one of them.
Time = prepare the picture + network + NMS. Reading the file is not included.
Usage: .venv-export/bin/python scripts/measure_speed.py model.pt ONNX_FOLDER results/speed.json [class name]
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

weights, onnx_dir, out = sys.argv[1:4]
class_name = sys.argv[4] if len(sys.argv) > 4 else "obstacle"
test = json.loads(Path("splits/split_b.json").read_text())["images"]["test"]
pictures = [decode_image((Path("data/modd2/frames") / i).read_bytes()) for i in test[::11]]  # 40 pictures
result = dict(cpu=cpu_name(), logical_cpus=os.cpu_count(), system=platform.platform(), pictures=len(pictures), blocks=3, ms_per_frame={})
for threads in (1, 4):
    models = dict(pytorch=TorchDetector(weights, class_name, threads), onnx=Detector(onnx_dir, threads))
    for m in models.values():
        for img in pictures[:3]:
            m.detect(img, EVAL_CONF)  # warm-up
    times = {k: [] for k in models}
    for block in range(3):
        for name, m in models.items():
            ms = []
            for img in pictures:
                t = time.perf_counter()
                m.detect(img, EVAL_CONF)
                ms.append((time.perf_counter() - t) * 1000)
            times[name].append(ms)
    for name, blocks in times.items():
        r = dict(median=round(float(np.median(blocks)), 1), median_per_block=[round(float(np.median(b)), 1) for b in blocks])
        result["ms_per_frame"][f"{name}_{threads}_threads"] = r
        print(name, threads, "threads", r, flush=True)
Path(out).write_text(json.dumps(result, indent=1) + "\n")
