"""SYNTHETIC DATA. Checks the files we give to Ultralytics. No training happens here."""
import json

import pytest

from scripts.train import find_root, prepare, yolo_line


def test_yolo_line_by_hand():
    # Box from (0,0) to (320,240) in a 640x480 picture: centre at a quarter, size a half.
    assert yolo_line(dict(x1=0, y1=0, x2=320, y2=240), 640, 480) == "0 0.250000 0.250000 0.500000 0.500000"


def test_prepare_never_gives_test_images_to_training(tmp_path):
    names = [f"01/images/{i}.jpg" for i in range(3)]
    for n in names:
        path = tmp_path / "data/modd" / n
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    box = dict(x1=0, y1=0, x2=320, y2=240, size="large")
    (tmp_path / "labels.json").write_text(json.dumps([dict(image=n, width=640, height=480, boxes=[box] if i else []) for i, n in enumerate(names)]))
    (tmp_path / "split.json").write_text(json.dumps(dict(images=dict(train=names[:1], val=names[1:2], test=names[2:]))))
    root = find_root(tmp_path, names[0])
    assert root == tmp_path / "data/modd"
    yaml = prepare(tmp_path / "labels.json", tmp_path / "split.json", root, tmp_path / "work")
    everything = yaml.read_text() + "".join(p.read_text() for p in yaml.parent.glob("*.txt"))
    assert names[0] in everything and names[1] in everything and names[2] not in everything
    assert (root / "01/labels/0.txt").read_text() == ""
    assert (root / "01/labels/1.txt").read_text().startswith("0 0.25")
    assert not (root / "01/labels/2.txt").exists()
    with pytest.raises(FileNotFoundError):
        find_root(tmp_path, "99/images/0.jpg")
