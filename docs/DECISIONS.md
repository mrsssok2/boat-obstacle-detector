# Decisions

Every decision in simple words: what, why, what it cost, date. For the README, the video (point 4) and the review call.

I (Mahadev) decided; the AI offered the options. The "why" lines are drafts by the AI. I must check that each one is really my reason.

# Main decisions

## 1. MODD2 instead of MODD (2026-12-25)
- **What:** we use the MODD2 dataset. The server of the first MODD dataset is down. RSKD Labs allowed MODD2 or a similar dataset in their email of 25 December.
- **Other option:** the Singapore Maritime Dataset, if MODD2 could not be reached.
- **Why:** same lab, separate video sequences, boxes, large and small obstacles, and it can be downloaded.
- **Cost:** the objects are very small, so scores are lower. We found no licence, so its pictures cannot be in the repo.

## 2. Left camera only (2026-12-25)
- **What:** MODD2 has a left and a right camera. We use the left one. The AI proposed this in the plan and I agreed.
- **Other option:** both cameras.
- **Why:** both cameras see almost the same scene, so the right one adds many pictures but little new. Our labels are for the left camera.
- **Cost:** we do not use the distance that two cameras can measure.

## 3. Every 5th frame, starting at frame 3 (2026-12-25)
- **What:** frames 3, 8, 13... of each sequence: 2,335 of 11,703 labelled frames.
- **Other options:** every 3rd frame (about 3,900); starting at frame 1.
- **Why every 5th:** neighbouring frames are almost the same, and one training run must fit in 2 hours.
- **Why frame 3:** in many sequences the first frame has no labels although obstacles are visible. The AI found this and proposed the fix.
- **Cost:** fewer examples. Frames 5 apart are still similar, so Split A still leaks.

## 4. Split B keeps close sequences together (2026-12-25)
- **What:** sequences of one recording less than 1,000 frames apart form one group. We have 22 groups: 14 for training, 4 for validation, 4 for test.
- **Other options:** single sequences; whole recordings.
- **Why:** some sequences follow each other directly and show the same scene. Splitting them would leak.
- **Cost:** train and test can still come from the same day and camera. A truly new harbour could be harder than our test.

## 5. The 5% rule (2026-12-25)
- **What:** groups are drawn at random with a fixed seed until validation and test each hold at least 5% of the large and of the small boxes, and training holds at least half of both.
- **Other option:** my first rule, 10%.
- **Why:** one group holds 77% of all small boxes. With 10% it could never be in training, and the model would learn from only 157 small boxes instead of about 1,200. I changed the rule before any training and looked only at box counts, never at scores of a trained model.
- **Cost:** the test set has only 83 small boxes, so the result for small objects is rough.

## 6. Training on Google Colab (2026-12-25)
- **What:** all training runs on a free Colab T4 GPU. Everything else runs on my laptop.
- **Other option:** my laptop's GPU under the shared lock.
- **Why:** my laptop shut down during YOLO training before.
- **Cost:** Colab can disconnect, so every epoch is saved to Google Drive. I must move files by hand.

## 7. Compare image size 640 and 960 (2026-12-23, kept on 2026-12-25)
- **What:** train on Split B with both sizes. The validation part decides. The winner is used for A and B.
- **Other options:** compare augmentation; compare nothing.
- **Why:** half of the obstacles are under 13 pixels high in the full picture. A larger input keeps more of them visible.
- **Result on validation:** 640 got mAP50 0.520, 960 got 0.483. At confidence 0.25, 960 found 70 of the 74 small boxes and 640 found 66.
- **I chose 640** (2026-12-25), looking only at validation, never at the test set.
- **Why 640:** its score was not worse, and it is much faster. 960 has 2.25 times the pixels, and we measured 2.6 times the CPU time (350 against 137 ms per frame, PyTorch, 1 thread).
- **Be honest:** the difference in mAP50 is not proof that 640 is better. Training 640 again with another seed gave 0.485, almost the same as 960. Speed is the strong reason.
- **Cost:** we give up a few small obstacles (4 of 74 on validation), and one more training run of 40 minutes.

# Other decisions

## 8. Model: YOLO11n (2026-12-23)
- **Options:** YOLO11n; YOLOX-Tiny; RF-DETR Nano.
- **I chose:** YOLO11n, for the baseline and both trainings.
- **Why:** it is very small, so it suits a CPU. Training on Colab and exporting to ONNX are simple, and time is short.
- **Cost:** its licence is AGPL-3.0. A company that puts it in a closed product must open its code or buy a licence. YOLOX is Apache-2.0 and would avoid this.

## 9. Labels: large and small objects, both count (2026-12-23)
- **Options:** both, with results also shown by size; large only; both, but drop tiny boxes.
- **I chose:** both, with recall shown for large and small.
- **Why:** a small object far away is still a danger to a boat. Showing the sizes separately tells us where the model is weak.
- **Cost:** mAP50 will be lower, because small objects are hard to find.

## 10. mAP50: our own short code (2026-12-23)
- **Options:** our own code; pycocotools; Ultralytics val.
- **I chose:** our own code (`boatdet/metrics.py`), checked against pycocotools.
- **Why:** I can explain and change every line. The check shows that it gives the same number as the standard tool.
- **Cost:** more code to look after, and a bug would be ours.

## 11. Gateway: nginx (2026-12-23)
- **Options:** nginx; a small FastAPI app; Caddy.
- **I chose:** nginx.
- **Why:** it is the standard tool for this job, needs only a short config file, and handles large uploads well.
- **Cost:** it has its own config language, and changing it live is harder for me than changing Python.

## 12. Video reply: JSON with a link to the clip (2026-12-23)
- **Options:** JSON with a link; JSON with the clip inside as base64; a ZIP file.
- **I chose:** JSON with a link.
- **Why:** the JSON stays readable, and the web page can play the link directly.
- **Cost:** one extra address, `GET /videos/...`, which the task did not ask for. Clips older than one hour are deleted when the next clip arrives.

## 13. Video: detect on every frame (2026-12-23)
- **Options:** every frame; every 3rd frame with copied boxes; let the user choose.
- **I chose:** every frame.
- **Why:** the task asks for boxes per frame, and every box is then really detected, not copied.
- **Cost:** it is the slowest choice. A 20 second clip at 30 fps means 600 runs of the model.

## 14. Train once, repeat only if there is time (2026-12-23)
- **Options:** once each; twice each; once, and more if there is time.
- **I chose:** once, and more if there is time. The notebook has a seed setting.
- **Why:** the deadline comes first.
- **Cost:** maybe we never learn how much of the gap between A and B is luck.
- **Result (2026-12-25):** there was time for seed 1. Model B changed from 0.755 to 0.625 on its test set, model A only from 0.831 to 0.839. Without the second run we would have trusted 0.755 too much.

## 15. Download only the frames we need (2026-12-25)
- **Options:** the full zip (6 GB); only our frames (about 600 MB).
- **I chose:** only our frames.
- **Why:** my disk has little space, and Colab can fetch the same frames by itself.
- **Cost:** more code. Other frames need another download.

## 16. Training length on MODD2 (2026-12-25, before: always up to 100 epochs)
- **Rule:** measure two epochs at 960 first. Epochs = the smaller of 100 and (100 minutes / minutes per epoch). Early stopping stays.
- **Why:** RSKD allows us to shrink the work until one run fits in 2 hours. All runs get the same number of epochs.
- **Cost:** the model may stop before it has learned everything it could.
- **Result (2026-12-25):** 0.72 minutes per epoch at 960, so 100 epochs were allowed. The longest run took 50 minutes. B stopped early (best epoch 8), A used all 100 epochs and was still improving slowly.

## 17. An extra, fair comparison of A and B (2026-12-25)
- **What:** we report both test scores as the task asks. We also score both models on the 133 test frames of B that model A was not trained on. Marked as ROUGH: only 134 boxes.
- **Other option:** report only the two test scores. The AI proposed the extra comparison and I agreed.
- **Why:** the two test sets are not equally hard. The COCO model without training gets mAP50 0.365 on the test set of B and 0.119 on the test set of A. So "score A minus score B" mixes leakage with easier pictures. In the extra comparison both models see the same pictures, but A has trained on neighbouring frames and B has not.
- **Cost:** no extra training, but one more number to explain. With 134 boxes, a small difference can be luck.
- **Result:** on the same pictures A gets 0.992 and B gets 0.736 (seed 1: 0.977 and 0.559). The plain test scores, 0.831 and 0.755, hide most of this gap, because the test pictures of B are easier.

## 18. Sample photos picked to look like MODD2 (2026-12-25)
- **What:** three CC0 photos where model B finds a buoy, and one photo where it finds nothing.
- **Other options:** keep only the old photos (the demo would show nothing); take my own photos (needs water and boats nearby).
- **Why:** a visitor should see the product work. But the choice must be open, so the README says that the samples were picked, and one failure stays.
- **Cost:** the samples look better than the average result. On 75 free photos the model drew a box in only 26, and several were wrong.

# Old decisions that changed
- **Every 3rd frame** (2026-12-23) became every 5th, because MODD2 is bigger than MODD.
- **10% rule** (2026-12-23) became the 5% rule, see decision 5.
- **Build everything else first while the MODD server is down** (2026-12-23): this saved time. The label reader for MODD had to be written again for MODD2.

## Small choices the AI made (I should agree or change them)
- Default confidence on the page and in the API: 0.25.
- NMS overlap limit: 0.7. Two boxes that overlap more count as one object.
- One clip at a time. A second user gets a clear "try again" message.
- Limits: image 20 MB, clip 200 MB, 20 s, 60 fps, longest side 1920 pixels.
- Same for every training run: batch 16, Ultralytics 8.4.254, its default augmentation, seed 0.
- Start at the 3rd frame of each sequence, because labels of first frames are often missing.
- Pictures are stored at 960x720 (JPEG quality 95).
