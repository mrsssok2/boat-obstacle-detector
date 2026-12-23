"""mAP50 in plain numpy. We have one class, so mAP50 is simply AP50 of 'obstacle'.

Boxes are arrays of rows x1,y1,x2,y2. A detection is right if it overlaps a real box with IoU >= 0.5
and that real box is not already taken by a better-scored detection.
"""
import numpy as np


def iou_matrix(a, b):
    """IoU (shared area / joined area) of every box in a with every box in b."""
    a, b = np.reshape(a, (-1, 4)).astype(float), np.reshape(b, (-1, 4)).astype(float)
    left_top = np.maximum(a[:, None, :2], b[None, :, :2])
    right_bottom = np.minimum(a[:, None, 2:], b[None, :, 2:])
    shared = np.clip(right_bottom - left_top, 0, None).prod(axis=2)
    area = lambda x: (x[:, 2] - x[:, 0]) * (x[:, 3] - x[:, 1])
    return shared / np.maximum(area(a)[:, None] + area(b)[None] - shared, 1e-9)


def match_image(dets, scores, gts, iou_thr=0.5):
    """For one image: which real box each detection hits (-1 = none). Best score chooses first."""
    hit = np.full(len(dets), -1)
    if len(dets) == 0 or len(gts) == 0:
        return hit
    iou = iou_matrix(dets, gts)
    for d in np.argsort(-np.asarray(scores), kind="stable"):
        g = int(np.argmax(iou[d]))
        if iou[d, g] >= iou_thr:
            hit[d] = g
            iou[:, g] = -1  # this real box is taken
    return hit


def ap50(images):
    """images: list of (dets, scores, gts). Returns AP at IoU 0.5 with the 101 recall points COCO uses."""
    n_gt = sum(len(g) for _, _, g in images)
    if n_gt == 0:
        return float("nan")
    scores = np.concatenate([np.asarray(s, float) for _, s, _ in images])
    right = np.concatenate([match_image(d, s, g) >= 0 for d, s, g in images])
    right = right[np.argsort(-scores, kind="stable")]
    if len(right) == 0:
        return 0.0
    tp = np.cumsum(right)
    recall = tp / n_gt
    precision = tp / np.arange(1, len(right) + 1)
    precision = np.maximum.accumulate(precision[::-1])[::-1]  # remove dips: best precision at this recall or higher
    at = np.searchsorted(recall, np.linspace(0, 1, 101), side="left")
    return float(np.mean([precision[i] if i < len(precision) else 0.0 for i in at]))


def recall_by_size(images, sizes, conf):
    """Share of large and of small real boxes that are found when only detections with score >= conf count."""
    found, total = {"large": 0, "small": 0}, {"large": 0, "small": 0}
    for (d, s, g), size in zip(images, sizes):
        keep = np.asarray(s, float) >= conf
        hits = set(match_image(np.reshape(d, (-1, 4))[keep], np.asarray(s, float)[keep], g).tolist())
        for i, z in enumerate(size):
            total[z] += 1
            found[z] += i in hits
    return {z: (found[z] / total[z] if total[z] else float("nan")) for z in total}
