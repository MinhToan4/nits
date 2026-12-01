r"""Convert browser ball labels (ball_labels*.json) into YOLO ball datasets (class 0 = Basketball). Appends; safe to run per round.
Usage: python tools/import_ball_labels.py ball_labels2.json [label_ball2]     (second arg = folder under data/ holding images/)
Splits: train/holdout -> data/datasets/own_ball/{train,holdout}; yt -> data/datasets/own_ball_yt/train (YouTube-derived: RESEARCH ONLY,
never ship a model trained on it). 'No ball' frames get EMPTY label files (real negatives). Holdout frames must never be trained on."""
import json, shutil, sys
from pathlib import Path
ROOT = Path(r"D:\NITS"); labels = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
SRC = ROOT / "data" / (sys.argv[2] if len(sys.argv) > 2 else "label_ball")
n = {}; bad = 0
for it in labels:
    sp = it["split"]; base = ROOT / "data/datasets" / ("own_ball_yt" if sp == "yt" else "own_ball"); sp_dir = "train" if sp == "yt" else sp
    (base / sp_dir / "images").mkdir(parents=True, exist_ok=True); (base / sp_dir / "labels").mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC / "images" / (it["id"] + ".jpg"), base / sp_dir / "images" / (it["id"] + ".jpg"))
    lines = []
    if it["box"]:
        x0, y0, x1, y1 = it["box"]; W, H = it["w"], it["h"]; x0, x1 = max(0, x0), min(W, x1); y0, y1 = max(0, y0), min(H, y1)
        if x1 - x0 < 2 or y1 - y0 < 2: bad += 1; continue
        lines.append(f"0 {(x0 + x1) / 2 / W:.6f} {(y0 + y1) / 2 / H:.6f} {(x1 - x0) / W:.6f} {(y1 - y0) / H:.6f}")
    k = (sp, "ball" if lines else "no_ball"); n[k] = n.get(k, 0) + 1
    (base / sp_dir / "labels" / (it["id"] + ".txt")).write_text("\n".join(lines), encoding="utf-8")
for base, nm in (("own_ball", "Basketball"), ("own_ball_yt", "Basketball")):
    d = ROOT / "data/datasets" / base
    if d.exists(): (d / "data.yaml").write_text(f"path: {d.as_posix()}\ntrain: train/images\nval: holdout/images\nnc: 1\nnames: ['{nm}']\n")
print("imported:", n, "| degenerate boxes skipped:", bad)
