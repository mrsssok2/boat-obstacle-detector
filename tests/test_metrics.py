import numpy as np
import pytest

from boatdet.metrics import ap50, iou_matrix, recall_by_size

A, B, FAR = [0, 0, 10, 10], [20, 20, 30, 30], [100, 100, 110, 110]


def test_iou_by_hand():
    # Two 10x10 boxes shifted by 5: shared 50, joined 150.
    assert iou_matrix([A], [[5, 0, 15, 10]])[0, 0] == pytest.approx(1 / 3)


def test_ap_by_hand():
    assert ap50([([A, B], [.9, .8], [A, B])]) == pytest.approx(1.0)
    assert ap50([([], [], [A])]) == 0.0
    # One of two found, no mistakes: precision 1 up to recall 0.5 = 51 of the 101 points.
    assert ap50([([A], [.9], [A, B])]) == pytest.approx(51 / 101)
    # The same box found twice: the second one is a false alarm, but it comes after full recall.
    assert ap50([([A, A], [.9, .8], [A])]) == pytest.approx(1.0)
    # A false alarm on an EMPTY image, scored first, halves the precision.
    assert ap50([([FAR], [.95], []), ([A], [.9], [A])]) == pytest.approx(0.5)


def test_recall_by_size():
    images = [([A, B], [.9, .1], [A, B])]
    assert recall_by_size(images, [["large", "small"]], conf=0.25) == {"large": 1.0, "small": 0.0}


def test_same_answer_as_pycocotools():
    """Random boxes, scored by our code and by the standard tool."""
    pytest.importorskip("pycocotools")
    from pycocotools.coco import COCO
    from pycocotools.cocoeval import COCOeval
    rng = np.random.default_rng(0)
    images, anns, dets = [], [], []
    for i in range(1, 61):
        xy = rng.uniform(0, 400, (rng.integers(0, 5), 2))
        g = np.hstack([xy, xy + rng.uniform(20, 90, xy.shape)])
        d = np.vstack([g + rng.normal(0, 7, g.shape), np.tile([5, 5, 40, 40], (rng.integers(0, 3), 1)) + rng.uniform(0, 300)]).reshape(-1, 4)
        d = np.hstack([np.minimum(d[:, :2], d[:, 2:]), np.maximum(d[:, :2], d[:, 2:])])  # noise can turn a box inside out
        s = rng.uniform(0, 1, len(d))
        images.append((d, s, g))
        wh = lambda b: [float(b[0]), float(b[1]), float(b[2] - b[0]), float(b[3] - b[1])]
        anns += [dict(id=len(anns) + 1 + k, image_id=i, category_id=1, bbox=wh(b), area=wh(b)[2] * wh(b)[3], iscrowd=0) for k, b in enumerate(g)]
        dets += [dict(image_id=i, category_id=1, bbox=wh(b), score=float(c)) for b, c in zip(d, s)]
    coco = COCO()
    coco.dataset = dict(images=[dict(id=i) for i in range(1, 61)], annotations=anns, categories=[dict(id=1)])
    coco.createIndex()
    e = COCOeval(coco, coco.loadRes(dets), "bbox")
    e.evaluate(), e.accumulate(), e.summarize()
    assert 0.1 < e.stats[1] < 0.99  # the example is not trivially easy or empty
    assert ap50(images) == pytest.approx(e.stats[1], abs=1e-6)
