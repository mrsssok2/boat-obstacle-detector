# Submission draft notes

Simple notes for me to rewrite in my own words.

## Cut or left unfinished
- MODD was replaced by MODD2 (allowed by RSKD Labs on 25 Dec), because the MODD server is down.
- We use the left camera and every 5th frame: 2,335 of 11,703 labelled frames.
- Still to do: training, ONNX of our model, CPU timing, five failures, README, video.

## Parts AI wrote and how I checked each
- See `AI_USE.md`. My own checks are still to do.

## Hardest bug and how it was found
- Candidate 1: first frames without labels (`BUG_LOG.md`, 2026-12-25). Found by asking why one frame has 7 boxes in one sequence and 0 in another.
- Candidate 2: mAP50 mismatch with pycocotools (2026-12-23).

## Computer used for measurements
Output of `lscpu`, `free -h` and `/etc/os-release` on 2026-12-23. It is WSL2 (Linux inside Windows), so RAM is what WSL2 gets, not the full laptop RAM.
```
CPU(s):                                  12
Model name:                              13th Gen Intel(R) Core(TM) i5-13420H
Thread(s) per core:                      2
Core(s) per socket:                      6
               total        used        free      shared  buff/cache   available
Mem:           7.8Gi       3.2Gi       108Mi       501Mi       5.2Gi       4.6Gi
PRETTY_NAME="Ubuntu 26.04.1 LTS"
6.18.58.1-microsoft-standard-WSL2
```

## Five scaling questions (max 200 words each)
Status: OUTLINES, not answers yet. `[MEASURE]` = we need our own number first. `[I CHOOSE]` = my decision, still open.

### 1. Twenty cameras
**Question:** 20 boats each send one 640x480 stream at 10 fps to one server. How many CPU cores are needed, using our measured CPU time per frame? Name two changes that cut the number, and what each costs in missed obstacles.
- Frames: 20 x 10 = 200 per second.
- Cores = 200 x (seconds per frame on ONE core) = 200 x [MEASURE] / 1000, when the time is in ms.
- We must measure with one thread (`python -m boatdet.evaluate --threads 1`). A time measured on many threads would give too few cores.
- Still to include: decoding the video streams [MEASURE], and spare room so the server is not 100% full (assumption to state).
- Two changes [I CHOOSE]: fewer frames per second; smaller input; INT8 model; skip frames without movement. The cost must be a change in recall for small and large objects [MEASURE].

### 2. Sharper cameras
**Question:** cameras become 1920x1080 and small buoys matter. Shrink the frame, cut it into tiles, or retrain at a larger size? Estimate the change in time per frame.
- Shrink to 640: the network time stays about the same, but everything becomes 1920 / 640 = 3 times smaller. A 20 pixel buoy becomes about 7 pixels.
- Tiles of 640x640 with overlap: 4 across x 2 down = 8 tiles, so about 8 times the network time.
- Retrain at 1920x1088: (1920 x 1088) / (640 x 640) = 5.1 times the pixels, so about 5 times the network time (assumption: time grows with pixels).
- My choice [I CHOOSE]. New time = factor x [MEASURE] ms.

### 3. New waters
**Question:** the system moves to an unseen harbour with 100,000 unlabelled frames and we can label 1,000. How to choose them, and how to prove the new model is not worse on the old waters?
- How to choose [I CHOOSE]: spread over days, light and weather; frames where the model is unsure; some fully random frames.
- Keep some of the 1,000 as a test set for the new harbour, from recordings that are not used for training. Split B shows why: [MEASURE: gap between A and B].
- Old waters: run old and new model on the same, unchanged Split B test set. Set the allowed drop in mAP50 and in recall BEFORE looking [I CHOOSE].

### 4. Failing quietly
**Question:** nobody labels live video. Salt builds up on a lens over two weeks and detections slowly drop. What to record, and what sets off an alarm?
- Record per camera and hour: number of detections, average score, picture sharpness, contrast, time per frame. Keep a few sample pictures per day.
- Compare with the same camera when its lens was clean, at the same time of day. Few detections alone can also mean an empty sea; sharpness going down at the same time points to the lens.
- Compare with a fixed clean-lens period, not with yesterday: a slow change looks normal from one day to the next.
- Alarm limits [I CHOOSE].

### 5. Air-gapped site
**Question:** describe the first install and, three months later, a new model: Docker images, Python packages, model files, how the site knows files were not altered, and how to roll back.
- First install: `docker save` both images (service and nginx) to files. Python packages and the model are already inside the service image, so the site installs nothing from the internet.
- Not altered: a SHA-256 list of all files, signed with our private key. The site already has our public key, handed over separately. A checksum alone is not enough: someone who changes a file can change the list too.
- New model: a new image with a new version number; `/health` shows the version. Test it on site with a fixed set of pictures before switching.
- Roll back: keep the old image on the site and start the old version again. Practise this once.
- Sizes to state: service image 930 MB (`docker images`, 2026-12-23), nginx image [MEASURE], model file 10.7 MB (COCO placeholder; replace with our own model).
