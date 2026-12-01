# Colab: run the OWN fine-tuned ball detector on every clip; keep all boxes with conf>=0.05 (<=10 per frame). ASCII output only.
import glob, io, os, zipfile, base64, time
import numpy as np, cv2
from pathlib import Path
dest = Path("/content/nits"); dest.mkdir(exist_ok=True)
zipfile.ZipFile("/content/bt_3.zip").extractall(dest)
from ultralytics import YOLO
m = YOLO("/content/own_best.pt"); VAR = {"s1280": dict(imgsz=1280), "s1280aug": dict(imgsz=1280, augment=True)}
for k in VAR: os.makedirs(f"/content/ob_{k}", exist_ok=True)
base = dest / "data/open"
vids = sorted([p for p in base.rglob("*") if p.suffix.lower() in (".ogv", ".mp4")])
for v in vids:
    nm = v.relative_to(base).as_posix().replace("/", "_")
    for key, kw in VAR.items():
        cap = cv2.VideoCapture(str(v)); F, B, C = [], [], []; i = 0; t = time.time()
        while True:
            ok, fr = cap.read()
            if not ok: break
            r = m.predict(fr, classes=[0], conf=0.05, max_det=10, verbose=False, **kw)[0]
            for b, c in zip(r.boxes.xyxy.cpu().numpy(), r.boxes.conf.cpu().numpy()): F.append(i); B.append(b); C.append(c)
            i += 1
        W, H = int(cap.get(3)), int(cap.get(4))
        np.savez_compressed(f"/content/ob_{key}/{nm}.ball.npz", frame=np.array(F, dtype=np.int32), box=np.array(B, dtype=np.float32).reshape(-1, 4), conf=np.array(C, dtype=np.float32), n_frames=i, width=W, height=H)
        print("OWN", key, nm, "frames=%d dets=%d %.1fs" % (i, len(F), time.time() - t), flush=True)
zf = io.BytesIO()
with zipfile.ZipFile(zf, "w", zipfile.ZIP_DEFLATED) as z:
    for k in VAR:
        for f in glob.glob(f"/content/ob_{k}/*.npz"): z.write(f, k + "/" + os.path.basename(f))
open("/content/ownball_var_out.zip", "wb").write(zf.getvalue()); print("ZIPBYTES", len(zf.getvalue()), flush=True)
b = base64.b64encode(zf.getvalue()).decode(); print("B64START")
for k in range(0, len(b), 4000): print(b[k:k + 4000])
print("B64END"); print("DONE", flush=True)
