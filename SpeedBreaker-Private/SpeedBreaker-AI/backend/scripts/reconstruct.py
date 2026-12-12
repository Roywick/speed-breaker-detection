from pathlib import Path
import sys, torch, yaml
from ultralytics.nn import tasks

ASSETS = Path(__file__).resolve().parents[2] / "research_assets"
sys.path.insert(0, str(ASSETS))
from attention import CBAM


def build():
    cfg = yaml.safe_load((ASSETS / "yolo11s_cbam_neck.yaml").read_text())
    cfg.update(scale="s", nc=1)
    layers = cfg["backbone"] + cfg["head"]
    assert layers[14] == [-1, 1, "SpeedBreakerCBAM", []]
    assert [layers[i][0] for i in (12, 16, 19, 22, 24)] == [
        [-1, 6],
        [-1, 4],
        [-1, 13],
        [-1, 10],
        [17, 20, 23],
    ]
    channels = int(layers[13][3][0] * cfg["scales"]["s"][1])
    tasks.SpeedBreakerCBAM = CBAM
    layers[14][3].append(channels)
    m = tasks.DetectionModel(cfg, verbose=False).cpu().eval()
    assert (
        m.stride.tolist() == [8, 16, 32]
        and m.model[13].cv2.conv.out_channels == channels == 256
    )
    assert m.model[24].nc == 1
    print("Graph verified", len(m.state_dict()), "entries")
    return m


def restore():
    m = build()
    state = torch.load(
        ASSETS / "yolo11s_v4_cbam_neck_state_dict.pt",
        map_location="cpu",
        weights_only=True,
    )
    print(type(state), list(state)[:4])
    for k in ("state_dict", "model_state_dict", "model"):
        if isinstance(state.get(k), dict):
            state = state[k]
            break
    target = m.state_dict()
    for prefix in ("module.", "_orig_mod.", "model."):
        if set(state) != set(target) and all(k.startswith(prefix) for k in state):
            candidate = {k[len(prefix) :]: v for k, v in state.items()}
            if prefix != "model." or set(candidate) == set(target):
                state = candidate
    bad = {
        k: (tuple(state[k].shape), tuple(target[k].shape))
        for k in target.keys() & state.keys()
        if state[k].shape != target[k].shape
    }
    missing = target.keys() - state.keys()
    extra = state.keys() - target.keys()
    print("Missing", missing, "unexpected", extra, "incompatible", bad)
    if missing or extra or bad:
        raise ValueError("Checkpoint mismatch")
    m.load_state_dict(state, strict=True)
    return m.eval()


if __name__ == "__main__":
    torch.set_num_threads(2)
    build() if "--graph" in sys.argv else restore()
