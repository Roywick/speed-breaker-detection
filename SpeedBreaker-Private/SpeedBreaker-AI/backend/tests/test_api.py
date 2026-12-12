import io
import pytest
from fastapi.testclient import TestClient
from PIL import Image
from app.main import app, LIMIT
from app.engine import prepare, decode, np


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def photo(size=(300, 200), fmt="PNG"):
    b = io.BytesIO()
    Image.new("RGB", size, "red").save(b, fmt)
    return b.getvalue()


def test_info(client):
    assert (
        client.get("/health").json()["ready"]
        == client.get("/api/model").json()["ready"]
    )
    assert client.get("/api/research/metrics").json()["test"] == 103


@pytest.mark.parametrize(
    "data,score,status",
    [
        (b"broken", 0.25, 415),
        (photo(), 1.5, 422),
        (b"x" * (LIMIT + 1), 0.25, 413),
        (photo((6001, 1)), 0.25, 413),
    ],
)
def test_errors(client, data, score, status):
    assert (
        client.post(
            "/api/predict", files={"file": ("a.jpg", data)}, data={"confidence": score}
        ).status_code
        == status
    )


@pytest.mark.parametrize("fmt", ["PNG", "JPEG", "WEBP"])
def test_offline(client, fmt):
    app.state.model = None
    assert (
        client.post(
            "/api/predict", files={"file": ("image", photo(fmt=fmt))}
        ).status_code
        == 503
    )


def test_geometry():
    x, info = prepare(np.asarray(Image.new("RGB", (320, 160), "red")))
    assert x.shape == (1, 3, 640, 640)
    assert x[0, :, 200, 200].tolist() == [1, 0, 0]
    assert np.isclose(x[0, 0, 0, 0], 114 / 255)
    raw = np.array(
        [[[320, 320, 320, 160, 0.9], [321, 320, 320, 160, 0.7]]], dtype=np.float32
    ).transpose(0, 2, 1)
    d = decode(raw, info, 0.25)
    assert len(d) == 1 and d[0]["box"] == [80, 40, 240, 120]
    assert decode(raw, info, 0.95) == []


def test_validated_model(client):
    from pathlib import Path
    import base64

    root = Path(__file__).resolve().parents[1]
    if not (root / "models/validation.json").exists():
        pytest.skip("No private validation artifact")
    assert client.get("/health").json()["ready"]
    images = root.parent / "research_assets/test/test/images"
    if not images.exists():
        pytest.skip("Private images unavailable")
    for case in ("SB0123", "SB0725", "SB0035", "SB0027", "SB0188"):
        path = next(images.glob(case + "_*.jpg"))
        response = client.post(
            "/api/predict", files={"file": (path.name, path.read_bytes())}
        )
        assert response.status_code == 200
        d = response.json()
        assert d["inference_ms"] > 0
        assert d["count"] == len(d["detections"])
        assert d["detected"] == bool(d["count"])
        decoded = Image.open(io.BytesIO(base64.b64decode(d["annotated"].split(",")[1])))
        assert decoded.size == (d["width"], d["height"])
        for obj in d["detections"]:
            x, y, r, b = obj["box"]
            assert 0 <= x < r <= d["width"] and 0 <= y < b <= d["height"]
            assert 0.25 < obj["confidence"] <= 1
