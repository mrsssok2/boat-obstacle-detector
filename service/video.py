"""Read a clip, detect on every frame, write an annotated H.264 MP4 (the format browsers can play)."""
import subprocess

import cv2
import imageio_ffmpeg

MAX_SECONDS = 20
MAX_FPS = 60
MAX_SIDE = 1920


class BadClip(ValueError):
    """The user's clip cannot be used. The message is shown to the user."""


def draw(img, boxes, scores):
    for (x1, y1, x2, y2), s in zip(boxes, scores):
        p1, p2 = (round(x1), round(y1)), (round(x2), round(y2))
        cv2.rectangle(img, p1, p2, (0, 140, 255), 2)
        cv2.putText(img, f"{s:.2f}", (p1[0], max(12, p1[1] - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 140, 255), 1, cv2.LINE_AA)
    return img


def process_clip(detector, src, dst, conf, to_json):
    cap = cv2.VideoCapture(str(src))
    writer = None
    try:
        fps = cap.get(cv2.CAP_PROP_FPS) if cap.isOpened() else 0
        ok, img = cap.read() if cap.isOpened() else (False, None)
        if not ok:
            raise BadClip("This file is not a video we can read. Please upload an MP4, MOV, AVI or WebM clip.")
        if not 1 <= fps <= MAX_FPS:
            raise BadClip(f"The clip must have between 1 and {MAX_FPS} frames per second; this one reports {fps:.0f}.")
        h, w = img.shape[:2]
        if max(w, h) > MAX_SIDE:
            raise BadClip(f"The clip is {w}x{h}. The longest side can be at most {MAX_SIDE} pixels.")
        too_long = BadClip(f"The clip is longer than {MAX_SECONDS} seconds. Please upload a shorter one.")
        limit = int(MAX_SECONDS * fps + 1)              # one spare frame for rounding
        if cap.get(cv2.CAP_PROP_FRAME_COUNT) > limit:   # quick check; the header can be wrong, so we count below too
            raise too_long
        writer = subprocess.Popen(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
             "-s", f"{w}x{h}", "-r", f"{fps}", "-i", "-", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",  # H.264 needs even sides
             "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)],
            stdin=subprocess.PIPE)
        frames = []
        while ok:
            if len(frames) >= limit:
                raise too_long
            boxes, scores = detector.detect(img, conf)
            frames.append(dict(frame=len(frames), time_s=round(len(frames) / fps, 3), boxes=to_json(boxes, scores)))
            writer.stdin.write(draw(img, boxes, scores).tobytes())
            ok, img = cap.read()
        writer.stdin.close()
        if writer.wait() != 0:
            raise RuntimeError("ffmpeg could not write the annotated clip")
        return dict(width=w, height=h, fps=fps, frame_count=len(frames), frames=frames)
    finally:
        cap.release()
        if writer and writer.poll() is None:
            writer.kill()
            writer.wait()
