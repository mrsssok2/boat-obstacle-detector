# Data notes: MODD2

Source: MODD2 (Multi-modal Obstacle Detection Dataset 2), ViCoS Lab, University of Ljubljana. Paper: Bovcon et al., 2018.
RSKD Labs allowed it because the server of the first MODD dataset is down.
Licence: we found none, only a request to cite the papers. So no MODD2 pictures go into this repo.

28 sequences from 5 recordings, 11,703 labelled left-camera frames of 1278x958 pixels, 24,481 boxes. Counted by us from the label files.

## What we use
- The left camera only. The right camera shows almost the same picture.
- Every 5th frame, starting at the 3rd frame of each sequence: 2,335 frames.
- Pictures are saved at 960x720. Boxes are scaled in the same way.
- Boxes in the files are x, y, width, height. We turn them into x1, y1, x2, y2.
- Size: "large" touches the water edge or lies above it, "small" is completely on the water. This is the rule in the dataset's own code. A "large" object can still have few pixels.

## Odd things, and how we handle each
| What is odd | How we found it | What we do |
|---|---|---|
| **The first frame of many sequences has no boxes, although the next frame has some** (for example 0 boxes, then 7). The labels are missing, the sea is not empty. | Compared the number of boxes in the first frames of all 28 sequences | Start at the 3rd frame, so a first frame is never used |
| **Two frames are in two sequences:** 62671 (recording kope67) and 11800 (kope71). One copy has boxes (7 and 1), the other has none. | Looked for the same frame number twice in one recording | Both copies are skipped by our frame choice. The code stops if a frame ever appears twice |
| **5 boxes have no size** (width or height 0), all in kope67 | Counted boxes with width or height 0 | Boxes under 1 pixel are dropped and reported |
| A few boxes stick out of the picture | Compared the corners with the picture size | Cut to the picture and reported |
| **One sequence has no boxes at all:** kope75, frames 37550-37860 | Counted boxes per sequence | We looked at 4 of its pictures: it is open water, so the empty labels are right. Kept as examples without obstacles |
| **35 left pictures have no label file.** All lie outside the frame range in the name of their sequence. | Compared the list of pictures with the list of label files | Never used. "No label file" does not mean "no obstacle" |
| Labels sometimes disappear for 1-2 frames and come back (9 times) | Looked for short gaps between frames with boxes | Kept. It is rare, and changing labels by hand would be hard to defend |
| 510 label files have infinite numbers in the water edge | Checked for values that are not finite | Those points are ignored, as in the dataset's own code |
| **The objects are tiny.** Half of the boxes are under 13 pixels high in the full picture. | Height of all boxes | We compare input sizes 640 and 960. Expect a low mAP50: for a box 8 pixels high, an error of 2-3 pixels can already push IoU under 0.5 |
| **Some sequences follow each other directly** (for example 61851-62671 and 62671-63461) | Frame numbers in the sequence names | Sequences less than 1,000 frames apart stay in the same part of Split B |
| **The box of a sailing boat covers only the hull, not the mast** (for example kope67, frame 62873) | Looked at frames with boxes drawn | Kept. But a COCO model puts the box around the whole boat, so a correct find can fail the IoU 0.5 test. Important when we explain the baseline |
| The pictures have a green tint and the sky is often fully white | Looked at frames | Kept. That is how this camera sees |
| **10 boxes are in our labels twice,** exactly the same (8 of them in the cruise ship sequence, frames 22057-22077 of kope81) | Ultralytics reported "duplicate labels removed" when we tested the training data | The second copy is dropped and reported. Nobody could find it, so it would always count as missed |
| **Boats in a harbour or at the edge of the picture are often not labelled** (for example kope75, frame 62302, and kope81, frame 917) | Looked at 20 random frames | Kept. But a detector that finds such a boat gets a false alarm |
| **One group has 77% of all small boxes** (kope67, 60561-63461) | Counted boxes per group | Changed the rule for Split B (decision 5) |

## COCO baseline (YOLO11n, class "boat", input 640, no training)
Scored on 2,335 frames, before the 10 double boxes were removed. The final numbers are in `results/`.
- mAP50 on all frames: 0.13.
- **What it never finds:** obstacles under 8 pixels high at 960x720. It found 0 of 1,932 at confidence 0.25. These are 39% of all boxes.
- COCO has no class for buoys, poles or floating wood, so we expect it to miss those too. We did not measure this per type, because MODD2 does not say what each box shows.
- 475 of its false alarms are in two harbour sequences with many moored boats without labels.
