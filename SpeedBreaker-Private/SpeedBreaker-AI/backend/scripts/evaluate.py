"""Re-evaluate the annotated split using Ultralytics detection metrics."""

from reconstruct import ASSETS, restore, torch
from ultralytics.models.yolo.detect import DetectionValidator
import yaml, json

if __name__ == "__main__":
    torch.set_num_threads(2)
    model = restore()
    model.names = {0: "Speed-Breaker"}
    root = ASSETS / "test/test"
    assert len(list((root / "images").glob("*.jpg"))) == 103
    data = ASSETS / "evaluation.yaml"
    data.write_text(
        yaml.safe_dump(
            dict(
                path=str(root.resolve()),
                train="images",
                val="images",
                test="images",
                names=model.names,
            )
        )
    )
    validator = DetectionValidator(
        args=dict(
            data=str(data),
            split="test",
            imgsz=640,
            batch=8,
            workers=0,
            device="cpu",
            half=False,
            conf=0.001,
            iou=0.7,
            max_det=300,
            plots=False,
            save_json=False,
            project=str(ASSETS / "evaluation"),
            name="e4",
            exist_ok=True,
        )
    )
    metrics = validator(model=model)
    print(metrics)
    (ASSETS / "metrics.json").write_text(json.dumps(metrics, indent=2))
