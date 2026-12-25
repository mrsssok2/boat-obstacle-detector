"""Score a model on one part of a split: mAP50, recall by size and CPU time per frame.

Usage: python -m boatdet.evaluate --model models --part val
       (--model is a folder with model.onnx, or a .pt file; .pt needs .venv-export)
"""
import argparse
import json
import platform
import time
from pathlib import Path

import numpy as np

from boatdet.detector import Detector, decode_image
from boatdet.metrics import ap50, recall_by_size

EVAL_CONF = 0.001  # mAP needs the weak detections too, to draw the whole curve
SHOW_CONF = 0.25   # recall by size is measured at the confidence the web page uses


class TorchDetector(Detector):
    """The same steps before and after the network, but the network runs in PyTorch. Used to compare before/after ONNX."""

    def __init__(self, weights, class_name, threads=0, imgsz=640):
        import torch
        from ultralytics import YOLO
        if threads:
            torch.set_num_threads(threads)
        yolo = YOLO(weights)
        ids = {v: k for k, v in yolo.names.items()}
        self.info = dict(name=Path(weights).stem, version="pt", class_id=ids[class_name], imgsz=imgsz)
        self.torch, self.net = torch, yolo.model.float().eval()

    def forward(self, x):
        with self.torch.inference_mode():
            y = self.net(self.torch.from_numpy(x))
        return (y[0] if isinstance(y, (tuple, list)) else y).numpy()


def predict_file(detector, path, conf):
    """Read one image file and detect. The API does the same with the uploaded bytes."""
    img = decode_image(Path(path).read_bytes())
    if img is None:
        raise ValueError(f"not a picture: {path}")
    return detector.detect(img, conf)


def evaluate(detector, frames, root):
    images, sizes, ms = [], [], []
    if frames:
        predict_file(detector, Path(root) / frames[0]["image"], EVAL_CONF)  # warm-up, not timed
    for f in frames:
        img = decode_image((Path(root) / f["image"]).read_bytes())
        if img is None:
            raise ValueError(f"not a picture: {f['image']}")
        t = time.perf_counter()
        boxes, scores = detector.detect(img, EVAL_CONF)
        ms.append((time.perf_counter() - t) * 1000)
        images.append((boxes, scores, np.array([[b[k] for k in ("x1", "y1", "x2", "y2")] for b in f["boxes"]]).reshape(-1, 4)))
        sizes.append([b["size"] for b in f["boxes"]])
    return dict(frames=len(frames), real_boxes=sum(len(s) for s in sizes), map50=ap50(images),
                recall_at_show_conf=recall_by_size(images, sizes, SHOW_CONF), show_conf=SHOW_CONF,
                ms_per_frame_median=float(np.median(ms)) if ms else None)


def cpu_name():
    for line in Path("/proc/cpuinfo").read_text().splitlines():
        if line.startswith("model name"):
            return line.split(":")[1].strip()
    return platform.processor()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--class-name", default="obstacle", help="only for .pt files; use 'boat' for the COCO model")
    p.add_argument("--imgsz", type=int, default=640, help="only for .pt files; use the size it was trained with")
    p.add_argument("--split", default="splits/split_b.json")
    p.add_argument("--part", default="val", choices=["train", "val", "test"])
    p.add_argument("--labels", default="data/labels.json")
    p.add_argument("--root", default="data/modd2/frames")
    p.add_argument("--threads", type=int, default=0)
    p.add_argument("--out")
    a = p.parse_args()
    det = TorchDetector(a.model, a.class_name, a.threads, a.imgsz) if a.model.endswith(".pt") else Detector(a.model, a.threads)
    wanted = set(json.loads(Path(a.split).read_text())["images"][a.part])
    frames = [f for f in json.loads(Path(a.labels).read_text()) if f["image"] in wanted]
    if len(frames) != len(wanted):
        raise SystemExit(f"split asks for {len(wanted)} images, labels have {len(frames)} of them")
    result = dict(model=det.info, split=a.split, part=a.part, threads=a.threads, cpu=cpu_name(), **evaluate(det, frames, a.root))
    print(json.dumps(result, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(result, indent=1) + "\n")
