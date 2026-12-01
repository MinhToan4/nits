# Colab: ball-only fine-tune = external ball boxes (hoop labels dropped) + OWN labelled frames (x4) ; validate on the held-out own frames.
# Compares three detectors on the SAME held-out frames: new model, previous external-only fine-tune, COCO YOLO11x baseline. ASCII output only.
import glob, json, os, shutil, subprocess, sys, zipfile
from pathlib import Path
import numpy as np
dest = Path("/content/nits"); dest.mkdir(exist_ok=True)
for zp in sorted(glob.glob("/content/bt_[012].zip")) + ["/content/own_ball.zip"] + glob.glob("/content/own_ball_yt.zip"):
    zipfile.ZipFile(zp).extractall(dest)
TAG = os.environ.get("TAG", "own"); USE_YT = os.environ.get("USE_YT") == "1"
EXT = dest / "data/datasets/ball_hoop"; OWN = dest / "data/datasets/own_ball"
DS = Path("/content/ds"); EPOCHS = int(os.environ.get("EPOCHS", "60"))
for sp in ("train", "val"):
    (DS / sp / "images").mkdir(parents=True, exist_ok=True); (DS / sp / "labels").mkdir(parents=True, exist_ok=True)
n_ext = 0
for img in (EXT / "train/images").glob("*"):
    lab = EXT / "train/labels" / (img.stem + ".txt"); keep = []
    if lab.exists():
        for l in lab.read_text().splitlines():
            p = l.split()
            if len(p) >= 5 and p[0] == "0": keep.append(l)        # class 0 = ball in the merged dataset; hoops dropped
    shutil.copy2(img, DS / "train/images" / img.name); (DS / "train/labels" / (img.stem + ".txt")).write_text("\n".join(keep)); n_ext += 1
n_own = 0
for img in (OWN / "train/images").glob("*"):
    lab = OWN / "train/labels" / (img.stem + ".txt")
    for k in range(4):                                             # oversample our own in-domain frames x4
        shutil.copy2(img, DS / "train/images" / f"own{k}_{img.name}"); shutil.copy2(lab, DS / "train/labels" / f"own{k}_{img.stem}.txt")
    n_own += 1
for img in (OWN / "holdout/images").glob("*"):
    shutil.copy2(img, DS / "val/images" / img.name); shutil.copy2(OWN / "holdout/labels" / (img.stem + ".txt"), DS / "val/labels" / (img.stem + ".txt"))
(DS / "data.yaml").write_text("path: /content/ds\ntrain: train/images\nval: val/images\nnc: 1\nnames: ['Basketball']\n")
n_yt = 0
if USE_YT:
    for img in (dest / "data/datasets/own_ball_yt/train/images").glob("*"):
        lab = dest / "data/datasets/own_ball_yt/train/labels" / (img.stem + ".txt")
        for k in range(4):
            shutil.copy2(img, DS / "train/images" / f"yt{k}_{img.name}"); shutil.copy2(lab, DS / "train/labels" / f"yt{k}_{img.stem}.txt")
        n_yt += 1
print("DATA tag=%s yt=%d ext_images=%d own_images=%d(x4) val=%d" % (TAG, n_yt, n_ext, n_own, len(list((DS / "val/images").glob("*")))), flush=True)
from ultralytics import YOLO
m = YOLO("yolo11s.pt")
m.train(data="/content/ds/data.yaml", imgsz=960, epochs=EPOCHS, batch=8, patience=25, workers=2, seed=17, mosaic=1.0, close_mosaic=10, scale=0.5,
        hsv_h=0.015, hsv_s=0.5, hsv_v=0.4, translate=0.1, degrees=5.0, fliplr=0.5, mixup=0.0, project="/content/runs", name=TAG, exist_ok=True, verbose=False, plots=False)
best = f"/content/runs/{TAG}/weights/best.pt"
val = YOLO(best).val(data="/content/ds/data.yaml", imgsz=960, conf=0.001, verbose=False, plots=False)
mv = dict(precision=float(val.box.mp), recall=float(val.box.mr), map50=float(val.box.map50), map50_95=float(val.box.map))
print("VAL_NEW", mv, flush=True)

def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]); i = max(0, x1 - x0) * max(0, y1 - y0)
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i; return i / u if u > 0 else 0
import cv2
frames = []
for img in sorted((DS / "val/images").glob("*")):
    im = cv2.imread(str(img)); H, W = im.shape[:2]; lab = (DS / "val/labels" / (img.stem + ".txt")).read_text().split()
    gt = None
    if len(lab) >= 5:
        c, cx, cy, w, h = map(float, lab[:5]); gt = ((cx - w / 2) * W, (cy - h / 2) * H, (cx + w / 2) * W, (cy + h / 2) * H)
    frames.append((str(img), gt))
def evaluate(model, classes, imgsz, conf, tag):
    hit3 = hit5 = n_gt = fp = n_neg = 0; best_conf_neg = []
    for p, gt in frames:
        r = model.predict(p, classes=classes, conf=conf, imgsz=imgsz, verbose=False)[0]
        boxes = r.boxes.xyxy.cpu().numpy() if len(r.boxes) else np.zeros((0, 4)); sc = r.boxes.conf.cpu().numpy() if len(r.boxes) else np.zeros(0)
        if gt is not None:
            n_gt += 1; ious = [iou(b, gt) for b in boxes]
            hit3 += bool(ious and max(ious) >= 0.3); hit5 += bool(ious and max(ious) >= 0.5)
        else:
            n_neg += 1; fp += bool(len(boxes) and sc.max() >= 0.25)
    out = dict(tag=tag, frames_with_ball=n_gt, recall_iou0_3=hit3 / max(1, n_gt), recall_iou0_5=hit5 / max(1, n_gt), frames_without_ball=n_neg, false_alarm_rate_conf0_25=fp / max(1, n_neg))
    print("EVAL", json.dumps(out), flush=True); return out
res = [evaluate(YOLO(best), [0], 960, 0.10, f"NEW [{TAG}] fine-tune @960"),
       evaluate(YOLO("yolo11x.pt"), [32], 1280, 0.10, "COCO YOLO11x @1280")]
if glob.glob("/content/own_best_r1.pt"):
    res.append(evaluate(YOLO("/content/own_best_r1.pt"), [0], 960, 0.10, "ROUND-1 own model @960"))
try:
    prev = glob.glob("/content/bt_best.onnx")
    if prev: res.append(evaluate(YOLO(prev[0], task="detect"), [0], 960, 0.10, "PREVIOUS external-only fine-tune @960"))
except Exception as e:
    print("PREV_FAIL", type(e).__name__, str(e)[:100].encode("ascii", "replace").decode(), flush=True)
json.dump(dict(val_new=mv, holdout_eval=res, epochs=EPOCHS), open(f"/content/own_results_{TAG}.json", "w"), indent=1)
YOLO(best).export(format="onnx", imgsz=960, opset=17, simplify=True)
shutil.copy(f"/content/runs/{TAG}/weights/best.onnx", f"/content/own_best_{TAG}.onnx"); shutil.copy(best, f"/content/own_best_{TAG}.pt")
print("DONE", flush=True)
