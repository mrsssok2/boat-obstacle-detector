"""SYNTHETIC DATA: made-up frames, only to test the split rules."""
import pytest

from boatdet.splits import count, every_nth, split_a, split_b


def fake_frames():
    out = []
    for s in range(12):
        for i in range(30):
            boxes = [dict(size="large")] * (s % 3) + [dict(size="small")] * (s % 2)
            out.append(dict(seq=f"{s + 1:02d}", frame=i, image=f"{s + 1:02d}/images/{i:03d}.jpg", boxes=boxes))
    return out


def test_split_b_never_shares_a_sequence_and_follows_the_rule():
    frames = fake_frames()
    seqs, _ = split_b(frames)
    everything = seqs["train"] + seqs["val"] + seqs["test"]
    assert len(everything) == len(set(everything)) == 12
    for part in ("val", "test"):
        inside = [f for f in frames if f["seq"] in seqs[part]]
        for size in ("large", "small"):
            assert count(inside, size) >= 0.10 * count(frames, size)
    assert split_b(frames) == split_b(frames)  # same seed, same split


def test_impossible_rule_fails_loudly():
    with pytest.raises(RuntimeError):
        split_b(fake_frames(), min_share=0.9, max_tries=50)


def test_split_a_has_the_asked_sizes_and_no_repeated_frame():
    frames = every_nth(fake_frames())
    assert len(frames) == 120
    a = split_a(frames, dict(train=80, val=20, test=20))
    assert [len(a[p]) for p in ("train", "val", "test")] == [80, 20, 20]
    assert len(set(a["train"] + a["val"] + a["test"])) == 120
