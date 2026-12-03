"""Zero-shot comparison of READY-MADE ball detectors on the user's held-out labelled frames. COLAB ONLY.

No training. Candidates: own (YOLO11s ONNX baseline), RF-DETR COCO 'sports ball', E-BARD (HF, if loadable).
Metric per confidence threshold: hit = a detection centre inside the labelled box enlarged by 50%
(top-1 by confidence, and 'any'); false alarm = any detection on labelled NO-BALL frames.
Output: /content/ballzs_out.json
"""
import glob, json, os, sys, time, zipfile, traceback
os.chdir("/content")
if not os.path.isdir("/content/src"):
    zipfile.ZipFile("/content/payload.zip").extractall("/content")
sys.path.insert(0, "/content")
import cv2, numpy as np, onnxruntime as ort

OUT = {}
def log(k, v):
    OUT[k] = v
    print("ZS", k, json.dumps(v, default=float)[:700], flush=True)
    json.dump(OUT, open("/content/ballzs_out.json", "w"), indent=1, default=float)

labels = {}
for f in ("data/ball_labels.json", "data/ball_labels2.json"):
    for it in json.load(open(f, encoding="utf-8")):
        if it["split"] == "holdout":
            labels[it["id"]] = it
labels = list(labels.values())
log("n_holdout", dict(total=len(labels), with_ball=sum(1 for x in labels if x["box"])))

def find_video(clip):
    for base in ("/content/data/open/clips/", "/content/data/open/plos/"):
        p = base + clip
        if os.path.exists(p): return p
    hits = glob.glob("/content/data/**/" + os.path.basename(clip), recursive=True)
    return hits[0] if hits else None

# frames needed per clip
frames = {}
for it in labels:
    v = find_video(it["clip"])
    if v is None:
        log("missing_video", it["clip"]); continue
    frames.setdefault(v, {})[it["frame"]] = None
for v, need in frames.items():
    cap = cv2.VideoCapture(v); i = 0; last = max(need)
    while i <= last:
        ok, f = cap.read()
        if not ok: break
        if i in need: need[i] = f
        i += 1
    cap.release()

samples = []
for it in labels:
    v = find_video(it["clip"])
    img = frames.get(v, {}).get(it["frame"]) if v else None
    if img is None: continue
    H, W = img.shape[:2]
    box = None
    if it["box"]:
        sx, sy = W / it["w"], H / it["h"]
        b = it["box"]; box = [b[0] * sx, b[1] * sy, b[2] * sx, b[3] * sy]
    samples.append((img, box, it["id"]))
log("n_samples", len(samples))

THRS = (0.05, 0.1, 0.2, 0.3, 0.5)
def evaluate(name, detect):
    dets, times = [], []
    for img, box, _ in samples:
        t0 = time.perf_counter(); d = detect(img); times.append(time.perf_counter() - t0)
        dets.append(d)   # list of (cx, cy, conf)
    res = dict(ms_per_frame=float(np.mean(times[3:]) * 1000))
    for thr in THRS:
        hit1 = hita = nb = fa = nball = 0
        for (img, box, _), d in zip(samples, dets):
            d = sorted([x for x in d if x[2] >= thr], key=lambda x: -x[2])
            if box is None:
                nb += 1; fa += bool(d)
            else:
                nball += 1
                x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
                inside = [x0 - .5 * w <= c[0] <= x1 + .5 * w and y0 - .5 * h <= c[1] <= y1 + .5 * h for c in d]
                hit1 += bool(inside and inside[0]); hita += any(inside)
        res["thr%.2f" % thr] = dict(hit_top1=hit1 / max(1, nball), hit_any=hita / max(1, nball),
                                    false_alarm=fa / max(1, nb), n_ball=nball, n_noball=nb)
    log(name, res)

# 1) own YOLO11s ONNX (baseline)
try:
    from src.ball_detect import letterbox, decode
    sess = ort.InferenceSession("/content/own_best.onnx", providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
    nm = sess.get_inputs()[0].name
    def own(img):
        x, r, pad = letterbox(img); o = sess.run(None, {nm: x})[0]
        return [(d["xy"][0], d["xy"][1], d["conf"]) for d in decode(o, r, pad, img.shape)]
    evaluate("own_yolo11s_onnx", own)
except Exception:
    traceback.print_exc(); log("own_yolo11s_onnx", "FAIL")

# 2) RF-DETR COCO pretrained, 'sports ball'
def ball_ids_of(model):
    names = getattr(model, "class_names", None)
    if isinstance(names, dict):
        return [int(k) for k, v in names.items() if str(v).lower() == "sports ball"], len(names)
    if isinstance(names, (list, tuple)):
        return [i for i, v in enumerate(names) if str(v).lower() == "sports ball"], len(names)
    return [], 0

import rfdetr
for cls_name in ("RFDETRSmall", "RFDETRMedium", "RFDETRLarge"):
    try:
        model = getattr(rfdetr, cls_name)()
        ids, n = ball_ids_of(model)
        log(cls_name + "_ball_ids", dict(ids=ids, n_classes=n))
        if not ids:
            ids = [37]
        def rf(img, m=model, ids=ids):
            d = m.predict(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), threshold=0.02)
            return [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, float(c))
                    for b, c, k in zip(d.xyxy, d.confidence, d.class_id) if int(k) in ids]
        evaluate("rfdetr_coco_" + cls_name, rf)
        if len(ids) == 1 and ids[0] == 37 and n in (80, 90, 91):
            # class-index space uncertainty: also try the neighbouring COCO index
            alt = 32 if 37 in ids else 37
            evaluate("rfdetr_coco_%s_idx%d" % (cls_name, alt), lambda img, m=model, a=alt: [
                ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, float(c)) for b, c, k in zip(*(lambda d: (d.xyxy, d.confidence, d.class_id))(
                    m.predict(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), threshold=0.02))) if int(k) == a])
    except Exception:
        traceback.print_exc(); log("rfdetr_coco_" + cls_name, "FAIL " + traceback.format_exc()[-300:])

# 3) E-BARD (HF, CC-BY-4.0): RF-DETR Nano checkpoint and YOLOv8n ONNX; classes unknown -> evaluate each class separately
try:
    from huggingface_hub import hf_hub_download
    repo = "GabrieleGiudici/E-BARD-detection-models"
    readme = open(hf_hub_download(repo, "README.md"), encoding="utf-8").read()
    log("ebard_readme", readme[:2500])
    log("ebard_results", open(hf_hub_download(repo, "BODD_rf-detr-nano_0000/results.json")).read()[:800])
    ck = hf_hub_download(repo, "BODD_rf-detr-nano_0000/checkpoint_best_total.pth")
    import torch
    meta = torch.load(ck, map_location="cpu", weights_only=False)
    args = meta.get("args")
    log("ebard_ckpt_args", dict(class_names=getattr(args, "class_names", None), num_classes=getattr(args, "num_classes", None)))
    nc = int(getattr(args, "num_classes", 2))
    m = rfdetr.RFDETRNano(pretrain_weights=ck, num_classes=nc)
    for cid in range(nc):
        def eb(img, cid=cid, m=m):
            d = m.predict(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), threshold=0.02)
            return [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, float(c)) for b, c, k in zip(d.xyxy, d.confidence, d.class_id) if int(k) == cid]
        evaluate("ebard_rfdetr_nano_class%d" % cid, eb)
    onnx_path = hf_hub_download(repo, "BODD_yolov8n_0001.onnx")
    s2 = ort.InferenceSession(onnx_path, providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
    inp = s2.get_inputs()[0]; sz = int(inp.shape[2]) if isinstance(inp.shape[2], int) else 704
    log("ebard_yolov8n_io", dict(inp=inp.shape, out=[o.shape for o in s2.get_outputs()]))
    def yolo_cls(img, cid):
        h, w = img.shape[:2]; r = min(sz / h, sz / w)
        nw, nh = round(w * r), round(h * r)
        canvas = np.full((sz, sz, 3), 114, np.uint8); canvas[:nh, :nw] = cv2.resize(img, (nw, nh))
        x = np.ascontiguousarray(canvas[:, :, ::-1].transpose(2, 0, 1)[None], dtype=np.float32) / 255
        o = s2.run(None, {inp.name: x})[0][0]            # [4+nc, N]
        o = o.T; sc = o[:, 4 + cid]; keep = sc >= 0.02
        return [(float(b[0] / r), float(b[1] / r), float(c)) for b, c in zip(o[keep, :4], sc[keep])]
    for cid in range(max(1, s2.get_outputs()[0].shape[1] - 4)):
        evaluate("ebard_yolov8n_class%d" % cid, lambda img, cid=cid: yolo_cls(img, cid))
except Exception:
    traceback.print_exc(); log("ebard", "FAIL " + traceback.format_exc()[-500:])
print("DONE", flush=True)
