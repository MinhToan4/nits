r"""Ball labelling set, round 2 (browser tool, same as round 1; own storage key and file name).
Sources:
  A) our 14 clips: HARD frames (own detector < 0.25 confidence) + a few easy ones; >=3 frames away from round-1 labels
     and from each other; held-out clips get extra frames (split=holdout, never trained on).
  B) frames from the short YouTube tutorial videos (private research only -> split 'yt'; keep them OUT of any model that ships).
     Suggested boxes come from our own ONNX detector (src/ball_detect.py) running on CPU.
Output: data/label_ball2/{images,items.json,label_ball2.html}"""
import csv
import json
import re
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\NITS"); sys.path.insert(0, str(ROOT))
OUT = ROOT / "data" / "label_ball2"; (OUT / "images").mkdir(parents=True, exist_ok=True)
HOLDOUT = {"clips/D1/mart570_dribble_protect.mp4", "clips/E2/plos_pone_s001_set_shot.ogv",
           "clips/E4/plos_pone_s006_layup_2leg.ogv", "clips/D1/bball_youth_dribble_01.ogv"}
done = {}
for it in json.loads((ROOT / "data/ball_labels.json").read_text(encoding="utf-8")): done.setdefault(it["clip"], []).append(it["frame"])
rows = list(csv.DictReader(open(ROOT / "data/open/clips/MANIFEST.csv", encoding="utf-8")))
seen, clips = set(), []
for r in rows:
    if r["file"] not in seen: seen.add(r["file"]); clips.append(r["file"])
rng = np.random.default_rng(11); items = []


def pick_frames(pool, k, taken, gap=3):
    pool = list(pool); rng.shuffle(pool); out = []
    for i in pool:
        if len(out) >= k: break
        if all(abs(i - t) >= gap for t in taken + out): out.append(i)
    return out


# ---- A) our clips
for rel in clips:
    hold = ("clips/" + rel) in HOLDOUT; want = 12 if hold else 12
    tag = rel.replace("/", "_"); cap = cv2.VideoCapture(str(ROOT / "data/open/clips" / rel))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); W, H = int(cap.get(3)), int(cap.get(4))
    own = np.load(ROOT / "data/pose2/ownball" / f"clips_{tag}.ball.npz"); best = np.zeros(n)
    for f_, c in zip(own["frame"], own["conf"]):
        if f_ < n: best[f_] = max(best[f_], c)
    rng_ = range(int(.03 * n), int(.97 * n)); taken = list(done.get(rel, []))
    hard = pick_frames([i for i in rng_ if best[i] < 0.25], int(round(want * .75)), taken)
    easy = pick_frames([i for i in rng_ if best[i] >= 0.25], want - len(hard), taken + hard)
    for i in sorted(hard + easy):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i)); ok, fr = cap.read()
        if not ok: continue
        name = f"{tag}_{int(i):04d}.jpg"; cv2.imwrite(str(OUT / "images" / name), fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
        cands = []
        m = np.where(own["frame"] == i)[0]
        for j in m[np.argsort(-own["conf"][m])][:2]:
            x0, y0, x1, y1 = own["box"][j]; cands.append(dict(x0=float(x0), y0=float(y0), x1=float(x1), y1=float(y1), src="MoHinhMoi", score=float(own["conf"][j])))
        items.append(dict(id=name[:-4], img="images/" + name, w=W, h=H, clip=rel, split="holdout" if hold else "train", frame=int(i), cands=cands))
nA = len(items)
# ---- B) tutorial videos
try:
    from src.ball_detect import BallDetector
    det = BallDetector(str(ROOT / "models/ball/own_best.onnx"))
except Exception as e:
    det = None; print("no detector for suggestions:", type(e).__name__)
for v in sorted((ROOT / "data/tutorials").glob("*.mp4")):
    cap = cv2.VideoCapture(str(v)); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); W, H = int(cap.get(3)), int(cap.get(4))
    for i in sorted(pick_frames(range(int(.05 * n), int(.95 * n)), 4, [], gap=max(30, n // 10))):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i)); ok, fr = cap.read()
        if not ok: continue
        name = f"yt_{v.stem}_{int(i):05d}.jpg"; cv2.imwrite(str(OUT / "images" / name), fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
        cands = []
        if det is not None:
            for c in sorted(det(fr), key=lambda c: -c["conf"])[:2]:
                b = c["box"]; cands.append(dict(x0=float(b[0]), y0=float(b[1]), x1=float(b[2]), y1=float(b[3]), src="MoHinhMoi", score=float(c["conf"])))
        items.append(dict(id=name[:-4], img="images/" + name, w=W, h=H, clip="tutorials/" + v.name, split="yt", frame=int(i), cands=cands))
(OUT / "items.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
html = (ROOT / "data/label_ball/label_ball.html").read_text(encoding="utf-8")
html = re.sub(r"const ITEMS=.*?; let i=0", lambda m: "const ITEMS=" + json.dumps(items, ensure_ascii=False) + "; let i=0", html, count=1, flags=re.S)
html = html.replace("ballLab", "ballLab2").replace("ball_labels.json", "ball_labels2.json").replace("Gan nhan bong", "Gán nhãn bóng - đợt 2")
(OUT / "label_ball2.html").write_text(html, encoding="utf-8")
c = {s: sum(1 for t in items if t["split"] == s) for s in ("train", "holdout", "yt")}
print(f"{len(items)} frames: {c} (own clips {nA}, tutorials {len(items) - nA}) -> {OUT / 'label_ball2.html'}")
