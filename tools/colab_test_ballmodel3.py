# Colab (CPU is fine): run ortizeg/basketball-yolox-m-640 on our clips; keep only top-K candidate anchors per frame (compact),
# print README class info and the final zip as base64 so results survive even if the VM is reclaimed. ASCII output only.
import os, sys, zipfile, glob, time, io, base64, re
os.chdir("/content")
if not os.path.isdir("/content/data"): zipfile.ZipFile("/content/payload.zip").extractall("/content")
from huggingface_hub import hf_hub_download
repo = "ortizeg/basketball-yolox-m-640"
readme = open(hf_hub_download(repo, "README.md"), encoding="utf-8", errors="ignore").read()
print("README_START"); print(readme[:5000].encode("ascii", "replace").decode()); print("README_END", flush=True)
onnx = hf_hub_download(repo, "yolox_m_basketball_640.onnx")
import numpy as np, cv2, onnxruntime as ort
sess = ort.InferenceSession(onnx, providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
name_in = sess.get_inputs()[0].name
def letterbox(img, size=640):
    h, w = img.shape[:2]; r = min(size / h, size / w); nh, nw = int(round(h * r)), int(round(w * r))
    out = np.full((size, size, 3), 114, np.uint8); out[:nh, :nw] = cv2.resize(img, (nw, nh)); return out, r
K = 40
vids = sorted(glob.glob("/content/data/**/*.mp4", recursive=True) + glob.glob("/content/data/**/*.ogv", recursive=True))
os.makedirs("/content/ball3", exist_ok=True)
for v in vids:
    nm = v.replace("/content/data/open/", "").replace("/", "_"); cap = cv2.VideoCapture(v); tops = []; scale = 1.0; t = time.time()
    while True:
        ok, fr = cap.read()
        if not ok: break
        img, scale = letterbox(fr)
        o = sess.run(None, {name_in: img.transpose(2, 0, 1)[None].astype(np.float32)})[0][0]   # [8400, 15]
        score = o[:, 4] * o[:, 5:].max(1)
        idx = np.argsort(-score)[:K]
        tops.append(np.concatenate([idx[:, None].astype(np.float32), o[idx]], 1))
    np.savez_compressed(f"/content/ball3/{nm}.top.npz", top=np.array(tops, dtype=np.float32), scale=scale, h=fr.shape[0] if False else 0)
    print("DET", nm, "frames=%d %.1fs" % (len(tops), time.time() - t), flush=True)
zf = io.BytesIO()
with zipfile.ZipFile(zf, "w", zipfile.ZIP_DEFLATED) as z:
    for f in glob.glob("/content/ball3/*.npz"): z.write(f, os.path.basename(f))
b = base64.b64encode(zf.getvalue()).decode()
open("/content/ball3_out.zip", "wb").write(zf.getvalue())
print("ZIPBYTES", len(zf.getvalue()), flush=True)
print("B64START");
for i in range(0, len(b), 4000): print(b[i:i + 4000])
print("B64END", flush=True)
print("DONE", flush=True)
