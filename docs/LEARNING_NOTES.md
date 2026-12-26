# Learning notes

What each file does and why. Decisions with their options are in `DECISIONS.md`.

| File | What it does |
|---|---|
| `scripts/fetch_modd2.py` | Gets only our 2,335 frames out of the 6 GB zip on the server. |
| `scripts/draw_random.py` | Draws random frames with boxes, to check by eye. |
| `scripts/predict_all.py`, `scripts/score_saved.py` | Run a model once on all frames, then score every part of both splits. |
| `boatdet/labels.py` | Reads the MODD2 label files and makes one JSON list: sequence, frame, image, boxes. |
| `boatdet/splits.py` | Makes Split A and Split B. |
| `boatdet/metrics.py` | IoU, matching, mAP50, recall for large and small. |
| `boatdet/detector.py` | Picture in, boxes out, with onnxruntime. Used by the API AND the evaluation. |
| `boatdet/evaluate.py` | Scores a model on train, val or test: mAP50, recall by size, ms per frame. |
| `scripts/export_onnx.py` | Turns a `.pt` file into `models/model.onnx` + `models/model.json`. |
| `scripts/make_sample_clip.py` | Makes the sample clip by sliding a window over a photo. |
| `scripts/train.py` | Trains on one split. Runs only on Colab: it stops if there is no GPU. |
| `scripts/make_colab_bundle.sh` | Packs code, splits and labels for Colab. |
| `notebooks/train_colab.ipynb` | The steps I run on Colab. Its outputs are the training log. |
| `service/app.py` | The API: `/health`, `/detect`, `/detect/video`, `/videos/...`. |
| `service/video.py` | Reads a clip, detects on each frame, writes an MP4. |
| `web/` | The page. I wrote the slider; Claude Code wrote the live redraw. |
| `gateway/nginx.conf` | One address for the page and the API. |
| `Dockerfile`, `compose.yaml` | Build and start everything. |

## labels.py
- **It stops with an error if something is strange**, for example the same frame in two sequences. Every dropped or changed box is reported.
- **x, y, width, height become x1, y1, x2, y2**, scaled from 1278x958 to 960x720.
- **Large or small:** we paint everything above the water edge as "land". A box that touches land is large, a box only on water is small.
- **`clean_box`** cuts boxes to the image and drops impossible ones, but reports each case. Those reports help us find odd things in the data.
- Everything odd in the data is in `DATA_NOTES.md`.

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

## detector.py, step by step
1. **Letterbox:** fit the picture into 640x640 without stretching and fill the rest with grey. The model was trained on such pictures.
2. **Network:** gives 8,400 candidate boxes, each with a score per class. We read only our class (`class_id` in `model.json`).
3. **Confidence:** drop boxes below the chosen score.
4. **NMS:** many candidates sit on the same boat. Keep the best one and drop those that overlap it by more than 0.7.
5. **Undo the letterbox**, so the boxes fit the original picture.

**Why the API and the evaluation agree:** both call `Detector.detect()`. There is no second copy of this code. `tests/test_api.py` proves it on the sample photos.

## evaluate.py
- Uses confidence 0.001, because mAP needs the weak detections too. The web page uses 0.25.
- The time covers preparing the picture, the network and NMS, but not reading the file. We report the median, so one slow frame does not change it much.
- The default part is `val`. We use `test` only at the end.

## service and gateway
- **nginx** serves the page and passes API calls on. The model service has no port of its own on the laptop.
- **Health check:** the gateway waits until the model is loaded.
- **ffmpeg with H.264:** OpenCV's usual MP4 format does not play in most browsers.
- **The clip length is checked twice:** in the file header, and by counting frames, because a header can be wrong.

## training
- **The test part is never given to the training code.** `data.yaml` lists only train and val; a test checks this.
- **Runs are saved to Google Drive after every epoch.** After a disconnect, the same command continues from `last.pt`.
- **YOLO label format:** class, centre x, centre y, width, height, each as a share of the picture (0 to 1).
- **An empty label file** means "no obstacle here". The model learns from these frames too.
- **The bundle:** the repo is private, so Colab gets a zip through Drive. No password or token is needed.

## fetch_modd2.py
- **A zip file has an index at its end.** We read the index, then ask the server only for the bytes of the pictures we want.
- **Every picture is checked** with the check number (CRC) in the zip, so a damaged download is noticed.
- It is safe to run again: finished pictures are skipped.

## Why the baseline matters for comparing A and B
- The COCO model saw none of our data. It gets 0.119 on the test set of A and 0.365 on the test set of B.
- So the test pictures of B are easier. A gap between A and B is not only leakage. So we also compare both models on the same 133 frames (decision 17).

## Results: what to say in the call
- **0.755 (B) goes to a customer**, not 0.831 (A), because a customer's sea is new to the model.
- **Why A looks better:** it was tested on frames that look almost like its training frames. On the same 133 pictures A gets 0.992 and B 0.736.
- **Why B stopped at epoch 8 and A at 100:** the validation part of A looks like its training frames, so its score keeps going up while the model memorises scenes. The validation part of B is new scenes, so the score stops improving early. This is our explanation, we did not test it separately.
- **ONNX gives the same boxes** because we use the same steps before and after the network. Only the network runs in another program.

# Three points I must be able to explain

## 1. The leak is much bigger than the plain scores show
**Say it in one sentence:** "On the same 133 pictures, model A gets 0.99 and model B gets 0.74, only because A has already seen the neighbouring frames."
- The plain test scores are 0.831 (A) and 0.755 (B). That gap looks small.
- But the two test sets are different. The COCO model, which saw none of our data, gets 0.119 on A's test set and 0.365 on B's. So B has the easier exam, and that hides the leak.
- The fair check: 133 test frames of B that A was not trained on. Same exam for both.
- **If they ask "is it certain?"** The size is rough, because there are only 134 boxes. The direction is clear: with seed 1 it is 0.977 against 0.559.
- **So which number goes to a customer?** B. A customer's sea is new to the model.

## 2. Model B's score is a range, about 0.6 to 0.75
**Say it in one sentence:** "Training again with only another random seed moved B from 0.755 to 0.625, so I report a range, not one lucky number."
- The seed changes the order of the pictures and the random changes made to them. Data and settings stay the same.
- Model A moved only from 0.831 to 0.839, because its test looks like its training.
- 0.755 is the main result because I fixed seed 0 as the main run before I saw any test score. I did not pick the better one afterwards.
- **If they ask "what would you do next?"** Train with more seeds and give the average, and get training data from more places.
- Two runs are few. The true range can be wider.

## 3. I chose 640 because of speed, not because it is more accurate
**Say it in one sentence:** "960 was not better on validation and needs 2.6 times the CPU time, so I took 640."
- Validation: 640 got 0.520, 960 got 0.483. But 640 with seed 1 got 0.485. So the seed changes as much as the size does, and the scores do not prove a winner.
- Speed: 137 ms against 350 ms per frame (PyTorch, 1 thread). It has 2.25 times the pixels.
- **Cost:** 960 found 70 of the 74 small boxes on validation, 640 found 66. So I may lose a few small obstacles.
- I decided on validation only. I never tested 960 on the test set.
- **If they ask "when would you choose 960?"** If small buoys far away matter most and there is a faster computer.
