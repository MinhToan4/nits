# Feasibility spike on Colab GPU: (1) ball detection with YOLO11 (COCO 'sports ball'), (2) hand keypoints with rtmlib Wholebody.
import os, sys, zipfile, glob, json, time
os.chdir("/content")
if not os.path.isdir("/content/data"): zipfile.ZipFile("/content/payload.zip").extractall("/content")
import numpy as np, cv2
os.makedirs("/content/sens", exist_ok=True)
vids = sorted(glob.glob("/content/data/**/*.mp4", recursive=True) + glob.glob("/content/data/**/*.ogv", recursive=True))
# ---- ball
from ultralytics import YOLO
yolo = YOLO("yolo11x.pt")
for v in vids:
    name = v.replace("/content/data/open/", "").replace("/", "_")
    cap = cv2.VideoCapture(v); F, B, C = [], [], []; i = 0; t = time.time()
    while True:
        ok, fr = cap.read()
        if not ok: break
        r = yolo.predict(fr, classes=[32], conf=0.05, imgsz=1280, verbose=False)[0]
        for b, c in zip(r.boxes.xyxy.cpu().numpy(), r.boxes.conf.cpu().numpy()):
            F.append(i); B.append(b); C.append(c)
        i += 1
    np.savez(f"/content/sens/{name}.ball.npz", frame=np.array(F, dtype=np.int32), box=np.array(B, dtype=np.float32).reshape(-1, 4), conf=np.array(C, dtype=np.float32), n_frames=i)
    print("BALL", name, "frames=%d dets=%d frames_with_ball=%d %.1fs" % (i, len(F), len(set(F)), time.time() - t), flush=True)
# ---- hands (whole-body 133 kp: 0-16 body, 17-22 feet, 23-90 face, 91-111 left hand, 112-132 right hand)
from rtmlib import Wholebody
wb = Wholebody(mode="balanced", to_openpose=False, backend="onnxruntime", device="cuda")
pick = [v for v in vids if any(s in v for s in ("s001.ogv", "s009.ogv", "set_shot", "jump_shot", "dribble_protect", "dribble_crossover", "defense_footwork", "s003"))]
for v in pick:
    name = v.replace("/content/data/open/", "").replace("/", "_")
    cap = cv2.VideoCapture(v); K, S, i, t = [], [], 0, time.time()
    while True:
        ok, fr = cap.read()
        if not ok: break
        k, s = wb(fr)
        if len(k):
            j = int(np.argmax(np.nanmean(s[:, :17], 1)))
            K.append(k[j]); S.append(s[j])
        else:
            K.append(np.full((133, 2), np.nan)); S.append(np.zeros(133))
        i += 1
    np.savez(f"/content/sens/{name}.whole.npz", kp=np.array(K), sc=np.array(S))
    hs = np.array(S)[:, 91:133]
    print("HAND", name, "frames=%d mean_hand_score=%.2f frac_hand_pts>0.3=%.2f %.1fs" % (i, hs.mean(), (hs > 0.3).mean(), time.time() - t), flush=True)
print("DONE", flush=True)
