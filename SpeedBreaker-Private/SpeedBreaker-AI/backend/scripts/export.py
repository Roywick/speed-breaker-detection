import torch, onnx
from reconstruct import restore, Path


@torch.no_grad()
def export():
    torch.set_num_threads(2)
    model = restore()
    head = model.model[-1]
    head.export = True
    head.format = "onnx"
    head.dynamic = False
    path = Path(__file__).resolve().parents[1] / "models" / "candidate.onnx"
    path.parent.mkdir(exist_ok=True)
    torch.onnx.export(
        model,
        torch.zeros(1, 3, 640, 640),
        str(path),
        dynamo=False,
        opset_version=17,
        input_names=["images"],
        output_names=["predictions"],
    )
    onnx.checker.check_model(str(path), full_check=True)


if __name__ == "__main__":
    export()
