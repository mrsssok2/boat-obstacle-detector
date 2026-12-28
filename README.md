# Boat obstacle detector

Walkthrough video: https://drive.google.com/file/d/1aqhrfdQpCecAmSK6ZUXAQq5F5U3HFDPp/view?usp=sharing

Finds obstacles on the water in a photo or a short clip. Runs on your own computer, CPU only.

## Run
```
docker compose up
```
Open http://localhost:8080 and upload a file from `samples/`. The first start builds the image and needs internet. Example call and answer (numbers shortened):
```
curl -F file=@samples/koper_buoy.jpg "http://localhost:8080/detect?conf=0.25"
{"model":"yolo11n-modd2-split-b","width":1280,"height":853,"conf":0.25,
 "boxes":[{"x1":1209.6,"y1":536.9,"x2":1229.0,"y2":562.9,"score":0.505}]}
```

## Results
| MODEL | SPLIT | MAP50 | MS PER FRAME (CPU) |
|---|---|---|---|
| **Model B, ONNX (the number for a customer)** | B: whole sequences kept out of training | **0.755** | 95 |
| Model B, PyTorch | B | 0.755 | 145 |
| COCO baseline, "boat" class, no training | B | 0.365 | 174 |
| Model A, PyTorch | A: random frames | 0.831 | 161 |

Computer: Intel Core i5-13420H laptop, WSL2 Ubuntu, 1 CPU thread, all four measured in turns on 28 December. The times are rough: the laptop was on battery, and the three PyTorch rows are nearly the same network, so their differences are noise. On 25 December ONNX took 78 ms. It gives the same boxes as PyTorch and needs about a third less time.

**Why A scores higher:** Split A tests on random frames, so its test frames are near-copies of training frames and the score is too high. Split B tests on whole sequences the model never saw. On the same 133 frames, A scores 0.99 and B 0.74, so the difference is the leak. I would give a customer the Split B number: about 0.6 to 0.75 mAP50.

**What the COCO baseline never finds:** obstacles under 8 pixels high (0 of 1,931, confidence 0.25, all our frames). COCO also has no class for buoys.

## Data
**MODD2** [1], from the same lab as MODD, whose server is down. RSKD Labs allowed this. Left camera, every 5th frame, shrunk to 960x720. One training run took 14 to 50 minutes on a free Colab T4.

**Odd things:** the first frame of many sequences has no labels, although obstacles are visible, so we start at the 3rd frame. Boats in a harbour are often not labelled, so finding one counts as a false alarm.

## One decision and what it cost
Input size **640 instead of 960**, chosen on validation only. 960 was not better there (mAP50 0.483 against 0.520) and needs 2.6 times the CPU time. **The cost:** on validation 960 found 70 of the 74 small boxes, 640 found 66.

## What still fails
- **Other cameras and coasts.** On 75 free photos from the internet the model drew a box in only 26, and several were wrong. The samples were picked to look like MODD2, so they look better than average. `samples/failure_sailboat.jpg` is an honest failure.
- **Missed obstacles and false alarms.** See the five failures below.

## Licence
The model comes from **Ultralytics YOLO11 (AGPL-3.0)**, so this repo is AGPL-3.0 too: see `LICENSE`. Sample photos are CC0: see `docs/screenshots/CREDITS.md`. What AI wrote: `docs/AI_USE.md`.

[1] B. Bovcon, R. Mandeljc, J. Perš, M. Kristan: Stereo obstacle detection for unmanned surface vehicles by IMU-assisted semantic segmentation. Robotics and Autonomous Systems 104, 1-13, 2018.

# More details

## Five failures
Model B (ONNX) on the Split B test set, confidence 0.25. The pictures are only in the video, because we found no licence for MODD2 that allows sharing them.

| # | Sequence | Frame | Type | Label | Model |
|---|---|---|---|---|---|
| 1 | `kope75-00-00013780-00014195` | 13817 | Missed | rubber boat with a person, 322x159 px | no box on it |
| 2 | `kope75-00-00013780-00014195` | 14147 | Missed | white motorboat, 166x58 px | no box in the frame |
| 3 | `kope82-00-00012030-00012700` | 12182 | Missed | dark buoy, 16x24 px | no box on it |
| 4 | `kope82-00-00012030-00012700` | 12422 | False alarm | nothing | a box on the far shore (0.67) and one on the water |
| 5 | `kope75-00-00013780-00014195` | 14177 | Bad box | motorboat at the picture edge, 99x70 px | 44x28 px box on one part (0.40, IoU 0.15) |

1. kope75, frame 13817 (missed): The model missed the large, close rubber boat with a person, but found a small boat far away. Probably because big, close boats are rare in training: at 960x720, half of the training boxes are under 8.4 px tall and only 3% are 100 px or taller. Fix: more training images of close boats and stronger zoom-in augmentation; a box does exist at confidence 0.185, so a lower slider also finds it.
2. kope75, frame 14147 (missed): The model finds this white motorboat in all 30 frames from 13942 to 14087 while it is far away, but misses it in 15 of the 17 frames between 14092 and 14172, once it comes closer (from about 120 px wide). Probably because large, close boats are rare in training (only 2% of training boxes are 120 px or wider). Fix: more close-range boat examples and stronger zoom-in augmentation; tracking could also carry the box over from the frames where the boat was still far.
3. kope82, frame 12182 (missed): The model missed a small dark buoy (16x24 px) in front of a dark pier wall, in a backlit scene. Probably because a dark object on a dark background has very low contrast. Fix: more examples of dark objects near walls, stronger brightness changes and contrast augmentation (contrast changes were almost never used in training: a 1% chance per image).
4. kope82, frame 12422 (false alarm): The model boxed bright spots on the far shore (score 0.67), which probably look like a small white boat; it boxes the same spots in several frames. Fix: add such shore scenes as "no object" training examples (hard negatives). A water-line filter could only drop boxes completely above the water line, because 82% of the test labels touch or cross it, and the product cannot find that line yet.
5. kope75, frame 14177 (bad box): The motorboat is cut off by the left edge of the picture, and the model boxed only its back part (IoU 0.15). Probably because objects cut by a side edge are rare in training (only 3% of training boxes touch a side edge). Fix: stronger edge-cropping augmentation (mosaic already cuts some objects at edges) and more examples of boats entering or leaving the frame.

## How it works
One request for a picture:

```mermaid
flowchart LR
    A["Web page<br/>Detect button"] -->|picture| B["nginx gateway"]
    B --> C["FastAPI service<br/>POST /detect"]
    C --> D["ONNX detector<br/>on the CPU"]
    D -->|boxes as JSON| E["Page draws the boxes"]
    S["Confidence slider"] -->|which boxes to show| E
```

How the model was made:

```mermaid
flowchart LR
    A["MODD2"] --> B["Every 5th frame"]
    B --> C["Split B<br/>whole sequences held out"]
    C --> D["Train YOLO11n<br/>on Colab"]
    D --> E["Export to ONNX"]
```

## API
| Address | What it does |
|---|---|
| `POST /detect` | picture -> boxes `x1, y1, x2, y2, score` |
| `POST /detect/video` | clip up to 20 s -> boxes per frame and a link to the clip with boxes |
| `GET /health` | model name, version, ready or not |

Other port: `PORT=9000 docker compose up`. Clips are checked one at a time. The slider is live only for photos.

## More about the results
- **A and B on the same 133 pictures:** A gets 0.99 and B 0.74 (rough, only 134 boxes). This shows how much A gains from having seen neighbouring frames.
- **960 or 640:** the difference in mAP50 is as small as changing the seed. Speed was the strong reason.
- **False alarms:** 174 in the 439 test frames at confidence 0.25, mostly in the two harbour sequences (kope82).
- All tables and seeds: `results/README.md`. All decisions: `docs/DECISIONS.md`. More odd things: `docs/DATA_NOTES.md`. Sequences and frames of each split: `splits/`.

## Training and tests
Training: `notebooks/train_colab.ipynb` (with its output) and `results/training/`. Tests: `pip install -r requirements-dev.txt`, then `python -m pytest`. One test proves that the API gives the same boxes as the evaluation script.

We found no licence for MODD2, only a request to cite the papers. No MODD2 pictures are in this repo.
