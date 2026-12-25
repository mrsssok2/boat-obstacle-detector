"""Read the MODD2 labels and turn them into one simple JSON list.

MODD2 has one .mat file per frame with 'obstacles' (rows x, y, width, height in a 1278x958 picture) and
'sea_edge' (points along the edge of the water). We use every 5th left-camera frame, saved at 960x720.

Usage: python -m boatdet.labels data/modd2 data/labels.json
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.io import loadmat

W0, H0 = 1278, 958  # size in the dataset
W, H = 960, 720     # size we store and use
STEP, FIRST = 5, 2  # use frames 2, 7, 12... of a sequence. Not frame 0: its labels are often missing (docs/DATA_NOTES.md)


def frame_number(name):
    """'.../00004500L.jpg' -> 4500"""
    return int(Path(name).stem.rstrip("LR"))


def wanted(seq, number):
    """Is this one of the frames we use? The third part of a sequence name is its first frame number."""
    return (number - int(seq.split("-")[2])) % STEP == FIRST


def land_mask(sea_edge):
    """Picture-sized mask: 1 above the water edge, 0 on the water. Same rule as the dataset's own filter_obstacles.m."""
    e = np.asarray(sea_edge, float).reshape(-1, 2)
    e = e[np.isfinite(e).all(axis=1)]
    points = np.vstack([[1, 1], np.clip(e, [1, -np.inf], [W0, H0]), [W0, 1]])
    mask = np.zeros((H0, W0), np.uint8)
    cv2.fillPoly(mask, [np.round(points - 1).astype(np.int32)], 1)
    return mask


def clean_box(x, y, w, h):
    """x, y, width, height -> (x1, y1, x2, y2) inside the picture, or None, plus the problem if there is one."""
    if not np.all(np.isfinite([x, y, w, h])):
        return None, "not a number"
    if w < 1 or h < 1:
        return None, "smaller than 1 pixel"
    box = (max(0.0, x), max(0.0, y), min(float(W0), x + w), min(float(H0), y + h))
    if box[2] <= box[0] or box[3] <= box[1]:
        return None, "fully outside the picture"
    return box, (None if box == (x, y, x + w, y + h) else "clipped to the picture")


def read_frame(mat_path):
    """One label file -> (boxes in 960x720 pixels, problems). large = touches land or sky, small = fully on the water."""
    a = loadmat(mat_path)["annotations"][0, 0]
    rows = np.asarray(a["obstacles"], float)
    if rows.size == 0:
        return [], []
    if rows.ndim != 2 or rows.shape[1] != 4:
        raise ValueError(f"{mat_path}: expected rows of 4 numbers, got shape {rows.shape}")
    land, boxes, problems = land_mask(a["sea_edge"]), [], []
    rows = rows.tolist()
    for i, row in enumerate(rows):
        if row in rows[:i]:  # the same box twice: nobody could find both, so the second would always count as missed
            problems.append(dict(box=row, problem="the same box twice"))
            continue
        box, problem = clean_box(*row)
        if problem:
            problems.append(dict(box=row, problem=problem))
        if box:
            x1, y1, x2, y2 = box
            touches = land[int(y1):int(np.ceil(y2)), int(x1):int(np.ceil(x2))].any()
            boxes.append(dict(x1=x1 * W / W0, y1=y1 * H / H0, x2=x2 * W / W0, y2=y2 * H / H0, size="large" if touches else "small"))
    return boxes, problems


def convert(root):
    """All fetched pictures under root -> (list of frames, list of problems)."""
    root, out, problems, seen = Path(root), [], [], set()
    mats = {(p.parts[-3], frame_number(p.name)): p for p in (root / "annotations").rglob("*.mat")}
    for img in sorted((root / "frames").glob("*/images/*L.jpg")):
        seq, number = img.parts[-3], frame_number(img.name)
        key = (recording(seq), number)
        if key in seen:
            raise ValueError(f"{img}: the same frame is already in another sequence")
        seen.add(key)
        boxes, bad = read_frame(mats[seq, number])
        problems += [dict(seq=seq, frame=number, **b) for b in bad]
        out.append(dict(seq=seq, frame=number, image=str(img.relative_to(root / "frames")), width=W, height=H, boxes=boxes))
    if not out:
        raise FileNotFoundError(f"no pictures under {root}/frames: run scripts/fetch_modd2.py first")
    return out, problems


def recording(seq):
    """'kope67-00-00004500-00005050' -> 'kope67-00'"""
    return "-".join(seq.split("-")[:2])


if __name__ == "__main__":
    frames, problems = convert(sys.argv[1])
    Path(sys.argv[2]).write_text(json.dumps(frames))
    print(f"{len(frames)} frames, {sum(len(f['boxes']) for f in frames)} boxes, {len(problems)} problem boxes")
    for p in problems:
        print("  ", p)
