# AI use log

Tool: Claude Code (Claude Opus 5.6). I made the decisions in `DECISIONS.md`.

| Date | What | Written by | How it was checked | Checked by me? |
|---|---|---|---|---|
| 2026-12-23 | `labels.py` + tests | AI | 4 tests on synthetic `gt.mat` files. NOT yet checked on real data | not yet |
| 2026-12-23 | `splits.py` + tests | AI | 3 tests on synthetic frames | not yet |
| 2026-12-23 | `metrics.py` + tests | AI | examples worked out by hand + same result as pycocotools on random boxes | not yet |
| 2026-12-23 | `download_modd.sh` | AI | runs, but the server is down, so a full download is NOT tested | not yet |
| 2026-12-23 | `detector.py`, `evaluate.py`, `export_onnx.py` | AI | API and evaluation give the same boxes (test); PyTorch and ONNX compared on the 2 sample photos. NOT yet run on MODD | not yet |
| 2026-12-23 | `service/`, `gateway/`, `web/` (without the slider), Docker files | AI | API tests; full stack in Docker with good and bad files; fresh clone started without manual fixes (Docker cache was used); page tested in headless Chrome with an image, a clip and a bad file | not yet |
| 2026-12-23 | choice of sample photos, sample clip | AI | licence CC0 on Wikimedia Commons, looked at the boxes | not yet |
| 2026-12-23 | `train.py`, Colab notebook, bundle script | AI | 2 tests on synthetic data; Ultralytics reads the labels correctly. NOT yet run on Colab | not yet |
| 2026-12-23 | outlines for the five scaling questions | AI | arithmetic only; no measured numbers in it yet | not yet |
| 2026-12-23 | first version of all files in `docs/` | AI | - | not yet |

## Parts I write myself
| Part | Status |
|---|---|
| Confidence slider (`web/app.js`, `web/index.html`) | to do |
| One pytest test (`tests/test_mine.py`) | to do |
| Captions for the five failure images | to do |
