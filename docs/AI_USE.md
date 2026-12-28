# AI use log

Tool: Claude Code (Claude Opus 5.6). I made the decisions in `DECISIONS.md`.

| Date | What | Written by | How it was checked | Checked by me? |
|---|---|---|---|---|
| 2026-12-25 | `labels.py` for MODD2 + tests (the MODD version of 23 Dec was replaced) | AI | tests on synthetic files; AI looked at 20 random frames and 4 frames of the empty sequence | not yet |
| 2026-12-25 | `fetch_modd2.py` | AI | check number of every picture; one picture fetched twice is the same | not yet |
| 2026-12-25 | `splits.py` with groups | AI | tests; no frame is in two parts | not yet |
| 2026-12-25 | COCO baseline, `predict_all.py`, `score_saved.py` | AI | uses the tested mAP50 code | not yet |
| 2026-12-25 | test scores, ONNX export, `measure_speed.py`, `results/README.md` | AI | PyTorch and ONNX give the same boxes; two seeds; speed measured in turns | not yet |
| 2026-12-25 | sample photos, `CREDITS.md`, model B in the service, first `README.md`, "Three points" in the learning notes | AI | licence text read on each Commons page; API and evaluation give the same boxes (test) | not yet |
| 2026-12-25 | `scripts/find_failures.py`, `scripts/draw_failures.py`, list of 10 failure candidates | AI (Mahadev picked the five; the captions were AI-drafted and checked by Mahadev and by AI) | looked at every drawn picture | yes, by me (the five failure pictures and captions) |
| 2026-12-28 | shorter `README.md`, `LICENSE`, `scripts/measure_speed_all.py` | AI, at my request | licence text from gnu.org; citation checked; four models measured in turns | not yet |
| 2026-12-26 | the five failure captions in `README.md` | AI-drafted (Claude in chat) | Mahadev read and checked each one; Claude Code compared them with the labels, split, training logs and pictures. That found wrong facts in the first version, so there is a second version | yes, by me |
| 2026-12-26 | live slider for pictures (TODO 4 in `web/app.js`) | Claude Code, at my request | real page in headless Chrome: 20 / 7 / 4 / 1 / 0 boxes, no new API call while dragging, saved copy, clip after a picture; all tests | yes, by me (TODO 1-4) |
| 2026-12-26 | `tests/test_mine.py` (finds the buoy in a sample photo) | Claude Code, at my request | passes; fails when `detector.py` is broken on purpose in two ways (score filter, letterbox correction) | yes, by me (buoy area checked in Paint) |
| 2026-12-26 | answers to the five scaling questions (submission form, not in the repo) | drafted by Claude in chat | I read and edited them; Claude Code checked the numbers against our measurements | yes, by me |
| 2026-12-25 | running the five trainings on Colab, choosing 640 | me | looked at the validation scores | yes |
| 2026-12-25 | `DATA_NOTES.md`: finding the odd things | AI | counted from the label files | not yet |
| 2026-12-23 | `metrics.py` + tests | AI | examples worked out by hand + same result as pycocotools on random boxes | not yet |
| 2026-12-23 | `detector.py`, `evaluate.py`, `export_onnx.py` | AI | API and evaluation give the same boxes (test); PyTorch and ONNX compared on the 2 sample photos. NOT yet run on MODD | not yet |
| 2026-12-23 | `service/`, `gateway/`, `web/` (without the slider), Docker files | AI | API tests; full stack in Docker with good and bad files; fresh clone started without manual fixes (Docker cache was used); page tested in headless Chrome with an image, a clip and a bad file | yes, by me (the fresh-clone result) |
| 2026-12-23 | choice of sample photos, sample clip | AI | licence CC0 on Wikimedia Commons, looked at the boxes | not yet |
| 2026-12-23 | `train.py`, Colab notebook, bundle script | AI | updated for MODD2 on 2026-12-25. The bundle was unpacked and tested on the laptop: Ultralytics reads the right number of boxes. I ran it on Colab on 2026-12-25: five training runs | not yet |
| 2026-12-23 | outlines for the five scaling questions | AI | arithmetic only; no measured numbers in it yet | not yet |
| 2026-12-23 | first version of all files in `docs/` | AI | - | not yet |

## Parts I write myself
| Part | Status |
|---|---|
| Confidence slider, TODO 1-3 (`web/app.js`, `web/index.html`) | done: written by me. The HTML lines were given by Claude in chat and typed by me |
| One pytest test (`tests/test_mine.py`) | changed plan: written by Claude Code at my request, reviewed by me |
| Captions for the five failure images | done: AI-drafted, checked by me (see the table above) |
