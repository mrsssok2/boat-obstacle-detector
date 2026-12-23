# Bug log

## 2026-12-23: our mAP50 did not match pycocotools
- **Seen:** on random test boxes our code gave 0.4750 and pycocotools gave 0.4784.
- **Found by:** comparing step by step. The matching was the same in all 60 images, but the precision was 73/125 for us and 73/124 for them, so they counted one false alarm less.
- **Cause:** a mistake in the test data, not in the metric. Random noise made one box inside out (y2 = 19.1 was above y1 = 20.7). pycocotools ignores a box with negative area; we counted it as a false alarm.
- **Fix:** the test now puts the corners in the right order. Both tools agree to 6 decimals.
- **Lesson:** find the reason for a small difference. Do not just make the test less strict.

## 2026-12-23: dataset server does not answer (open, not our bug)
- `vision.fe.uni-lj.si` times out on ports 80 and 443 from my network, a VPN and Colab. The web.archive.org address we tried for the zip gave 404.
- **Action:** emailed RSKD Labs, retry every 30 minutes.
