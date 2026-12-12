import base64, io, logging, os, time, threading
from contextlib import asynccontextmanager
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image, ImageOps, ImageDraw, ImageFont
from .engine import MODEL, load, prepare, decode, np

LIMIT = 8 * 1024**2
# Frozen validation choice. The client cannot override this operating point.
DEFAULT_CONFIDENCE = 0.70
slot = threading.BoundedSemaphore(1)


@asynccontextmanager
async def lifespan(app):
    app.state.model = None
    try:
        app.state.model = load()
    except Exception:
        logging.warning("E4 unavailable. Check private model configuration.")
    yield
    app.state.model = None


app = FastAPI(lifespan=lifespan)


@app.middleware("http")
async def limit(request, call_next):
    if request.method == "POST":
        n = request.headers.get("content-length", "")
        if not n.isdigit():
            return JSONResponse({"detail": "Content-Length required"}, 411)
        if int(n) > LIMIT + 65536:
            return JSONResponse({"detail": "Upload exceeds 8 MiB"}, 413)
    return await call_next(request)


app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health():
    return {"ready": app.state.model is not None}


@app.get("/api/model")
def model():
    return dict(
        **health(),
        name=MODEL,
        input=[640, 640],
        classes=["Speed breaker"],
        runtime="ONNX Runtime CPU",
        preprocessing="letterbox",
        confidence_threshold=DEFAULT_CONFIDENCE,
        nms_iou=0.70,
    )


@app.get("/api/research/metrics")
def metrics():
    return dict(
        source="Reported research test metrics (percent)",
        precision=97.93,
        recall=97,
        map50=97.66,
        map50_95=69.56,
        day=96.95,
        night=99.69,
        prepared=2475,
        train=2166,
        validation=206,
        test=103,
        day_count=59,
        night_count=44,
    )


@app.post("/api/predict")
def predict(file: UploadFile = File(...)):
    # Server policy only. Ignore legacy clients sending a confidence field.
    if not slot.acquire(False):
        raise HTTPException(429, "CPU busy. Try again shortly.")
    try:
        if file.size and file.size > LIMIT:
            raise HTTPException(413, "Maximum file size is 8 MiB.")
        try:
            with Image.open(file.file, formats=["JPEG", "PNG", "WEBP"]) as src:
                if (
                    max(src.size) > 4096
                    or src.width * src.height > 4000000
                    or getattr(src, "is_animated", False)
                ):
                    raise HTTPException(
                        413, "Use a still image up to 4 MP and 4096 px per side."
                    )
                im = ImageOps.exif_transpose(src).convert("RGB")
        except (OSError, ValueError, Image.DecompressionBombError, SyntaxError):
            raise HTTPException(415, "Choose a valid JPEG, PNG or WebP image.")
        s = app.state.model
        if s is None:
            raise HTTPException(
                503, "Verified E4 weights unavailable. Detection is offline."
            )
        x, info = prepare(np.asarray(im))
        start = time.perf_counter()
        try:
            output = s.run(None, {"images": x})[0]
            elapsed = (time.perf_counter() - start) * 1000
            det = decode(output, info, DEFAULT_CONFIDENCE)
        except Exception:
            logging.exception("E4 error")
            raise HTTPException(500, "Inference failed.")
        draw = ImageDraw.Draw(im)
        size = max(13, im.width // 48)
        font = ImageFont.load_default(size=size)
        for d in det:
            box = d["box"]
            draw.rectangle(box, outline="#14ffda", width=max(2, size // 6))
            draw.text(
                (max(0, min(box[0], im.width - size * 11)), max(0, box[1] - size - 4)),
                f"Speed breaker {d['confidence']:.1%}",
                font=font,
                fill="#14ffda",
                stroke_width=2,
                stroke_fill="black",
            )
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=93)
        return dict(
            model=MODEL,
            detected=bool(det),
            count=len(det),
            detections=det,
            inference_ms=round(elapsed, 2),
            width=im.width,
            height=im.height,
            annotated="data:image/jpeg;base64,"
            + base64.b64encode(buf.getvalue()).decode(),
        )
    finally:
        slot.release()
