r"""Run the project ball detector (models/ball/own_best.onnx) on CPU over every clip and cache ALL candidates (conf >= 0.05, <= 10 per frame)
in the same NPZ format the Colab run produced: data/pose2/ownball_r2yt/<name>.ball.npz (frame, box xyxy, conf, n_frames, width, height).
Names follow data/pose2/ownball (clips_D1_x.mp4 / plos_s001.ogv)."""
import sys, time
from pathlib import Path
import cv2, numpy as np
ROOT = Path(r"D:\NITS"); sys.path.insert(0, str(ROOT))
import src.ball_detect as bd
bd.L = dict(bd.L); bd.L["conf"] = 0.05           # this process only
det = bd.BallDetector(str(ROOT / "models/ball/own_best.onnx"))
OUT = ROOT / "data/pose2/ownball_r2yt"; OUT.mkdir(parents=True, exist_ok=True)
base = ROOT / "data/open"; vids = sorted(p for p in base.rglob("*") if p.suffix.lower() in (".ogv", ".mp4"))
for v in vids:
    nm = v.relative_to(base).as_posix().replace("/", "_"); out = OUT / f"{nm}.ball.npz"
    if out.exists(): print("have", nm, flush=True); continue
    cap = cv2.VideoCapture(str(v)); F, B, C = [], [], []; i = 0; t = time.time()
    while True:
        ok, fr = cap.read()
        if not ok: break
        for c in sorted(det(fr), key=lambda c: -c["conf"])[:10]: F.append(i); B.append(np.asarray(c["box"], float)); C.append(c["conf"])
        i += 1
    np.savez_compressed(out, frame=np.array(F, dtype=np.int32), box=np.array(B, dtype=np.float32).reshape(-1, 4), conf=np.array(C, dtype=np.float32), n_frames=i, width=int(cap.get(3)), height=int(cap.get(4)))
    print(f"DONE {nm} frames={i} dets={len(F)} {time.time() - t:.0f}s", flush=True)
print("ALL_DONE", flush=True)
