# Learning notes

What each file does and why. Decisions with their options are in `DECISIONS.md`.

| File | What it does |
|---|---|
| `scripts/download_modd.sh` | Downloads MODD, tries every 30 minutes, continues a half-finished file. |
| `boatdet/labels.py` | Reads each `gt.mat` and makes one JSON list: sequence, frame, image, boxes. |
| `boatdet/splits.py` | Keeps every 3rd frame and makes Split A and Split B. |
| `boatdet/metrics.py` | IoU, matching, mAP50, recall for large and small. |

## labels.py
- **It stops with an error if something is strange**, for example 3 images but 2 label entries. Guessing could shift every box by one frame.
- **`clean_box`** cuts boxes to the image and drops impossible ones, but reports each case. Those reports help us find odd things in the data.
- **Assumption, not checked yet:** one cell per frame, one row `x1,y1,x2,y2` per box.

## splits.py
- **Split A gets the same number of train, validation and test frames as Split B.** Then the only difference is how the frames were chosen, so the comparison is fair.
- **Why A should score higher:** frames next to each other look almost the same, so A is tested on scenes it has nearly seen. That is called leakage. B is tested on new scenes, like a customer's boat.

## metrics.py
- **IoU** = shared area / joined area. By hand: two 10x10 boxes shifted by 5 share 50 and join to 150, so IoU is 1/3.
- **Matching:** the detection with the best score chooses first. Each real box can be used once, so a second box on the same object is a false alarm.
- **AP50:** go down the detections from best score to worst and note precision and recall. AP is the average precision at 101 recall points, the same as COCO. With one class, mAP50 = AP50.
- **Empty frames count:** a detection there is a false alarm and lowers precision.

## Two Python environments
- `.venv` has no PyTorch and is close to what runs in Docker.
- `.venv-export` has PyTorch and Ultralytics, only for making the ONNX file.
