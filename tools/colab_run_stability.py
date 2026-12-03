"""Stage-0 stability of the score under realistic phone-video degradations. COLAB ONLY.

For every action clip: original vs {720p, 480p, 15 fps, heavy H.264 compression, dark, 5 degree tilt}.
Heavy pose (RTMPose-x, FP32, per-frame detection) -> judge_action -> score. Per run we store the verdict,
every core criterion status and the score so tools/analyze_stability.py can measure agreement.
Output: /content/stability_out.json
"""
import glob, json, os, shutil, subprocess, sys, time, traceback, zipfile

os.chdir("/content")
if not os.path.isdir("/content/src"):
    zipfile.ZipFile("/content/payload.zip").extractall("/content")
sys.path.insert(0, "/content")
os.environ["POSE_DEVICE"] = "cuda"; os.environ["POSE_MODE"] = "performance"
import numpy as np
from rtmlib import BodyWithFeet
BodyWithFeet(mode="performance", to_openpose=False, backend="onnxruntime", device="cpu")   # fetch weights
import src.pose_track as pt
from src.rules.registry import judge_action
from src.scoring import score_result

FFMPEG = shutil.which("ffmpeg")
assert FFMPEG, "ffmpeg missing on this runtime"
VARIANTS = {
    "orig": None,
    "720p": ["-vf", "scale=-2:720", "-c:v", "libx264", "-crf", "20"],
    "480p": ["-vf", "scale=-2:480", "-c:v", "libx264", "-crf", "20"],
    "fps15": ["-vf", "fps=15", "-c:v", "libx264", "-crf", "18"],
    "crf35": ["-vf", "scale=-2:720", "-c:v", "libx264", "-crf", "35"],
    "dark": ["-vf", "eq=brightness=-0.25:contrast=0.8", "-c:v", "libx264", "-crf", "20"],
    "tilt5": ["-vf", "rotate=5*PI/180:fillcolor=black", "-c:v", "libx264", "-crf", "20"],
}
clips = sorted(glob.glob("/content/data/open/clips/*/*.ogv") + glob.glob("/content/data/open/clips/*/*.mp4"))
os.makedirs("/content/var", exist_ok=True)
body = pt.local_body()
OUT = {}

def make(src, name):
    if VARIANTS[name] is None:
        return src
    dst = "/content/var/%s_%s.mp4" % (os.path.splitext(os.path.basename(src))[0], name)
    if not os.path.exists(dst):
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, *VARIANTS[name], "-an", dst], check=True)
    return dst

for c in clips:
    action = c.split("/")[-2]
    for name in VARIANTS:
        key = "%s|%s" % (os.path.relpath(c, "/content/data/open/clips"), name)
        try:
            v = make(c, name)
            t0 = time.perf_counter()
            d = pt.extract_subject(v, body=body)
            extras = dict(feet=d["feet"], feet_conf=d["feet_conf"])
            r = score_result(judge_action(action, d["kp17"], d["conf17"], float(d["fps"]), extras=extras))
            s = r["score"]
            OUT[key] = dict(action=action, variant=name, seconds=time.perf_counter() - t0,
                            fps=float(d["fps"]), frames=len(d["kp17"]),
                            valid_frac=float(d["meta"].get("valid_frac") or 0), track=d["meta"].get("selected_track_id"),
                            verdict=r["verdict"], errors=sorted(e["code"] for e in r["errors"]),
                            criteria={x["id"]: x["status"] for x in r["criteria"]},
                            values={x["id"]: x["value"] for x in r["criteria"] if x["value"] is not None},
                            score=dict(display=s["display"], value=s.get("value_10"), partial=s.get("partial_value_10"),
                                       range=s.get("range_10"), n_eval=s["n_evaluated"], n_total=s["n_total"]))
            print("STAB", key, r["verdict"], s["display"], s.get("value_10"), "%.1fs" % OUT[key]["seconds"], flush=True)
        except Exception:
            traceback.print_exc()
            OUT[key] = dict(action=action, variant=name, error=traceback.format_exc()[-300:])
        json.dump(OUT, open("/content/stability_out.json", "w"), indent=1, default=float)
print("DONE", flush=True)
