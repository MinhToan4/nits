r"""Evaluate ball tracking variants against the user's labelled frames (data/ball_labels.json).

Variants (candidate sources fed to src.ball_track.track_ball with the selected subject):
  old  = pretrained YOLOX + COCO YOLO11x           (what codex evaluated)
  own  = our fine-tuned detector only
  both = own + old
For each variant: coverage (tracked fraction of frames) and, on labelled frames, hit rate (track point inside the labelled
box enlarged 50%) and false-alarm rate on 'no ball' frames. Held-out clips are reported separately (never trained on)."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"D:\NITS"); sys.path.insert(0, str(ROOT))
from src.ball_track import load_candidates, track_ball  # noqa: E402

labels = json.loads((ROOT / "data/ball_labels.json").read_text(encoding="utf-8"))
by_clip = {}
for it in labels: by_clip.setdefault("clips_" + it["clip"].replace("/", "_"), []).append(it)


def own_candidates(path, n):
    with np.load(path, allow_pickle=False) as d:
        fr, box, conf = d["frame"], d["box"], d["conf"]
    out = [[] for _ in range(n)]
    for t, b, c in zip(fr, box, conf):
        if 0 <= t < n and c >= 0.10:
            out[int(t)].append(dict(xy=(b[:2] + b[2:]) / 2, box=b, conf=float(c), source="own"))
    return out


rows = []
tot = {v: dict(cov=[], hit=[0, 0], fa=[0, 0], hh=[0, 0], hfa=[0, 0], fad=[0, 0], hfad=[0, 0]) for v in ("old", "own", "both")}
for pp in sorted((ROOT / "data/pose2/subjects").glob("*.npz")):
    name = pp.stem
    with np.load(pp, allow_pickle=False) as d:
        subject = {k: d[k] for k in ("kp17", "conf17")}; fps = float(d["fps"])
    n = len(subject["kp17"]); op = ROOT / "data/pose2/ownball" / f"{name}.ball.npz"
    if not op.exists(): continue
    old = load_candidates(ROOT / "data/pose2/ball3" / f"{name}.top.npz", ROOT / "data/pose2/sens" / f"{name}.ball.npz", n)
    own = own_candidates(op, n)
    variants = {"old": old, "own": own, "both": [a + b for a, b in zip(own, old)]}
    for vname, cands in variants.items():
        tr = track_ball(cands, subject, fps); ok = tr["status"] != "lost"
        t = tot[vname]; t["cov"].append((name, float(ok.mean())))
        for it in by_clip.get(name, []):
            f = it["frame"]
            if f >= n: continue
            held = it["split"] == "holdout"
            if it["box"]:
                x0, y0, x1, y1 = it["box"]; w, h = x1 - x0, y1 - y0
                hit = bool(ok[f] and x0 - .5 * w <= tr["xy"][f][0] <= x1 + .5 * w and y0 - .5 * h <= tr["xy"][f][1] <= y1 + .5 * h)
                t["hit"][0] += hit; t["hit"][1] += 1
                if held: t["hh"][0] += hit; t["hh"][1] += 1
            else:
                det = bool(tr["status"][f] == "detected")
                t["fa"][0] += bool(ok[f]); t["fa"][1] += 1; t["fad"][0] += det; t["fad"][1] += 1
                if held: t["hfa"][0] += bool(ok[f]); t["hfa"][1] += 1; t["hfad"][0] += det; t["hfad"][1] += 1
print(f"{'variant':6s} | tracked frames (mean over clips) | LABELLED frames: hit-rate (all) | HELD-OUT hit-rate | false-alarm held-out | false-alarm all")
for v, t in tot.items():
    cov = np.mean([c for _, c in t["cov"]])
    print(f"{v:6s} | {100 * cov:6.1f}%                       | {t['hit'][0]:3d}/{t['hit'][1]:3d} = {100 * t['hit'][0] / max(1, t['hit'][1]):5.1f}%       | {t['hh'][0]:2d}/{t['hh'][1]:2d} = {100 * t['hh'][0] / max(1, t['hh'][1]):5.1f}%  | {t['hfa'][0]:2d}/{t['hfa'][1]:2d} = {100 * t['hfa'][0] / max(1, t['hfa'][1]):5.1f}%       | {t['fa'][0]:2d}/{t['fa'][1]:2d} = {100 * t['fa'][0] / max(1, t['fa'][1]):5.1f}%")
print("\nFalse alarms on NO-BALL frames: model-detected only  vs  detected+interpolated")
for v, t in tot.items():
    print(f"  {v:5s} detected-only: all {t['fad'][0]}/{t['fad'][1]} ({100 * t['fad'][0] / max(1, t['fad'][1]):.1f}%), held-out {t['hfad'][0]}/{t['hfad'][1]} ({100 * t['hfad'][0] / max(1, t['hfad'][1]):.1f}%)"
          f"  | with interpolation: all {t['fa'][0]}/{t['fa'][1]}, held-out {t['hfa'][0]}/{t['hfa'][1]}")
print("\nper clip tracked fraction  old -> own -> both")
names = [n for n, _ in tot["old"]["cov"]]
for i, nme in enumerate(names):
    print(f"  {nme[:46]:46s} {100 * tot['old']['cov'][i][1]:5.1f}% -> {100 * tot['own']['cov'][i][1]:5.1f}% -> {100 * tot['both']['cov'][i][1]:5.1f}%")
