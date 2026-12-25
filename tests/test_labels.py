"""SYNTHETIC DATA: these label files are made up here, in the same shape as the real MODD2 files."""
import cv2
import numpy as np
import pytest
from scipy.io import savemat

from boatdet.labels import H0, W0, clean_box, convert, land_mask, read_frame, wanted

EDGE = [[1, 400], [W0, 400]]  # flat water edge at y = 400


def write(path, obstacles, edge=EDGE):
    path.parent.mkdir(parents=True, exist_ok=True)
    savemat(path, dict(annotations=dict(sea_edge=np.array(edge, float), obstacles=np.array(obstacles, float).reshape(-1, 4) if obstacles else np.zeros((0, 0)))))
    return path


def test_width_and_height_become_corners_in_the_small_picture(tmp_path):
    boxes, problems = read_frame(write(tmp_path / "a.mat", [[W0 / 2, H0 / 2, W0 / 4, H0 / 4]]))
    assert problems == [] and len(boxes) == 1
    b = boxes[0]
    assert [b[k] for k in ("x1", "y1", "x2", "y2")] == pytest.approx([480, 360, 720, 540])


def test_large_touches_land_and_small_is_on_the_water(tmp_path):
    boxes, _ = read_frame(write(tmp_path / "a.mat", [[100, 380, 50, 60], [300, 500, 20, 20]]))
    assert [b["size"] for b in boxes] == ["large", "small"]


def test_water_edge_with_infinite_points_is_still_used():
    mask = land_mask([[1, 400], [np.inf, np.nan], [W0, 400]])
    assert mask[100, 600] == 1 and mask[600, 600] == 0


def test_bad_boxes_are_reported(tmp_path):
    assert clean_box(400.6, 552.2, 0, 0) == (None, "smaller than 1 pixel")
    assert clean_box(-1, 10, 21, 5) == ((0.0, 10, 20, 15), "clipped to the picture")
    boxes, problems = read_frame(write(tmp_path / "a.mat", [[400, 500, 0, 0], [10, 500, 20, 20]]))
    assert len(boxes) == 1 and problems[0]["problem"] == "smaller than 1 pixel"


def test_same_box_twice_counts_once(tmp_path):
    boxes, problems = read_frame(write(tmp_path / "a.mat", [[10, 500, 20, 20], [10, 500, 20, 20], [11, 500, 20, 20]]))
    assert len(boxes) == 2 and [p["problem"] for p in problems] == ["the same box twice"]


def test_empty_frame(tmp_path):
    assert read_frame(write(tmp_path / "a.mat", [])) == ([], [])


def test_which_frames_we_use():
    seq = "kope67-00-00000100-00000200"
    assert [n for n in range(100, 115) if wanted(seq, n)] == [102, 107, 112]


def test_same_frame_in_two_sequences_is_an_error(tmp_path):
    for seq in ("kope67-00-00000100-00000200", "kope67-00-00000200-00000300"):
        write(tmp_path / "annotations/x" / seq / "ground_truth/00000200L.mat", [])
        (tmp_path / "frames" / seq / "images").mkdir(parents=True)
        cv2.imwrite(str(tmp_path / "frames" / seq / "images/00000200L.jpg"), np.zeros((720, 960, 3), np.uint8))
    with pytest.raises(ValueError, match="already in another sequence"):
        convert(tmp_path)
