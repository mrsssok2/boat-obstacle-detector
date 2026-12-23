"""The model service. nginx (gateway/) stands in front of it and is the only address users see."""
import os
import re
import tempfile
import threading
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, Query, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from boatdet.detector import Detector, decode_image
from service.video import BadClip, process_clip

MODEL_DIR = os.environ.get("MODEL_DIR", "models")
CLIP_DIR = Path(os.environ.get("CLIP_DIR", Path(tempfile.gettempdir()) / "boatdet_clips"))
KEEP_SECONDS = 3600               # annotated clips are deleted after an hour
MAX_IMAGE_BYTES = 20 * 1024 ** 2
state = {}
one_clip = threading.Lock()       # a clip uses the whole CPU, so we take one at a time


@asynccontextmanager
async def lifespan(app):
    CLIP_DIR.mkdir(parents=True, exist_ok=True)
    state["detector"] = Detector(MODEL_DIR)
    yield
    state.clear()


app = FastAPI(title="Boat obstacle detector", lifespan=lifespan)


# Every error has the same shape: {"error": "a sentence a person can read"}
@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, e: StarletteHTTPException):
    return JSONResponse({"error": e.detail}, e.status_code)


@app.exception_handler(RequestValidationError)
async def input_error(request: Request, e: RequestValidationError):
    parts = [f"{x['loc'][-1]}: {x['msg']}" for x in e.errors()]
    return JSONResponse({"error": "Bad request. " + "; ".join(parts)}, 422)


Conf = Annotated[float, Query(ge=0.01, le=1, description="Show only boxes with at least this score")]


def to_json(boxes, scores):
    """Numbers are not rounded, so the API gives exactly the boxes of the evaluation script."""
    return [dict(zip(("x1", "y1", "x2", "y2", "score"), map(float, (*b, s)))) for b, s in zip(boxes, scores)]


@app.get("/health")
def health():
    d = state.get("detector")
    if d is None:
        return JSONResponse({"model": None, "version": None, "ready": False}, 503)
    return {"model": d.info["name"], "version": d.info["version"], "ready": True}


@app.post("/detect")
def detect(file: Annotated[UploadFile, File()], conf: Conf = 0.25):
    data = file.file.read(MAX_IMAGE_BYTES + 1)
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "The image is larger than 20 MB.")
    img = decode_image(data)
    if img is None:
        raise HTTPException(400, "This file is not an image we can read. Please upload a JPG or PNG.")
    d = state["detector"]
    return {"model": d.info["name"], "width": img.shape[1], "height": img.shape[0], "conf": conf,
            "boxes": to_json(*d.detect(img, conf))}


@app.post("/detect/video")
def detect_video(file: Annotated[UploadFile, File()], conf: Conf = 0.25):
    if not one_clip.acquire(blocking=False):
        raise HTTPException(503, "Another clip is being processed. Please try again in a moment.")
    try:
        for old in CLIP_DIR.glob("*.mp4"):
            if time.time() - old.stat().st_mtime > KEEP_SECONDS:
                old.unlink()
        clip_id = uuid.uuid4().hex
        out = CLIP_DIR / f"{clip_id}.mp4"
        d = state["detector"]
        with tempfile.NamedTemporaryFile(suffix=".upload") as tmp:
            while chunk := file.file.read(1024 ** 2):
                tmp.write(chunk)
            tmp.flush()
            try:
                result = process_clip(d, tmp.name, out, conf, to_json)
            except BaseException as e:
                out.unlink(missing_ok=True)  # do not leave half a clip behind
                if isinstance(e, BadClip):
                    raise HTTPException(400, str(e))
                raise
        return {"model": d.info["name"], "conf": conf, "video_url": f"/videos/{clip_id}.mp4", **result}
    finally:
        one_clip.release()


@app.get("/videos/{name}")
def get_video(name: str):
    path = CLIP_DIR / name
    if not re.fullmatch(r"[0-9a-f]{32}\.mp4", name) or not path.is_file():
        raise HTTPException(404, "This clip does not exist or was deleted. Clips are kept for one hour.")
    return FileResponse(path, media_type="video/mp4")
