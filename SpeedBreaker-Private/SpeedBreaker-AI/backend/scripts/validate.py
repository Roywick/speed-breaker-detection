from reconstruct import restore, ASSETS, torch, sys, Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.engine import ROOT, FILE, prepare, decode, session, hashlib, json, np
from PIL import Image, ImageOps


@torch.inference_mode()
def validate():
    torch.set_num_threads(2)
    m = restore()
    src = ROOT / "candidate.onnx"
    s = session(src)
    paths = sorted((ASSETS / "test/test/images").glob("*.jpg"))
    if len(paths) != 103:
        raise ValueError("Expected 103 images")
    errors = np.zeros(2)
    count = 0
    for p in paths:
        with Image.open(p) as im:
            x, info = prepare(np.asarray(ImageOps.exif_transpose(im).convert("RGB")))
        a = m(torch.from_numpy(x))[0].numpy()
        b = s.run(None, {"images": x})[0]
        np.testing.assert_allclose(a[:, :4], b[:, :4], atol=0.1, rtol=0)
        np.testing.assert_allclose(a[:, 4], b[:, 4], atol=0.0001, rtol=0)
        left, right = [decode(v, info, 0.25) for v in (a, b)]
        if len(left) != len(right):
            raise ValueError(p.name)
        count += len(left)
        for u, v in zip(left, right):
            errors = np.maximum(
                errors,
                [
                    np.max(np.abs(np.subtract(u["box"], v["box"]))),
                    abs(u["confidence"] - v["confidence"]),
                ],
            )
    if not count or errors[0] > 0.5 or errors[1] > 0.0001:
        raise ValueError((count, errors))
    report = dict(
        passed=True,
        images=len(paths),
        detections=count,
        max_pixel_error=errors[0],
        max_score_error=errors[1],
        sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
    )
    del s
    src.replace(FILE)
    (ROOT / "validation.json").write_text(json.dumps(report, indent=2))
    print(report)


if __name__ == "__main__":
    validate()
