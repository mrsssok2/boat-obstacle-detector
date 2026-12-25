"""Train YOLO11n on one split. Runs on Google Colab (GPU), NOT on the laptop.

Usage: python scripts/train.py --split b --imgsz 640 --epochs 100 --root FOLDER_WITH_SEQUENCES --out DRIVE_FOLDER
Run the same command again after a disconnect: it continues from the last saved epoch.
"""
import argparse
import json
import os
from pathlib import Path

# The same for every run, so only the split (or the image size) differs.
# plots=False: training plots show dataset pictures, and MODD2 has no licence that lets us publish them.
SETTINGS = dict(patience=20, batch=16, deterministic=True, workers=2, plots=False)


def find_root(folder, image):
    """The folder that the image paths in labels.json start from."""
    for hit in sorted(Path(folder).rglob(Path(image).name)):
        if hit.as_posix().endswith("/" + image):
            return Path(hit.as_posix()[:-len(image) - 1])
    raise FileNotFoundError(f"{image} not found under {folder}")


def yolo_line(b, w, h):
    """x1,y1,x2,y2 in pixels -> class, centre x, centre y, width, height, all as a share of the picture."""
    return f"0 {(b['x1'] + b['x2']) / 2 / w:.6f} {(b['y1'] + b['y2']) / 2 / h:.6f} {(b['x2'] - b['x1']) / w:.6f} {(b['y2'] - b['y1']) / h:.6f}"


def prepare(labels, split_file, root, work):
    """Write the label files and image lists Ultralytics wants. Returns the path of data.yaml.
    Only train and val are listed: training never sees the test part."""
    root, work = Path(root).resolve(), Path(work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    frames = {f["image"]: f for f in json.loads(Path(labels).read_text())}
    images = json.loads(Path(split_file).read_text())["images"]
    lines = [f"path: {work}"]
    for part in ("train", "val"):
        for name in images[part]:
            txt = (root / name.replace("/images/", "/labels/")).with_suffix(".txt")  # where Ultralytics looks
            txt.parent.mkdir(exist_ok=True)
            txt.write_text("\n".join(yolo_line(b, frames[name]["width"], frames[name]["height"]) for b in frames[name]["boxes"]))   # empty file = no obstacles
        (work / f"{part}.txt").write_text("\n".join(str(root / n) for n in images[part]) + "\n")
        lines.append(f"{part}: {part}.txt")
    (work / "data.yaml").write_text("\n".join(lines + ["names:", "  0: obstacle"]) + "\n")
    return work / "data.yaml"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=["a", "b"], required=True)
    p.add_argument("--imgsz", type=int, choices=[640, 960], required=True)
    p.add_argument("--epochs", type=int, required=True)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--timing", action="store_true", help="short run, only to measure minutes per epoch")
    p.add_argument("--root", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    import torch
    if not torch.cuda.is_available():
        raise SystemExit("No GPU. In Colab: Runtime > Change runtime type > T4 GPU. Do not train on the laptop.")
    os.environ.setdefault("YOLO_AUTOINSTALL", "false")
    from ultralytics import YOLO

    split_file = f"splits/split_{a.split}.json"
    first = json.loads(Path(split_file).read_text())["images"]["train"][0]
    data = prepare("data/labels.json", split_file, find_root(a.root, first), f"data/yolo_{a.split}")
    name = f"timing_{a.imgsz}" if a.timing else f"{a.split}_{a.imgsz}_seed{a.seed}"
    run = Path(a.out) / name
    if (run / "DONE").exists():
        raise SystemExit(f"{name} is already finished")
    if (run / "weights/last.pt").exists():
        print(f"continuing {name}")
        YOLO(run / "weights/last.pt").train(resume=True)
    else:
        YOLO("yolo11n.pt").train(data=str(data), imgsz=a.imgsz, epochs=a.epochs, seed=a.seed, project=a.out, name=name, exist_ok=True, **SETTINGS)
    (run / "DONE").write_text("finished\n")
