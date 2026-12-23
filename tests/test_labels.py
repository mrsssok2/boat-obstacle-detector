"""SYNTHETIC DATA: these gt.mat files are made up here. They test our reading code, not the real MODD files."""
import cv2
import numpy as np
import pytest
from scipy.io import savemat

from boatdet.labels import clean_box, convert, read_gt


def cells(*items):
    a = np.empty((1, len(items)), dtype=object)
    for i, x in enumerate(items):
        a[0, i] = np.array(x, dtype=float).reshape(-1, 4) if x else np.zeros((0, 0))
    return a


def make_seq(root, name, large, small, n_images):
    (root / name / "images").mkdir(parents=True)
    for i in range(n_images):
        cv2.imwrite(str(root / name / "images" / f"{i + 1:08d}.jpg"), np.zeros((480, 640, 3), np.uint8))
    savemat(root / name / "gt.mat", dict(largeobjects=large, smallobjects=small))


def test_reads_both_sizes_and_empty_frames(tmp_path):
    make_seq(tmp_path, "01", cells([[10, 20, 30, 40]], [], [[1, 2, 3, 4], [5, 6, 7, 8]]), cells([], [], [[9, 9, 12, 12]]), 3)
    frames, problems = convert(tmp_path)
    assert [len(f["boxes"]) for f in frames] == [1, 0, 3]
    assert frames[0]["boxes"][0] == dict(x1=10, y1=20, x2=30, y2=40, size="large")
    assert frames[2]["boxes"][2]["size"] == "small"
    assert problems == []


def test_image_and_label_count_must_agree(tmp_path):
    make_seq(tmp_path, "01", cells([], []), cells([], []), 3)
    with pytest.raises(ValueError, match="3 images but 2"):
        convert(tmp_path)


def test_wrong_shape_is_an_error_not_a_guess(tmp_path):
    bad = np.empty((1, 1), dtype=object)
    bad[0, 0] = np.ones((4, 2))
    savemat(tmp_path / "gt.mat", dict(largeobjects=bad, smallobjects=cells([])))
    with pytest.raises(ValueError, match="rows of 4"):
        read_gt(tmp_path / "gt.mat")


def test_clean_box_reports_every_fix():
    box = lambda *v: dict(zip(("x1", "y1", "x2", "y2"), map(float, v)), size="large")
    assert clean_box(box(1, 1, 5, 5)) == (box(1, 1, 5, 5), None)
    assert clean_box(box(-3, 1, 700, 5)) == (box(0, 1, 640, 5), "clipped to the image")
    assert clean_box(box(5, 5, 5, 9))[0] is None
    assert clean_box(box(650, 5, 660, 9))[0] is None
