# Submission draft notes

Simple notes for me to rewrite in my own words.

## Cut or left unfinished
- Nothing cut yet. Blocked: everything that needs MODD (data check, baseline, training, results), because the dataset server is down.

## Parts AI wrote and how I checked each
- See `AI_USE.md`. My own checks are still to do.

## Hardest bug and how it was found
- Candidate so far: mAP50 mismatch with pycocotools (`BUG_LOG.md`, 2026-12-23).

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
- I must paste the questions here first. The answers will use our own measured numbers.
