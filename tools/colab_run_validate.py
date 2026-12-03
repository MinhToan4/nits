"""Validate FP16 / sparse-detection against the FP32 per-frame reference on ALL clips. COLAB ONLY.
Output: /content/validate_out.json (+ VAL lines)."""
import glob, json, os, sys, time, zipfile
os.chdir("/content")
if not os.path.isdir("/content/src"):
    zipfile.ZipFile("/content/payload.zip").extractall("/content")
sys.path.insert(0, "/content")
import numpy as np, onnxruntime as ort
from rtmlib import BodyWithFeet
os.environ["POSE_DEVICE"] = "cuda"; os.environ["POSE_MODE"] = "performance"
BodyWithFeet(mode="performance", to_openpose=False, backend="onnxruntime", device="cpu")  # fetch weights
from src.rules.registry import judge_action
import importlib, src.pose_track as pt

VARIANTS = {"ref": dict(POSE_FP16="0", POSE_DET_INTERVAL="1"),
            "fp16": dict(POSE_FP16="1", POSE_DET_INTERVAL="1"),
            "fp16_i5": dict(POSE_FP16="1", POSE_DET_INTERVAL="5"),
            "fp32_i5": dict(POSE_FP16="0", POSE_DET_INTERVAL="5")}
clips = sorted(glob.glob("/content/data/**/*.ogv", recursive=True) + glob.glob("/content/data/**/*.mp4", recursive=True))
OUT, RES = {}, {}

def verdict(path, d):
    parts = path.split("/")
    if "clips" not in parts: return None
    action = parts[parts.index("clips") + 1]
    extras = dict(feet=d["feet"], feet_conf=d["feet_conf"])
    r = judge_action(action, d["kp17"], d["conf17"], float(d["fps"]), extras=extras)
    return dict(action=action, verdict=r["verdict"], errors=sorted(e["code"] for e in r.get("errors", [])))

def err(a, b):
    ok = np.isfinite(a["kp17"]).all(-1) & np.isfinite(b["kp17"]).all(-1)
    if not ok.any(): return None
    t = np.linalg.norm(a["kp17"][:, [5, 6]].mean(1) - a["kp17"][:, [11, 12]].mean(1), axis=-1)
    e = np.linalg.norm(a["kp17"] - b["kp17"], axis=-1) / np.maximum(t[:, None], 1)
    e = e[ok]
    return dict(median=float(np.median(e)), p95=float(np.percentile(e, 95)), p99=float(np.percentile(e, 99)))

for name, env in VARIANTS.items():
    os.environ.update(env)
    body = pt.local_body()                     # fresh sessions per variant
    for c in clips:
        t0 = time.perf_counter()
        d = pt.extract_subject(c, body=body)
        dt = time.perf_counter() - t0
        n = len(d["kp17"])
        RES[(name, c)] = d
        OUT.setdefault(c, {})[name] = dict(frames=n, seconds=dt, fps=n / dt,
            valid_frac=float(d["meta"].get("valid_frac") or 0), refined=d["meta"].get("refined_frames"),
            track=d["meta"].get("selected_track_id"), verdict=verdict(c, d))
        if name != "ref":
            OUT[c][name]["drift"] = err(RES[("ref", c)], d)
        print("VAL", os.path.basename(c), name, "%.1ffps" % (n / dt), json.dumps(OUT[c][name], default=float)[:300], flush=True)
        json.dump(OUT, open("/content/validate_out.json", "w"), indent=1, default=float)
print("DONE", flush=True)
