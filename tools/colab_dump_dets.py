# Dump ALL person detections (Halpe26) per frame for every clip, so subject selection can be developed offline.
import os, sys, zipfile, glob, time
os.environ["POSE_DEVICE"] = "cuda"; os.chdir("/content")
if not os.path.isdir("/content/data"): zipfile.ZipFile("/content/payload.zip").extractall("/content")
sys.path.insert(0, "/content")
import numpy as np, cv2
from rtmlib import BodyWithFeet
BodyWithFeet(mode='balanced', to_openpose=False, backend='onnxruntime', device='cuda')  # downloads weights once
from src.pose_track import local_body
body = local_body()
os.makedirs("/content/dets", exist_ok=True)
vids = sorted(glob.glob("/content/data/**/*.mp4", recursive=True) + glob.glob("/content/data/**/*.ogv", recursive=True))
for v in vids:
    out = "/content/dets/" + v.replace("/content/data/open/", "").replace("/", "_") + ".dets.npz"
    cap = cv2.VideoCapture(v); fps = cap.get(5); W = int(cap.get(3)); H = int(cap.get(4))
    fi, K, S, B = [], [], [], []; t = time.time(); i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        boxes = body.det_model(fr)
        if len(boxes):
            k, s = body.pose_model(fr, bboxes=boxes)
            for j in range(len(k)): fi.append(i); K.append(k[j]); S.append(s[j]); B.append(np.asarray(boxes[j])[:4])
        i += 1
    np.savez(out, frame=np.array(fi, dtype=np.int32), kp=np.array(K, dtype=np.float32).reshape(-1, 26, 2),
             sc=np.array(S, dtype=np.float32).reshape(-1, 26), box=np.array(B, dtype=np.float32).reshape(-1, 4),
             fps=fps, width=W, height=H, n_frames=i)
    print(os.path.basename(v), "frames=%d dets=%d %.1fs" % (i, len(fi), time.time() - t), flush=True)
print("DONE", flush=True)
