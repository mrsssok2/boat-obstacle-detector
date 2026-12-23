# AI use log

Tool: Claude Code (Claude Opus 5.6). I made the decisions in `DECISIONS.md`.

| Date | What | Written by | How it was checked | Checked by me? |
|---|---|---|---|---|
| 2026-12-23 | `labels.py` + tests | AI | 4 tests on synthetic `gt.mat` files. NOT yet checked on real data | not yet |
| 2026-12-23 | `splits.py` + tests | AI | 3 tests on synthetic frames | not yet |
| 2026-12-23 | `metrics.py` + tests | AI | examples worked out by hand + same result as pycocotools on random boxes | not yet |
| 2026-12-23 | `download_modd.sh` | AI | runs, but the server is down, so a full download is NOT tested | not yet |
| 2026-12-23 | first version of all files in `docs/` | AI | - | not yet |

## Parts I write myself
| Part | Status |
|---|---|
| Confidence slider on the web page | to do |
| One pytest test | to do |
| Captions for the five failure images | to do |
