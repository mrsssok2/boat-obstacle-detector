# Bug log

## 2026-12-25: ten boxes were in the labels twice (problem in the data)
- **Seen:** Ultralytics wrote "duplicate labels removed" when we tested the training files. It read 457 boxes, we expected 465.
- **Why it matters:** two real boxes in the same place need two detections. The model gives one, so the other would always count as missed.
- **Fix:** the second copy is dropped and reported. A test checks it.

## 2026-12-25: a package was missing in the Colab bundle
- **Seen:** the bundle stopped with "No module named scipy" in a clean environment on the laptop.
- **Fix:** the notebook installs scipy itself.

## 2026-12-23: our mAP50 did not match pycocotools
- **Seen:** on random test boxes our code gave 0.4750 and pycocotools gave 0.4784.
- **Found by:** comparing step by step. The matching was the same in all 60 images, but the precision was 73/125 for us and 73/124 for them, so they counted one false alarm less.
- **Cause:** a mistake in the test data, not in the metric. Random noise made one box inside out (y2 = 19.1 was above y1 = 20.7). pycocotools ignores a box with negative area; we counted it as a false alarm.
- **Fix:** the test now puts the corners in the right order. Both tools agree to 6 decimals.
- **Lesson:** find the reason for a small difference. Do not just make the test less strict.

## 2026-12-23: gateway sent the wrong code when the model service was down
- **Seen:** with the service stopped, `/health` through the gateway gave the right message but code 504, not 503.
- **Found by:** stopping the service on purpose and calling the gateway.
- **Cause:** nginx keeps the original error code unless `=503` is written in the `error_page` line.
- **Fix:** `error_page 502 504 =503`, and a 5 second limit for connecting. Also, nginx now looks up the service address again after a restart; before, it could have kept an old address (we fixed this risk, we did not see it happen).
- **Check:** now 503 after about 3 seconds, and it works again when the service is back.

## 2026-12-23: page test looked broken, but the test was wrong
- **Seen:** in the automatic browser test the image page stayed at "Looking for obstacles...".
- **Cause:** the test browser used a simulated clock and took the picture too early. In real time the same page shows 2 boxes.
- **Lesson:** check whether the test itself is right before changing the code.

## 2026-12-25: first frames without labels (problem in the data)
- **Seen:** frame 62671 is in two sequences. One copy has 7 boxes, the other has 0.
- **Found by:** comparing the first frames of all sequences: many start with 0 boxes and continue with 1 to 7.
- **Why it matters:** "every 5th frame, starting at the first" would pick every first frame. The model would learn that visible boats are water, and correct detections would count as false alarms.
- **Fix:** start at the 3rd frame. The same change also skips both double frames.

## 2026-12-23: dataset server does not answer (closed 2026-12-25, not our bug)
- `vision.fe.uni-lj.si` times out on ports 80 and 443 from my network, a VPN and Colab. The web.archive.org address we tried for the zip gave 404.
- **Action:** emailed RSKD Labs, retry every 30 minutes.
- **End:** RSKD Labs allowed another dataset. We use MODD2.
