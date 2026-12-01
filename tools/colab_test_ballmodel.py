# Colab: try the pretrained basketball YOLOX (ortizeg/basketball-yolox-m-640, Apache-2.0) on our clips. ASCII output only.
import os, sys, zipfile, glob, json, time, subprocess
os.chdir("/content")
if not os.path.isdir("/content/data"): zipfile.ZipFile("/content/payload.zip").extractall("/content")
os.makedirs("/content/ball2", exist_ok=True)
from huggingface_hub import list_repo_files, hf_hub_download
repo = "ortizeg/basketball-yolox-m-640"
files = list_repo_files(repo)
print("FILES", files, flush=True)
local = {}
for f in files:
    if f.endswith((".onnx", ".md", ".json", ".yaml", ".yml", ".txt")):
        try:
            local[f] = hf_hub_download(repo, f)
        except Exception as e:
            print("skip", f, type(e).__name__, flush=True)
for f, p in local.items():
    if f.lower().endswith((".md", ".json", ".yaml", ".yml", ".txt")):
        open("/content/ball2/" + f.replace("/", "_"), "w", encoding="utf-8").write(open(p, encoding="utf-8", errors="ignore").read())
onnx = [p for f, p in local.items() if f.endswith(".onnx")]
print("ONNX", onnx, flush=True)
import numpy as np, cv2, onnxruntime as ort
sess = ort.InferenceSession(onnx[0], providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
print("IN", [(i.name, i.shape, i.type) for i in sess.get_inputs()], "OUT", [(o.name, o.shape) for o in sess.get_outputs()], flush=True)
def letterbox(img, size=640):  # top-left aligned, no normalisation, BGR, as the model card says
    h, w = img.shape[:2]; r = min(size / h, size / w)
    nh, nw = int(round(h * r)), int(round(w * r))
    out = np.full((size, size, 3), 114, np.uint8); out[:nh, :nw] = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR)
    return out, r
def run(frame):
    img, r = letterbox(frame)
    x = img.transpose(2, 0, 1)[None].astype(np.float32)
    out = sess.run(None, {sess.get_inputs()[0].name: x})
    return out, r
vids = sorted(glob.glob("/content/data/**/*.mp4", recursive=True) + glob.glob("/content/data/**/*.ogv", recursive=True))
# first inspect raw output on one frame
cap = cv2.VideoCapture(vids[0]); ok, fr = cap.read(); out, r = run(fr)
print("RAW", [(o.shape, str(o.dtype), float(np.min(o)), float(np.max(o))) for o in out], flush=True)
for v in vids:
    name = v.replace("/content/data/open/", "").replace("/", "_")
    cap = cv2.VideoCapture(v); raws = []; i = 0; t = time.time()
    while True:
        ok, fr = cap.read()
        if not ok: break
        out, r = run(fr)
        raws.append(out[0].astype(np.float16)[0] if out[0].ndim == 3 else out[0].astype(np.float16)); i += 1
    np.savez_compressed("/content/ball2/" + name + ".raw.npz", raw=np.array(raws), scale=r, n_frames=i)
    print("DET", name, "frames=%d %.1fs" % (i, time.time() - t), flush=True)
print("DONE", flush=True)
