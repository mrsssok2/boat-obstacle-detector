"""SYNTHETIC DATA: made-up frames, only to test the split rules."""
import pytest

from boatdet.splits import count, make_groups, split_a, split_b


def fake_frames():
    out = []
    for s in range(22):
        seq = f"kope{60 + s}-00-00000000-00000150"
        for i in range(2, 150, 5):
            boxes = [dict(size="large")] * (s % 3) + [dict(size="small")] * (s % 2)
            out.append(dict(seq=seq, frame=i, image=f"{seq}/images/{i:08d}L.jpg", boxes=boxes))
    return out


def test_close_sequences_stay_together_but_not_across_recordings():
    a, b, c, d = ("kope67-00-00000100-00000200", "kope67-00-00001100-00001200", "kope67-00-00002200-00002300", "kope71-01-00002310-00002400")
    assert make_groups([d, c, b, a]) == [[a, b], [c], [d]]  # pauses: 900, 1000, other recording


def test_split_b_never_shares_a_group_and_follows_the_rule():
    frames = fake_frames()
    seqs, _ = split_b(frames)
    everything = seqs["train"] + seqs["val"] + seqs["test"]
    assert len(everything) == len(set(everything)) == 22
    for part, share in (("train", 0.50), ("val", 0.05), ("test", 0.05)):
        inside = [f for f in frames if f["seq"] in seqs[part]]
        for size in ("large", "small"):
            assert count(inside, size) >= share * count(frames, size)
    assert split_b(frames) == split_b(frames)  # same seed, same split


def test_impossible_rule_fails_loudly():
    with pytest.raises(RuntimeError):
        split_b(fake_frames(), min_share=0.9, max_tries=50)


def test_split_a_has_the_asked_sizes_and_no_repeated_frame():
    frames = fake_frames()[:120]
    a = split_a(frames, dict(train=80, val=20, test=20))
    assert [len(a[p]) for p in ("train", "val", "test")] == [80, 20, 20]
    assert len(set(a["train"] + a["val"] + a["test"])) == 120
