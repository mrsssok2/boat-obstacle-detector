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
- **Cost:** one more number to defend. I set the minimum share to 10% (offered: 5%, 10%, 15%). A higher share might allow no split at all; a lower one could leave a very thin test set.

## 5. Use every 3rd frame (2026-12-23, replaced by decision 15)
- **Options:** every 5th (about 890 frames); every 4th (about 1,110); every 3rd (about 1,480).
- **I chose:** every 3rd.
- **Why:** small obstacles are rare, so we want more examples.
- **Cost:** longer training. Split A also has more near-copies between train and test, so its score may look even better than it should.

## 6. While the dataset server is down: build the rest first (2026-12-23)
- **Options:** try another network; only keep retrying; ask RSKD Labs.
- **I chose:** I tried my network, a VPN and Colab (all timed out) and emailed RSKD Labs. We retry every 30 minutes and build everything that does not need the data.
- **Why:** the deadline is 26 December, so waiting would waste time.
- **Cost:** the label reader is based on an assumption about `gt.mat`. We must check it on the first real file.

## 7. Gateway: nginx (2026-12-23)
- **Options:** nginx; a small FastAPI app; Caddy.
- **I chose:** nginx.
- **Why:** it is the standard tool for this job, needs only a short config file, and handles large uploads well.
- **Cost:** it has its own config language, and changing it live is harder for me than changing Python.

## 8. Video reply: JSON with a link to the clip (2026-12-23)
- **Options:** JSON with a link; JSON with the clip inside as base64; a ZIP file.
- **I chose:** JSON with a link.
- **Why:** the JSON stays readable, and the web page can play the link directly.
- **Cost:** one extra address, `GET /videos/...`, which the task did not ask for. Clips older than one hour are deleted when the next clip arrives.

## 9. Video: detect on every frame (2026-12-23)
- **Options:** every frame; every 3rd frame with copied boxes; let the user choose.
- **I chose:** every frame.
- **Why:** the task asks for boxes per frame, and every box is then really detected, not copied.
- **Cost:** it is the slowest choice. A 20 second clip at 30 fps means 600 runs of the model.

## 10. Settings to compare on validation: image size 640 or 960 (2026-12-23)
- **Options:** image size 640 vs 960; light vs strong augmentation; no comparison.
- **I chose:** image size. Both are trained on Split B, and the validation part decides. The winner is used for A and B.
- **Why:** small, far-away obstacles have few pixels, so a larger input may help them most.
- **Cost:** one more training run. If 960 wins, it has 2.25 times the pixels, so it is slower on a CPU.
- **Result:** not known yet.

## 11. Training length: up to 100 epochs with early stopping (2026-12-23)
- **Options:** up to 100 with early stopping; always 50; always 30.
- **I chose:** up to 100; stop when validation has not improved for 20 epochs.
- **Why:** the model can finish learning, but does not waste GPU time.
- **Cost:** A and B may stop at different epochs. We must report both numbers.

## 12. Train once, repeat only if there is time (2026-12-23)
- **Options:** once each; twice each; once, and more if there is time.
- **I chose:** once, and more if there is time. The notebook has a seed setting.
- **Why:** the deadline comes first.
- **Cost:** maybe we never learn how much of the gap between A and B is luck.

## 13. Dataset: MODD2 (2026-12-25)
- **Options:** MODD2; the Singapore Maritime Dataset if MODD2 could not be reached. RSKD Labs allowed both kinds.
- **I chose:** MODD2.
- **Why:** it can be downloaded, comes from the same lab, and also has separate sequences, boxes, and large and small obstacles.
- **Cost:** the objects are very small, and there is no clear licence. So we cannot show its pictures in the repo.

## 14. Download only the frames we need (2026-12-25)
- **Options:** the full zip (6 GB); only our frames (about 600 MB).
- **I chose:** only our frames.
- **Why:** my disk has little space, and Colab can fetch the same frames by itself.
- **Cost:** more code. Other frames need another download.

## 15. Every 5th frame (2026-12-25, replaces decision 5)
- **Options:** every 3rd (about 3,900 frames); every 5th (about 2,340).
- **I chose:** every 5th.
- **Why:** MODD2 is bigger than MODD, and one training run must fit in 2 hours.
- **Cost:** fewer examples. Neighbouring frames are still similar, so Split A still leaks.

## 16. Split B keeps close sequences together (2026-12-25, extends decision 4)
- **Options:** single sequences; groups of sequences less than 1,000 frames apart; whole recordings.
- **I chose:** groups, then the random draw with the 10% rule.
- **Why:** some sequences follow each other directly and show the same scene. Whole recordings would be stricter, but there are only five and most have few boxes.
- **Cost:** train and test can still come from the same recording (same day, same camera). A truly new harbour could be harder than our test.

## 17. Where to train: Google Colab (2026-12-25)
- **Options:** Colab; my laptop under the shared GPU lock.
- **I chose:** Colab. The lock is only for heavy laptop work.
- **Why:** the laptop shut down during training before.
- **Cost:** Colab can disconnect, so every epoch is saved to Google Drive.

## 18. Training length on MODD2 (2026-12-25, changes decision 11)
- **Rule:** measure two epochs at 960 first. Epochs = the smaller of 100 and (100 minutes / minutes per epoch). Early stopping stays.
- **Why:** RSKD allows us to shrink the work until one run fits in 2 hours. All runs get the same number of epochs.
- **Cost:** the model may stop before it has learned everything it could.

## Small choices the AI made (I should agree or change them)
- Default confidence on the page and in the API: 0.25.
- NMS overlap limit: 0.7. Two boxes that overlap more count as one object.
- One clip at a time. A second user gets a clear "try again" message.
- Limits: image 20 MB, clip 200 MB, 20 s, 60 fps, longest side 1920 pixels.
- Same for every training run: batch 16, Ultralytics 8.4.254, its default augmentation, seed 0.
- Start at the 3rd frame of each sequence, because labels of first frames are often missing.
- 4 validation groups and 4 test groups of 22, the same share as 2 of 12 before.
- Pictures are stored at 960x720 (JPEG quality 95).
