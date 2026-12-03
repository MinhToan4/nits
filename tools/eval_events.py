r"""Referee for the event detectors, using the user's hand labels (data/event_labels.json: R release, T takeoff, L landing).
Reports, per clip and overall, the detector output vs the label in FRAMES (signed: pred - label) and how often it abstains.
Detectors: src/events.py foot_events (takeoff/landing from Halpe26 feet), src/shot_events.py (release from ball track), release_proxy (pose only).
Never edit this file or data/event_labels.json to make numbers look better."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"D:\NITS"); sys.path.insert(0, str(ROOT))
from src import events, shot_events  # noqa: E402

# Optional: evaluate another pose cache, e.g.  eval_events.py data/pose2x .pose2.npz  (default: balanced subjects)
SUBJECT_DIR = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "data/pose2/subjects")
SUFFIX = sys.argv[2] if len(sys.argv) > 2 else ".npz"
labels = {x["clip"]: x for x in json.loads((ROOT / "data/event_labels.json").read_text(encoding="utf-8"))}


def subject_name(clip):  # label clip id -> subject file stem
    return clip + ".ogv" if clip.startswith("plos_") else clip + ".ogv"


rows = []
for clip, lab in labels.items():
    stem = subject_name(clip)
    sp = SUBJECT_DIR / f"{stem}{SUFFIX}"
    if not sp.exists():
        print("missing subject", stem); continue
    with np.load(sp, allow_pickle=False) as d:
        kp, cf, ft, fc, fps = d["kp17"], d["conf17"], d["feet"], d["feet_conf"], float(d["fps"])
    r = dict(clip=clip, R=lab.get("release"), T=lab.get("takeoff"), L=lab.get("landing"))
    # --- foot events
    ev = events.foot_events(kp, cf, ft, fc, fps); pj = ev.get("primary_jump")
    r["foot_reason"] = ev.get("reason") if pj is None else (pj.get("reason") or "")
    if pj:
        dep = [x for x in (pj.get("departure_frames") or []) if x is not None]
        lan = [x for x in (pj.get("landing_frames") or []) if x is not None]
        r["T_pred"] = (max(dep) - 1) if dep else None      # last frame with a foot still down = last toe-off frame - 1
        r["L_pred"] = min(lan) if lan else None
    else:
        r["T_pred"] = r["L_pred"] = None
    # --- release: ball-based candidates and pose-only proxy
    tp = ROOT / "data/pose2/ball_overlays" / f"{stem}.track.npz"
    r["R_cands"] = []; r["R_unique"] = None
    if tp.exists():
        t = np.load(tp, allow_pickle=True)
        se = shot_events.detect_shot_events(dict(xy=t["xy"], status=t["status"], conf=t["conf"], evidence=t["evidence"]), kp, fps)
        r["R_cands"] = sorted({int(x["frame"]) for x in se.get("releases", []) if x.get("status") == "observed" and x.get("frame") is not None})
        if se.get("release", {}).get("status") == "observed": r["R_unique"] = int(se["release"]["frame"])
    rp = events.release_proxy(kp, cf, fps)
    r["R_proxy"] = rp.get("frame")
    rows.append(r)


def err(pred, truth):
    return None if pred is None or truth is None else int(pred) - int(truth)


print(f"{'clip':34s} | label R,T,L        | takeoff err | landing err | release: nearest ball cand | unique | pose proxy")
E = {"T": [], "L": [], "Rn": [], "Ru": [], "Rp": []}
for r in rows:
    eT, eL = err(r["T_pred"], r["T"]), err(r["L_pred"], r["L"])
    near = min(((c - r["R"], c) for c in r["R_cands"]), key=lambda x: abs(x[0]), default=(None, None))[0] if r["R"] is not None else None
    eU, eP = err(r["R_unique"], r["R"]), err(r["R_proxy"], r["R"])
    for k, v in (("T", eT), ("L", eL), ("Rn", near), ("Ru", eU), ("Rp", eP)):
        if v is not None: E[k].append(v)
    f = lambda v: "  -  " if v is None else f"{v:+4d}"
    print(f"{r['clip'][:34]:34s} | {r['R']},{r['T']},{r['L']}".ljust(60) + f"| {f(eT):>11s} | {f(eL):>11s} | {f(near):>26s} | {f(eU):>6s} | {f(eP):>5s}")
n = len(rows); nj = sum(1 for r in rows if r["T"] is not None)
print("\nSUMMARY (errors in frames, pred - label; 30 fps so 3 frames = 0.1 s)")
for k, name, den in (("T", "takeoff (jump clips only)", nj), ("L", "landing (jump clips only)", nj), ("Rn", "release: nearest ball candidate", n), ("Ru", "release: unique ball-based answer", n), ("Rp", "release: pose-only proxy", n)):
    v = np.array(E[k])
    if len(v): print(f"  {name:36s} answers {len(v):2d}/{den:2d}  median |err| {np.median(np.abs(v)):4.1f}  within +-2: {int((np.abs(v) <= 2).sum()):2d}  within +-5: {int((np.abs(v) <= 5).sum()):2d}  bias {np.median(v):+.1f}")
    else: print(f"  {name:36s} answers  0/{den:2d}")
