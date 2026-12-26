"""The detector must find the buoy in a sample photo, in the right place."""
from pathlib import Path

from boatdet.detector import Detector
from boatdet.evaluate import predict_file

PHOTO = Path("samples/fjord_buoy.jpg")
CONF = 0.25
# Measured by eye on an enlarged photo with a pixel grid, without the model's box:
# the buoy goes from x 150 to 234 and from y 656 to 752 (without its reflection). Plus 25 pixels on each side.
LEFT, TOP, RIGHT, BOTTOM = 125, 631, 259, 777


def in_buoy_area(box):
    x1, y1, x2, y2 = box
    return LEFT < (x1 + x2) / 2 < RIGHT and TOP < (y1 + y2) / 2 < BOTTOM


def test_finds_the_buoy():
    boxes, scores = predict_file(Detector("models"), PHOTO, CONF)
    assert len(boxes) > 0
    assert (scores >= CONF).all()
    assert any(in_buoy_area(box) for box in boxes)
