"""Tests of the API with the real ONNX model and the sample files."""
from pathlib import Path

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from boatdet.detector import Detector
from boatdet.evaluate import predict_file
from service.app import app

IMAGES = sorted(Path("samples").glob("*.jpg"))
KNOWN_FAILURE = "failure_sailboat.jpg"  # the model finds nothing here, see docs/screenshots/CREDITS.md
CLIP = Path("samples/clip.mp4")


@pytest.fixture(scope="module")
def api():
    with TestClient(app) as client:
        yield client


def post(api, path, data, **params):
    return api.post(path, files={"file": ("upload", data)}, params=params)


def rows(boxes):
    return [[b[k] for k in ("x1", "y1", "x2", "y2", "score")] for b in boxes]


@pytest.mark.parametrize("image", IMAGES, ids=lambda p: p.name)
@pytest.mark.parametrize("conf", [0.01, 0.25])
def test_api_gives_the_same_boxes_as_the_evaluation_script(api, image, conf):
    reply = post(api, "/detect", image.read_bytes(), conf=conf)
    assert reply.status_code == 200
    boxes, scores = predict_file(Detector("models"), image, conf)
    if image.name != KNOWN_FAILURE:
        assert len(boxes) > 0  # comparing two empty lists would prove nothing
    assert len(reply.json()["boxes"]) == len(boxes)
    if len(boxes):
        np.testing.assert_allclose(rows(reply.json()["boxes"]), np.hstack([boxes, scores[:, None]]), rtol=0, atol=1e-3)


def test_health(api):
    body = api.get("/health").json()
    assert body["ready"] is True and body["model"] and body["version"]


def test_video(api):
    reply = post(api, "/detect/video", CLIP.read_bytes())
    assert reply.status_code == 200
    body = reply.json()
    assert body["frame_count"] == len(body["frames"]) > 0
    assert any(f["boxes"] for f in body["frames"])
    clip = api.get(body["video_url"])
    assert clip.status_code == 200 and clip.headers["content-type"] == "video/mp4" and b"avc1" in clip.content  # avc1 = H.264


def test_too_long_clip(api, tmp_path):
    path = tmp_path / "long.avi"
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 5, (64, 48))
    for _ in range(5 * 21):
        out.write(np.zeros((48, 64, 3), np.uint8))
    out.release()
    reply = post(api, "/detect/video", path.read_bytes())
    assert reply.status_code == 400 and "longer than 20 seconds" in reply.json()["error"]


@pytest.mark.parametrize("path,data", [("/detect", b"hello"), ("/detect", b""), ("/detect/video", b"hello"), ("/detect/video", b"")])
def test_wrong_file_gets_a_clear_message(api, path, data):
    reply = post(api, path, data)
    assert reply.status_code == 400 and "Please upload" in reply.json()["error"]


def test_missing_file_bad_confidence_and_unknown_clip(api):
    assert "file" in api.post("/detect").json()["error"]
    assert "conf" in post(api, "/detect", b"x", conf=2).json()["error"]
    assert api.get("/videos/..%2f..%2fetc%2fpasswd").status_code == 404
