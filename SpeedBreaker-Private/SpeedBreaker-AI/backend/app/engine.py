import os
from .private import private_session
import numpy as np
import cv2
import onnxruntime as ort
import hashlib, json
from pathlib import Path

MODEL = "YOLO11s + Neck CBAM (E4)"
ROOT = Path(__file__).resolve().parents[1] / "models"
FILE = ROOT / "e4.onnx"


def session(path):
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    s = ort.InferenceSession(str(path), opts, providers=["CPUExecutionProvider"])
    if [i.shape for i in s.get_inputs()] != [[1, 3, 640, 640]] or [
        o.shape for o in s.get_outputs()
    ] != [[1, 5, 8400]]:
        raise ValueError("Unexpected E4 dimensions")
    return s


def load():
    if os.getenv("RENDER") or os.getenv("HF_REPO_ID"):
        return private_session(session)
    report = json.loads((ROOT / "validation.json").read_text())
    if (
        not report["passed"]
        or report["sha256"] != hashlib.sha256(FILE.read_bytes()).hexdigest()
    ):
        raise ValueError("Validation mismatch")
    return session(FILE)


def prepare(rgb):
    h, w = rgb.shape[:2]
    r = 640 / max(w, h)
    x, y = max(1, round(w * r)), max(1, round(h * r))
    l, t = (640 - x) // 2, (640 - y) // 2
    a = np.full((640, 640, 3), 114, np.uint8)
    a[t : t + y, l : l + x] = cv2.resize(rgb, (x, y))
    return np.ascontiguousarray(a.transpose(2, 0, 1)[None], dtype=np.float32) / 255, (
        r,
        l,
        t,
        w,
        h,
    )


def decode(output, info, threshold):
    r, l, t, w, h = info
    # E4 exports decoded pixel xywh and one sigmoid class probability.
    # No objectness channel, second sigmoid, or embedded NMS.
    if output.shape != (1, 5, 8400) or not 0 <= threshold <= 1:
        raise ValueError("Unexpected E4 output or confidence threshold")
    rows = output[0].T
    if not np.isfinite(rows).all():
        raise ValueError("Invalid model output")
    scores = rows[:, 4]
    rows = rows[
        (scores > threshold) & (scores <= 1) & (rows[:, 2] > 0) & (rows[:, 3] > 0)
    ]
    if not len(rows):
        return []
    boxes = rows[:, :4].copy()
    boxes[:, :2] -= boxes[:, 2:] / 2
    keep = cv2.dnn.NMSBoxes(boxes.tolist(), rows[:, 4].tolist(), float(threshold), 0.7)
    result = []
    for i in list(keep)[:300]:
        x, y, b, d = boxes[i]
        coords = np.clip(
            (np.array([x, y, x + b, y + d]) - [l, t, l, t]) / r, 0, [w, h, w, h]
        )
        if coords[2] > coords[0] and coords[3] > coords[1]:
            result.append(
                dict(
                    label="Speed breaker",
                    confidence=float(rows[i, 4]),
                    box=coords.tolist(),
                )
            )
    return result
