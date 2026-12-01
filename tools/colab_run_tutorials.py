# Colab: robust single-subject pose (src/pose_track.extract_subject) on the short tutorial videos. ASCII output only.
import os, sys, zipfile, glob, json, time, io, base64
os.environ["POSE_DEVICE"] = "cuda"; os.chdir("/content")
[zipfile.ZipFile(p).extractall("/content") for p in sorted(glob.glob("/content/pt_*.zip"))]
sys.path.insert(0, "/content")
import numpy as np
from rtmlib import BodyWithFeet
BodyWithFeet(mode="balanced", to_openpose=False, backend="onnxruntime", device="cuda")   # downloads weights once
from src.pose_track import extract_subject
os.makedirs("/content/tout", exist_ok=True)
for v in sorted(glob.glob("/content/tut/*.mp4")):
    nm = os.path.basename(v)[:-4]; t = time.time()
    try:
        r = extract_subject(v)
        meta = r.pop("meta", {})
        np.savez_compressed(f"/content/tout/{nm}.npz", meta_json=json.dumps(meta, default=float), **{k: np.asarray(x) for k, x in r.items() if not isinstance(x, (dict, str))})
        print("OK", nm, "T=%d" % len(r["kp17"]), "%.1fs" % (time.time() - t), "torso=%s" % meta.get("torso_px_median"), "valid=%s" % meta.get("valid_frac"), flush=True)
    except Exception as e:
        print("FAIL", nm, type(e).__name__, str(e)[:120].encode("ascii", "replace").decode(), flush=True)
zf = io.BytesIO()
with zipfile.ZipFile(zf, "w", zipfile.ZIP_DEFLATED) as z:
    for f in glob.glob("/content/tout/*.npz"): z.write(f, os.path.basename(f))
open("/content/tout.zip", "wb").write(zf.getvalue()); b = base64.b64encode(zf.getvalue()).decode()
print("ZIPBYTES", len(zf.getvalue()), flush=True)
print("B64START")
for i in range(0, len(b), 4000): print(b[i:i + 4000])
print("B64END"); print("DONE", flush=True)
