"""Read MODD gt.mat files and turn them into one simple JSON list.

ASSUMPTION (written before the real data was available, check it on the first real file):
gt.mat has 'largeobjects' and 'smallobjects', each a cell array with one cell per frame,
and each cell is empty or has one row x1,y1,x2,y2 per box. Anything else raises an error.

Usage: python -m boatdet.labels data/raw/modd data/labels.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

SIZES = {"largeobjects": "large", "smallobjects": "small"}
W, H = 640, 480


def cell_to_boxes(cell):
    """One frame's cell -> list of [x1, y1, x2, y2]. An empty cell -> []."""
    a = np.asarray(cell, dtype=float)
    if a.size == 0:
        return []
    if a.ndim != 2 or a.shape[1] != 4:
        raise ValueError(f"expected rows of 4 numbers, got shape {a.shape}")
    return a.tolist()


def read_gt(mat_path):
    """gt.mat -> one list of boxes per frame; each box is {x1, y1, x2, y2, size}."""
    mat = loadmat(mat_path)
    frames = None
    for key, size in SIZES.items():
        if key not in mat:
            raise KeyError(f"{mat_path}: no '{key}', found {[k for k in mat if k[0] != '_']}")
        if mat[key].dtype != object:
            raise ValueError(f"{mat_path}: '{key}' is not a cell array")
        cells = mat[key].ravel()
        if frames is None:
            frames = [[] for _ in cells]
        if len(cells) != len(frames):
            raise ValueError(f"{mat_path}: large and small lists have different lengths")
        for boxes, cell in zip(frames, cells):
            for x1, y1, x2, y2 in cell_to_boxes(cell):
                boxes.append(dict(x1=x1, y1=y1, x2=x2, y2=y2, size=size))
    return frames


def clean_box(b, w=W, h=H):
    """Return (usable box or None, problem or None). Never hides a fix: the caller reports every problem."""
    v = [b["x1"], b["y1"], b["x2"], b["y2"]]
    if not np.all(np.isfinite(v)):
        return None, "not a number"
    if b["x2"] <= b["x1"] or b["y2"] <= b["y1"]:
        return None, "zero or negative size"
    c = dict(b, x1=max(0.0, b["x1"]), y1=max(0.0, b["y1"]), x2=min(float(w), b["x2"]), y2=min(float(h), b["y2"]))
    if c["x2"] <= c["x1"] or c["y2"] <= c["y1"]:
        return None, "fully outside the image"
    return c, ("clipped to the image" if c != b else None)


def convert(root):
    """All sequences under root -> (list of frames, list of problems)."""
    root, out, problems = Path(root), [], []
    mats = sorted(root.rglob("gt.mat"))
    if not mats:
        raise FileNotFoundError(f"no gt.mat under {root}")
    for mat in mats:
        seq = mat.parent.name
        images = sorted(p for p in (mat.parent / "images").iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
        gt = read_gt(mat)
        if len(images) != len(gt):
            # Do not guess which frame a label belongs to: a shift by one would spoil every box.
            raise ValueError(f"{seq}: {len(images)} images but {len(gt)} label entries")
        for i, (img, boxes) in enumerate(zip(images, gt)):
            good = []
            for b in boxes:
                c, problem = clean_box(b)
                if problem:
                    problems.append(dict(seq=seq, frame=i, box=b, problem=problem))
                if c:
                    good.append(c)
            out.append(dict(seq=seq, frame=i, image=str(img.relative_to(root)), boxes=good))
    return out, problems


if __name__ == "__main__":
    frames, problems = convert(sys.argv[1])
    Path(sys.argv[2]).write_text(json.dumps(frames))
    print(f"{len(frames)} frames, {sum(len(f['boxes']) for f in frames)} boxes, {len(problems)} problem boxes")
    for p in problems[:20]:
        print("  ", p)
