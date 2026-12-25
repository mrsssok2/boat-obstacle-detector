"""Make the two splits.

Split B: whole groups of sequences are held out. Sequences of one recording that are less than 1,000 frames apart
form one group: they show almost the same scene, so putting one in train and one in test would leak. Split A: random frames, with the SAME number of
train/val/test frames as B, so the only difference between the two is how frames were chosen.

Usage: python -m boatdet.splits data/labels.json splits/
"""
import json
import random
import sys
from pathlib import Path

from boatdet.labels import FIRST, STEP, recording

SEED = 0
MAX_GAP = 1000
N_VAL, N_TEST = 4, 4  # groups, out of 22: about 18% each
MIN_SHARE = 0.05    # val and test must each hold at least 5% of the large AND of the small boxes
TRAIN_SHARE = 0.50  # train must hold at least half of both. One group has 77% of all small boxes: it belongs in train


def make_groups(seqs, max_gap=MAX_GAP):
    """Put sequences of the same recording together if the pause between them is short. The name holds first and last frame."""
    groups = []
    for s in sorted(seqs):
        start = int(s.split("-")[2])
        last = groups[-1][-1] if groups else None
        if last and recording(last) == recording(s) and start - int(last.split("-")[3]) < max_gap:
            groups[-1].append(s)
        else:
            groups.append([s])
    return groups


def count(frames, size):
    return sum(b["size"] == size for f in frames for b in f["boxes"])


def split_b(frames, seed=SEED, min_share=MIN_SHARE, train_share=TRAIN_SHARE, max_tries=10000):
    """Shuffle the groups until every part holds enough boxes. Uses labels only, never model scores."""
    groups, rng = make_groups({f["seq"] for f in frames}), random.Random(seed)
    total = {s: count(frames, s) for s in ("large", "small")}
    for n in range(1, max_tries + 1):
        order = rng.sample(groups, len(groups))
        parts = dict(val=order[:N_VAL], test=order[N_VAL:N_VAL + N_TEST], train=order[N_VAL + N_TEST:])
        parts = {p: sorted(s for g in v for s in g) for p, v in parts.items()}
        need = dict(train=train_share, val=min_share, test=min_share)
        ok = all(count([f for f in frames if f["seq"] in parts[p]], s) >= need[p] * total[s] for p in parts for s in total)
        if ok:
            return {p: parts[p] for p in ("train", "val", "test")}, n
    raise RuntimeError(f"no split passes min_share={min_share} in {max_tries} tries")


def split_a(frames, sizes, seed=SEED):
    """Shuffle single frames and cut them into parts of the given sizes."""
    names = sorted(f["image"] for f in frames)
    random.Random(seed).shuffle(names)
    out, start = {}, 0
    for p in ("train", "val", "test"):
        out[p] = sorted(names[start:start + sizes[p]])
        start += sizes[p]
    return out


if __name__ == "__main__":
    frames = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2])
    out.mkdir(exist_ok=True)
    seqs, tries = split_b(frames)
    b = {p: [f["image"] for f in frames if f["seq"] in s] for p, s in seqs.items()}
    a = split_a(frames, {p: len(v) for p, v in b.items()})
    seq_of = {f["image"]: f["seq"] for f in frames}
    a_seqs = {p: sorted({seq_of[i] for i in v}) for p, v in a.items()}
    rule = dict(step=STEP, first=FIRST, seed=SEED)
    (out / "split_b.json").write_text(json.dumps(dict(rule, min_share=MIN_SHARE, train_share=TRAIN_SHARE, max_gap=MAX_GAP, tries=tries, sequences=seqs, images=b), indent=1))
    (out / "split_a.json").write_text(json.dumps(dict(rule, sequences=a_seqs, images=a), indent=1))
    by_image = {f["image"]: f for f in frames}
    for name, s in (("A", a), ("B", b)):
        for p, v in s.items():
            fs = [by_image[i] for i in v]
            print(f"split {name} {p:5}: {len(v):4} frames, {count(fs, 'large'):4} large, {count(fs, 'small'):4} small, "
                  f"{sum(not f['boxes'] for f in fs):4} empty")
    print("split B sequences:", seqs, f"(draw {tries})")
