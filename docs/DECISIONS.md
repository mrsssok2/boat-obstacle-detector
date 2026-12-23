# Decisions

Every decision was made by me (Mahadev) from 2-3 options that the AI offered.
The "why" lines are drafts written by the AI from the trade-offs. I must check that each one is really my reason.

## 1. Model: YOLO11n (2026-12-23)
- **Options:** YOLO11n; YOLOX-Tiny; RF-DETR Nano.
- **I chose:** YOLO11n, for the baseline and both trainings.
- **Why:** it is very small, so it suits a CPU. Training on Colab and exporting to ONNX are simple, and time is short.
- **Cost:** its licence is AGPL-3.0. A company that puts it in a closed product must open its code or buy a licence. YOLOX is Apache-2.0 and would avoid this.

## 2. Labels: large and small objects, both count (2026-12-23)
- **Options:** both, with results also shown by size; large only; both, but drop tiny boxes.
- **I chose:** both, with recall shown for large and small.
- **Why:** a small object far away is still a danger to a boat. Showing the sizes separately tells us where the model is weak.
- **Cost:** mAP50 will be lower, because small objects are hard to find.

## 3. mAP50: our own short code (2026-12-23)
- **Options:** our own code; pycocotools; Ultralytics val.
- **I chose:** our own code (`boatdet/metrics.py`), checked against pycocotools.
- **Why:** I can explain and change every line. The check shows that it gives the same number as the standard tool.
- **Cost:** more code to look after, and a bug would be ours.

## 4. Split B: random with a rule (2026-12-23)
- **Options:** pick by hand from box counts; seeded random; seeded random with a minimum-boxes rule.
- **I chose:** random with a rule: 8 train, 2 validation and 2 test sequences. Draw again until validation and test each hold a minimum share of the large and of the small boxes.
- **Why:** many frames are empty, so a plain random test set could have almost no boxes. Nobody picks easy sequences by hand, and the seed makes it repeatable.
- **Cost:** one more number to defend. The minimum share is 10% for now. The AI set this default and **I still need to confirm it**.

## 5. Use every 3rd frame (2026-12-23)
- **Options:** every 5th (about 890 frames); every 4th (about 1,110); every 3rd (about 1,480).
- **I chose:** every 3rd.
- **Why:** small obstacles are rare, so we want more examples.
- **Cost:** longer training. Split A also has more near-copies between train and test, so its score may look even better than it should.

## 6. While the dataset server is down: build the rest first (2026-12-23)
- **Options:** try another network; only keep retrying; ask RSKD Labs.
- **I chose:** I tried my network, a VPN and Colab (all timed out) and emailed RSKD Labs. We retry every 30 minutes and build everything that does not need the data.
- **Why:** the deadline is 26 December, so waiting would waste time.
- **Cost:** the label reader is based on an assumption about `gt.mat`. We must check it on the first real file.
