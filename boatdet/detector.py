"""The detector: picture in, boxes out. onnxruntime only, no PyTorch.

The API and the evaluation script both call Detector.detect(), so they cannot give different boxes.
"""
import json
from pathlib import Path

import cv2
import numpy as np

from boatdet.metrics import iou_matrix

NMS_IOU = 0.7    # two boxes that overlap more than this are treated as the same object
MAX_BOXES = 100  # per image, the same limit COCO uses


def decode_image(data):
    """File bytes -> BGR picture, or None if the bytes are not a picture."""
    if not data:
        return None
    try:
        return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    except cv2.error:
        return None


def letterbox(img, size):
    """Shrink or grow the picture to fit a size x size square and fill the rest with grey. The shape is not stretched."""
    h, w = img.shape[:2]
    scale = min(size / w, size / h)
    new_w, new_h = max(1, round(w * scale)), max(1, round(h * scale))
    left, top = (size - new_w) // 2, (size - new_h) // 2
    square = np.full((size, size, 3), 114, np.uint8)
    square[top:top + new_h, left:left + new_w] = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
    return square, scale, left, top


def nms(boxes, scores, iou_thr=NMS_IOU):
    """Keep the best box, remove boxes that overlap it too much, repeat. Returns the kept row numbers, best first."""
    order, keep = np.argsort(-scores, kind="stable"), []
    while len(order) and len(keep) < MAX_BOXES:
        best, rest = order[0], order[1:]
        keep.append(best)
        order = rest[iou_matrix(boxes[best], boxes[rest])[0] <= iou_thr]
    return np.array(keep, dtype=int)


class Detector:
    def __init__(self, model_dir, threads=0):
        """threads=0 lets onnxruntime choose."""
        import onnxruntime as ort
        self.info = json.loads((Path(model_dir) / "model.json").read_text())
        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        self.session = ort.InferenceSession(str(Path(model_dir) / "model.onnx"), options, providers=["CPUExecutionProvider"])

    def forward(self, x):
        """Run the network: (1, 3, 640, 640) in, (1, 4 + classes, 8400) out."""
        return self.session.run(None, {self.session.get_inputs()[0].name: x})[0]

    def detect(self, img, conf):
        """BGR picture -> (boxes as rows x1,y1,x2,y2 in picture pixels, scores), best score first."""
        square, scale, left, top = letterbox(img, self.info["imgsz"])
        x = square[:, :, ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255  # BGR->RGB, colour first, 0..1
        out = self.forward(np.ascontiguousarray(x))[0].T                          # one row per candidate box
        scores = out[:, 4 + self.info["class_id"]]                                # only our class
        out, scores = out[scores >= conf], scores[scores >= conf]
        centre, half = out[:, :2], out[:, 2:4] / 2
        boxes = np.hstack([centre - half, centre + half])
        keep = nms(boxes, scores)
        boxes, scores = boxes[keep], scores[keep]
        boxes = (boxes - [left, top, left, top]) / scale                          # undo the letterbox
        h, w = img.shape[:2]
        return np.clip(boxes, 0, [w, h, w, h]), scores
