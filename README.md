# Boat obstacle detector

Finds obstacles on the water in a picture or a short clip. Runs on your own computer, CPU only.

> Draft: this README will be finished with the five failures.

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

## Known limits
- **It does not generalise to other cameras and coasts.** The model learned from one camera setup and one coast. On 75 free photos from the internet it drew a box in only 26, and several of those were wrong. It finds small buoys better than boats and ships.
- **The sample photos were picked to look like MODD2**, so they look better than the average result. `samples/failure_sailboat.jpg` is an honest failure: the model finds nothing.
- One clip at a time.

## Licences
- YOLO11n and Ultralytics: **AGPL-3.0**. This also covers our model.
- MODD2: we found no licence, only a request to cite the papers. No MODD2 pictures are in this repo.
- Sample photos: CC0, see `docs/screenshots/CREDITS.md`.
