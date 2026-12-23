"""Export a YOLO .pt file to ONNX and write model.json next to it (what the service needs to know about the model).

Usage: .venv-export/bin/python scripts/export_onnx.py WEIGHTS.pt OUT_DIR NAME VERSION CLASS_NAME IMGSZ
"""
import json
import os
import shutil
import sys
from pathlib import Path

os.environ.setdefault("YOLO_AUTOINSTALL", "false")  # no surprise package installs
from ultralytics import YOLO  # noqa: E402

weights, out_dir, name, version, class_name, imgsz = sys.argv[1:]
out = Path(out_dir)
out.mkdir(parents=True, exist_ok=True)
model = YOLO(weights)
class_id = {v: k for k, v in model.names.items()}[class_name]  # KeyError here = wrong class name
onnx_file = model.export(format="onnx", imgsz=int(imgsz), dynamic=False, simplify=True, device="cpu")
shutil.move(onnx_file, out / "model.onnx")
info = dict(name=name, version=version, class_id=class_id, class_name=class_name, imgsz=int(imgsz), licence="AGPL-3.0 (Ultralytics)")
(out / "model.json").write_text(json.dumps(info, indent=1) + "\n")
print(info)
