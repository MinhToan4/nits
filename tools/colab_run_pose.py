import os, sys, zipfile, glob, json, time
os.environ["POSE_DEVICE"] = "cuda"
os.chdir("/content")
if not os.path.isdir("/content/data"):
    zipfile.ZipFile("/content/payload.zip").extractall("/content")
sys.path.insert(0, "/content")
import numpy as np, onnxruntime as ort
print("ORT providers:", ort.get_available_providers(), flush=True)
# warm the weight cache (downloads once) using rtmlib's own downloader
from rtmlib import BodyWithFeet
BodyWithFeet(mode="balanced", to_openpose=False, backend="onnxruntime", device="cuda")
from src.pose_track import extract_subject
os.makedirs("/content/out", exist_ok=True)
vids = sorted(glob.glob("/content/data/**/*.mp4", recursive=True) + glob.glob("/content/data/**/*.ogv", recursive=True))
for v in vids:
    out = "/content/out/" + v.replace("/content/data/open/", "").replace("/", "_") + ".pose2.npz"
    if os.path.exists(out): continue
    t = time.time(); r = extract_subject(v)
    meta = r.pop("meta", {})
    np.savez(out, meta_json=json.dumps(meta, default=float), source_video=v, **{k: np.asarray(x) for k, x in r.items()})
    print(os.path.basename(v), "T=%d" % len(r["kp17"]), "%.1fs" % (time.time() - t), "torso=%s valid=%s" % (meta.get("torso_px_median"), meta.get("valid_frac")), flush=True)
print("DONE", flush=True)
