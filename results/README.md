# Results (2026-12-25)

All scores use our own mAP50 code (`boatdet/metrics.py`). Input size 640. Seed 0 is the main run; seed 1 only shows how much luck matters.

**The number for a customer is Split B: 0.755.** It comes from sequences the model never saw.

| Model | Test set | mAP50 | ms per frame, 1 CPU thread | ms per frame, 4 threads |
|---|---|---|---|---|
| **Model B, ONNX** (the one to serve) | Split B, 439 frames | **0.755** | **78** | **45** |
| Model B, PyTorch | Split B | 0.755 | 124 | 64 |
| COCO baseline, PyTorch, no training | Split B | 0.365 | 153 (warm laptop, see below) | 101 (warm) |
| Model A, PyTorch | Split A, 439 frames | 0.831 | same network as B | same network as B |

The COCO score was computed with its ONNX file; on validation, PyTorch and ONNX gave the same score.

Computer: Intel Core i5-13420H laptop, Ubuntu in WSL2, no GPU used. Median of 3 x 40 pictures. Time covers preparing the picture, the network and NMS.

**ONNX before and after:** the same 640 boxes at confidence 0.25, largest difference 0.0005 pixels. On 1 thread it needs 37% less time.

**The times are not exact.** The laptop slows down when it gets warm: the same type of network in ONNX took 78 ms at first and 98 ms a few minutes later. PyTorch and ONNX took turns, so comparing those two is fair.

## Speed again: all four models in one run (2026-12-28)
| Model | ms per frame, 1 CPU thread | 4 threads |
|---|---|---|
| Model B, ONNX | 95 | 64 |
| Model B, PyTorch | 145 | 97 |
| COCO baseline, PyTorch | 174 | 93 |
| Model A, PyTorch | 161 | 92 |

The models took turns, so no model got only the slow moments. But the times are rough: the laptop was on battery and a browser was open, and ONNX moved between 80 and 109 ms from block to block. A, B and COCO in PyTorch are nearly the same network, so their differences are noise. ONNX needed 34% less time than PyTorch here, and 37% less on 25 December. Numbers: `speed_all.json`.

An earlier run on the same day was thrown away: a heat guard had switched off the processor's turbo, and all models were almost twice as slow (ONNX 169 ms, PyTorch B 269 ms, again 37% less).

## How much is luck? (second training with seed 1)
| Model | Seed 0 | Seed 1 | Difference |
|---|---|---|---|
| B on Split B test | 0.755 | 0.625 | 0.130 |
| A on Split A test | 0.831 | 0.839 | 0.008 |

Model B changes a lot with the seed. With two runs we can only say "about 0.6 to 0.75".

## ROUGH: A and B on the same 133 pictures (only 134 boxes)
These are test frames of B that model A was not trained on. A has trained on neighbouring frames of the same sequences; B has never seen the sequences.

| Model | Seed 0 | Seed 1 |
|---|---|---|
| A | 0.992 | 0.977 |
| B | 0.736 | 0.559 |
| COCO baseline | 0.338 | - |

**What it shows:** the plain gap (0.831 - 0.755 = 0.076) looks small, because the test pictures of B are easier. On the same pictures the gap is about 0.26 for seed 0 and 0.42 for seed 1. That is the effect of having seen almost the same frames in training.

## Known problem
Model B does not generalise to other cameras and coasts. On 75 free photos from the internet it drew a box in only 26 at confidence 0.25, and several were wrong. `samples/failure_sailboat.jpg` is one failure: the COCO model finds the boat with 0.92, model B finds nothing.

Files: `test_*.json` (scores), `speed_*.json` (times), `training/` (curves and settings), `baseline_coco_640.json`.
Repeat: `scripts/predict_all.py`, `scripts/score_saved.py`, `scripts/measure_speed.py`.
