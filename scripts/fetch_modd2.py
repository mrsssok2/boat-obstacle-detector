"""Get only the MODD2 frames we need, without downloading the whole 6 GB zip.

A zip file has an index at its end. We read the index first, then ask the server only for the bytes of the pictures
we want (every 5th left-camera frame) and save them 960 pixels wide. Safe to run again: finished pictures are skipped.

Usage: python scripts/fetch_modd2.py data/modd2
"""
import http.client
import io
import sys
import threading
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from boatdet.labels import H, W, frame_number, wanted  # noqa: E402

HOST, BASE = "box.vicos.si", "/borja/modd2_dataset/"
VIDEO, LABELS = BASE + "MODD2_video_data.zip", BASE + "MODD2_annotations_v2.zip"
WORKERS = 6
local = threading.local()


def get_range(first, last):
    """Bytes first..last of the video zip. Keeps one connection per worker and tries again if it breaks."""
    for attempt in range(5):
        try:
            if not hasattr(local, "con"):
                local.con = http.client.HTTPSConnection(HOST, timeout=30)
            local.con.request("GET", VIDEO, headers={"Range": f"bytes={first}-{last}"})
            reply = local.con.getresponse()
            data = reply.read()
            if reply.status == 206 and len(data) == last - first + 1:
                return data
            error = f"status {reply.status}, {len(data)} bytes"
        except (OSError, http.client.HTTPException) as e:
            error = repr(e)
        local.__dict__.pop("con", None)
    raise RuntimeError(f"server problem after 5 tries: {error}")


class RemoteFile(io.RawIOBase):
    """Lets zipfile read the index of the zip on the server."""

    def __init__(self):
        req = urllib.request.Request(f"https://{HOST}{VIDEO}", method="HEAD")
        self.size, self.pos = int(urllib.request.urlopen(req, timeout=30).headers["Content-Length"]), 0

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def readinto(self, buf):
        n = min(len(buf), self.size - self.pos)
        if n <= 0:
            return 0
        buf[:n] = get_range(self.pos, self.pos + n - 1)
        self.pos += n
        return n


def save_frame(info, out):
    """Download one picture, check it, shrink it, save it."""
    header = 30 + len(info.filename.encode()) + 256  # 256 = room for optional extra fields
    raw = get_range(info.header_offset, info.header_offset + header + info.compress_size - 1)
    if raw[:4] != b"PK\x03\x04":
        raise RuntimeError(f"{info.filename}: not where the index says")
    start = 30 + int.from_bytes(raw[26:28], "little") + int.from_bytes(raw[28:30], "little")
    data = raw[start:start + info.compress_size]
    if info.compress_type == zipfile.ZIP_DEFLATED:
        data = zlib.decompress(data, -15)
    if zlib.crc32(data) != info.CRC:                 # the zip stores a check number for every file
        raise RuntimeError(f"{info.filename}: damaged download")
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    small = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_suffix(".part.jpg")
    cv2.imwrite(str(part), small, [cv2.IMWRITE_JPEG_QUALITY, 95])
    part.rename(out)                                 # a broken-off run never leaves half a picture


if __name__ == "__main__":
    root = Path(sys.argv[1])
    ann = root / "annotations"
    if not ann.exists():
        with zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f"https://{HOST}{LABELS}", timeout=120).read())) as z:
            z.extractall(root / "annotations.part")
        (root / "annotations.part").rename(ann)
    labelled = {(p.parts[-3], frame_number(p.name)) for p in ann.rglob("*.mat")}
    index = zipfile.ZipFile(io.BufferedReader(RemoteFile(), 1 << 20)).infolist()
    left = {(i.filename.split("/")[1], frame_number(i.filename)): i for i in index
            if "/frames/" in i.filename and i.filename.endswith("L.jpg")}
    print(f"{len(left)} left pictures, {len(labelled)} label files")
    print("pictures without labels (never used):", sorted(set(left) - labelled))
    print("labels without a picture (never used):", sorted(labelled - set(left)))
    jobs = []
    for (seq, n), info in sorted(left.items()):
        out = root / "frames" / seq / "images" / f"{n:08d}L.jpg"
        if (seq, n) in labelled and wanted(seq, n) and not out.exists():
            jobs.append((info, out))
    print(f"{len(jobs)} pictures to fetch, {sum(i.compress_size for i, _ in jobs) / 1e6:.0f} MB", flush=True)
    with ThreadPoolExecutor(WORKERS) as pool:
        for k, _ in enumerate(pool.map(lambda j: save_frame(*j), jobs), 1):
            if k % 200 == 0:
                print(k, "done", flush=True)
    print("finished")
