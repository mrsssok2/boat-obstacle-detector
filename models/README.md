# Model

`model.onnx` is model B: YOLO11n from Ultralytics, first trained on COCO, then by us on the training sequences of Split B (MODD2). One class: "obstacle". Input 640x640.

- Test mAP50 on Split B: 0.755 (0.625 with another random seed). See `results/README.md`.
- Use it only for pictures like MODD2. It does not work well on other cameras and coasts.
- Licence: AGPL-3.0, because it comes from Ultralytics YOLO11n.
