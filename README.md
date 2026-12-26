# Boat obstacle detector

Finds obstacles on the water in a picture or a short clip. Runs on your own computer, CPU only.

> Draft: not final yet.

## Run
```
docker compose up
```
Then open http://localhost:8080 and upload a file from `samples/`. Other port: `PORT=9000 docker compose up`.

```
curl -F file=@samples/koper_buoy.jpg "http://localhost:8080/detect?conf=0.25"
```

| Address | What it does |
|---|---|
| `POST /detect` | picture -> boxes `x1, y1, x2, y2, score` |
| `POST /detect/video` | clip up to 20 s -> boxes per frame and a link to the clip with boxes |
| `GET /health` | model name, version, ready or not |

## Data
We use **MODD2** (ViCoS Lab, University of Ljubljana) instead of MODD, because the MODD server is down. RSKD Labs allowed this. Left camera, every 5th frame. Details: `docs/DATA_NOTES.md`.

## Results
mAP50 at input size 640. Full tables and seeds: `results/README.md`.

| Model | Test set | mAP50 | ms per frame (1 CPU thread) |
|---|---|---|---|
| **Model B, ONNX: the number for a customer** | Split B, sequences never seen in training | **0.755** | 78 |
| Model B, PyTorch | Split B | 0.755 | 124 |
| COCO baseline, no training | Split B | 0.365 | 153 (warm laptop) |
| Model A, PyTorch | Split A, random frames | 0.831 | same network as B |

Computer: Intel Core i5-13420H laptop, WSL2 Ubuntu, no GPU. With another random seed model B got 0.625, so read its score as "about 0.6 to 0.75".

## Five failures
Model B (ONNX) on the Split B test set, confidence 0.25. The pictures are only in the video, because we found no licence for MODD2 that allows sharing them.

| # | Sequence | Frame | Type | Label | Model |
|---|---|---|---|---|---|
| 1 | `kope75-00-00013780-00014195` | 13817 | Missed | rubber boat with a person, 322x159 px | no box on it |
| 2 | `kope75-00-00013780-00014195` | 14147 | Missed | white motorboat, 166x58 px | no box in the frame |
| 3 | `kope82-00-00012030-00012700` | 12182 | Missed | dark buoy, 16x24 px | no box on it |
| 4 | `kope82-00-00012030-00012700` | 12422 | False alarm | nothing | a box on the far shore (0.67) and one on the water |
| 5 | `kope75-00-00013780-00014195` | 14177 | Bad box | motorboat at the picture edge, 99x70 px | 44x28 px box on one part (0.40, IoU 0.15) |

1. kope75, frame 13817 (missed): The model missed the large, close rubber boat with a person, but found a small boat far away. Most training boxes were tiny and far (half under 13 px tall), so it rarely saw big, close boats. Fix: add training images with close boats, or use zoom-in augmentation (a box does exist at confidence 0.185, so a lower slider also finds it).
2. kope75, frame 14147 (missed): The model missed this white motorboat completely, and it misses the same boat in 15 of 17 frames of this sequence. Split B kept this whole sequence out of training, so the model never saw this boat or scene; the bright, washed-out light makes it harder. Fix: train on more varied boats and scenes, and use tracking across frames so one detection carries over.
3. kope82, frame 12182 (missed): The model missed a small dark buoy (16x24 px) in front of a dark pier wall. Dark object on a dark background means very low contrast, and the scene is backlit. Fix: add more examples of dark objects near walls and use brightness/contrast augmentation.
4. kope82, frame 12422 (false alarm): The model boxed bright lights on the far shore (score 0.67), which look like a small white boat; it does this in several frames. Fix: add shore lights as "no object" training examples (hard negatives), and ignore detections above the water line.
5. kope75, frame 14177 (bad box): The motorboat is cut off by the left edge of the picture, and the model boxed only its back part (IoU 0.15). Partly visible objects at the image edge were rare in training. Fix: train with crops that cut objects at the edges, and use tracking to keep the full box from earlier frames.

## Known limits
- **It does not generalise to other cameras and coasts.** The model learned from one camera setup and one coast. On 75 free photos from the internet it drew a box in only 26, and several of those were wrong. It finds small buoys better than boats and ships.
- **The sample photos were picked to look like MODD2**, so they look better than the average result. `samples/failure_sailboat.jpg` is an honest failure: the model finds nothing.
- One clip at a time.

## Licences
- YOLO11n and Ultralytics: **AGPL-3.0**. This also covers our model.
- MODD2: we found no licence, only a request to cite the papers. No MODD2 pictures are in this repo.
- Sample photos: CC0, see `docs/screenshots/CREDITS.md`.
