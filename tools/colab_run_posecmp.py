"""Compare candidate pose/detector models against the current heavy baseline, ON COLAB ONLY.

Baseline (already cached locally in data/pose2x): YOLOX-x + RTMPose-x Halpe26 384x288.
Variants run here through the SAME src.pose_track.extract_subject (same tracking / selection / refine):
  rtmw   : YOLOX-x + RTMW (rtmw-dw-x-l, COCO-WholeBody 133 kpts, 384x288) mapped to Halpe26 slots;
           plus a hand pass: RTMW on the selected subject's box, saving the 2x21 hand keypoints.
  rfdetr : RF-DETR (Apache-2.0, COCO person) detector + RTMPose-x Halpe26 384x288.
Also times each detector alone. Output: /content/posecmp_out.zip  (<variant>/<clip>.pose2.npz, timing.json)
"""
import glob, json, os, shutil, sys, time, zipfile

os.chdir("/content")
if not os.path.isdir("/content/src"):
    zipfile.ZipFile("/content/payload.zip").extractall("/content")
sys.path.insert(0, "/content")
os.environ.update(POSE_DEVICE="cuda", POSE_MODE="performance")
import subprocess
# rfdetr may pull the CPU 'onnxruntime' wheel, which shadows onnxruntime-gpu: keep only the GPU one.
pkgs = subprocess.run([sys.executable, "-m", "pip", "list"], capture_output=True, text=True).stdout.split()
if "onnxruntime" in pkgs:
    subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "onnxruntime"], check=False)
    subprocess.run([sys.executable, "-m", "pip", "install", "--force-reinstall", "--no-deps", "onnxruntime-gpu"], check=False)
import cv2
import numpy as np
import onnxruntime as ort

print("ORT", ort.__version__, ort.get_available_providers(), flush=True)
from rtmlib import RTMPose, YOLOX

OMM = "https://download.openmmlab.com/mmpose/v1/projects/"
YOLOX_X = OMM + "rtmposev1/onnx_sdk/yolox_x_8xb8-300e_humanart-a39d44ed.zip"
HALPE_X = OMM + "rtmposev1/onnx_sdk/rtmpose-x_simcc-body7_pt-body7-halpe26_700e-384x288-7fb6e239_20230606.zip"
RTMW = OMM + "rtmw/onnx_sdk/rtmw-dw-x-l_simcc-cocktail14_270e-384x288_20231122.zip"

# COCO-WholeBody feet 17..22 = L big toe, L small toe, L heel, R big toe, R small toe, R heel
# Halpe26 feet 20..25       = L big toe, R big toe, L small toe, R small toe, L heel, R heel
WB_TO_HALPE_FEET = {20: 17, 21: 20, 22: 18, 23: 21, 24: 19, 25: 22}


def cuda_check(*models):
    for m in models:
        prov = m.session.get_providers()
        if "CUDAExecutionProvider" not in prov:
            raise RuntimeError(f"CUDA not active: {prov}")


class Body:
    """Duck-typed replacement for pose_track.local_body(): __call__(image) -> Halpe26 kp [N,26,2], scores [N,26]."""

    def __init__(self, det, pose, wholebody):
        self.det, self.pose, self.wholebody = det, pose, wholebody
        self.t_det = self.t_pose = 0.0
        self.n = 0

    def __call__(self, image):
        t0 = time.perf_counter()
        boxes = np.asarray(self.det(image), float).reshape(-1, 4)
        t1 = time.perf_counter()
        self.t_det += t1 - t0
        self.n += 1
        if not len(boxes):
            return np.empty((0, 26, 2)), np.empty((0, 26))
        k, s = self.pose(image, bboxes=boxes)
        self.t_pose += time.perf_counter() - t1
        k, s = np.asarray(k, float), np.asarray(s, float)
        if not self.wholebody:
            return k, s
        k26, s26 = np.full((len(k), 26, 2), np.nan), np.zeros((len(k), 26))
        k26[:, :17], s26[:, :17] = k[:, :17], s[:, :17]
        for h, w in WB_TO_HALPE_FEET.items():
            k26[:, h], s26[:, h] = k[:, w], s[:, w]
        # 17 head, 18 neck, 19 hip are not used by extract_subject (it keeps 0-16 and 20-25)
        k26[:, 17:20] = np.nan_to_num(k[:, [0, 5, 11]])
        return k26, s26


class RFDETRPerson:
    def __init__(self, size, threshold):
        import rfdetr
        cls = {"medium": "RFDETRMedium", "large": "RFDETRLarge", "base": "RFDETRBase"}[size]
        self.model = getattr(rfdetr, cls)()
        COCO_CLASSES = None
        for mod in ("rfdetr.utilities.coco_classes", "rfdetr.utilities", "rfdetr.util.coco_classes"):
            try:
                COCO_CLASSES = __import__(mod, fromlist=["COCO_CLASSES"]).COCO_CLASSES
                break
            except (ImportError, AttributeError):
                pass
        if COCO_CLASSES is None:
            COCO_CLASSES = getattr(self.model, "class_names", None) or {1: "person"}
        if isinstance(COCO_CLASSES, (list, tuple)):
            COCO_CLASSES = dict(enumerate(COCO_CLASSES))
        try:
            self.model.optimize_for_inference()
        except Exception as e:  # optional speed-up only
            print("optimize_for_inference failed:", e, flush=True)
        self.person = [i for i, n in COCO_CLASSES.items() if n == "person"]
        self.threshold = threshold
        print("RF-DETR", cls, "person ids", self.person, flush=True)

    def __call__(self, image):
        det = self.model.predict(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), threshold=self.threshold)
        if not getattr(self, "_calibrated", False) and len(det.class_id):
            # Class indexing changed across rfdetr versions (0- vs 1-based COCO ids). The person class is
            # whichever of the two candidate ids carries the most confident detections on a person clip.
            cand = sorted({p for i in self.person for p in (i, i + 1)})
            weight = {c: float(det.confidence[det.class_id == c].sum()) for c in cand}
            self.person = [max(weight, key=weight.get)]
            self._calibrated = True
            print("RF-DETR class ids on first frame:", sorted(set(det.class_id.tolist())), "weights", weight,
                  "-> person id", self.person, flush=True)
        keep = np.isin(det.class_id, self.person)
        return det.xyxy[keep]


def videos():
    v = sorted(glob.glob("/content/data/open/**/*.mp4", recursive=True) +
               glob.glob("/content/data/open/**/*.ogv", recursive=True))
    return v


def out_name(v):  # same naming as data/pose2x
    return v.replace("/content/data/open/", "").replace("/", "_") + ".pose2.npz"


def hand_pass(video, result, pose133):
    """RTMW on the selected subject's (smoothed) box per frame -> hands [T,42,2], conf [T,42], wrists from the same pass."""
    boxes = np.asarray(result["subject_bbox"], float)
    T = len(boxes)
    hk, hs = np.full((T, 42, 2), np.nan), np.zeros((T, 42))
    cap = cv2.VideoCapture(video)
    for t in range(T):
        ok, frame = cap.read()
        if not ok:
            break
        b = boxes[t]
        if not np.isfinite(b).all() or (b[2:] <= b[:2]).any():
            continue
        pad = (b[2:] - b[:2]) * 0.1
        bb = np.r_[b[:2] - pad, b[2:] + pad][None]
        k, s = pose133(frame, bboxes=bb)
        hk[t], hs[t] = np.asarray(k)[0, 91:133], np.asarray(s)[0, 91:133]
    cap.release()
    return hk, hs


def run(variant, body, extra=None):
    from src.pose_track import extract_subject
    os.makedirs(f"/content/out/{variant}", exist_ok=True)
    stats = {}
    for v in videos():
        out = f"/content/out/{variant}/{out_name(v)}"
        if os.path.exists(out):
            continue
        body.t_det = body.t_pose = 0.0
        body.n = 0
        t = time.time()
        try:
            r = extract_subject(v, body=body)
        except Exception as e:
            print("FAIL", variant, v, repr(e), flush=True)
            stats[out_name(v)] = dict(error=repr(e))
            continue
        el = time.time() - t
        meta = r.pop("meta", {})
        arrays = {k: np.asarray(x) for k, x in r.items()}
        if extra:
            th = time.time()
            arrays["hands"], arrays["hands_conf"] = extra(v, r)
            meta["hand_pass_seconds"] = time.time() - th
        np.savez(out, meta_json=json.dumps(meta, default=float), source_video=v, **arrays)
        stats[out_name(v)] = dict(seconds=el, frames=len(r["kp17"]), det_calls=body.n,
                                  det_ms=1000 * body.t_det / max(body.n, 1),
                                  pose_ms=1000 * body.t_pose / max(body.n, 1),
                                  valid_frac=meta.get("valid_frac"), torso=meta.get("torso_px_median"))
        print("POSECMP", variant, os.path.basename(v), json.dumps(stats[out_name(v)], default=float), flush=True)
    return stats


timing = {}
os.makedirs("/content/out", exist_ok=True)
VARIANTS = os.environ.get("POSECMP_VARIANTS", "base,rtmw,rfdetr").split(",")
yolox = YOLOX(YOLOX_X, model_input_size=(640, 640), backend="onnxruntime", device="cuda")
halpe = RTMPose(HALPE_X, model_input_size=(288, 384), to_openpose=False, backend="onnxruntime", device="cuda")
rtmw = RTMPose(RTMW, model_input_size=(288, 384), to_openpose=False, backend="onnxruntime", device="cuda")
cuda_check(yolox, halpe, rtmw)

# 0) same-harness baseline so speed is comparable (and to confirm it reproduces data/pose2x)
if "base" in VARIANTS:
    timing["base"] = run("base", Body(yolox, halpe, wholebody=False))
# 1) RTMW wholebody
if "rtmw" in VARIANTS:
    timing["rtmw"] = run("rtmw", Body(yolox, rtmw, wholebody=True), extra=lambda v, r: hand_pass(v, r, rtmw))
json.dump(timing, open("/content/out/timing.json", "w"), indent=1, default=float)
# 2) RF-DETR person detector
if "rfdetr" in VARIANTS:
  try:
    timing["rfdetr"] = run("rfdetr", Body(RFDETRPerson("large", 0.5), halpe, wholebody=False))
  except Exception as e:
    import traceback; traceback.print_exc()
    print("RFDETR_FAILED", repr(e), flush=True)
    timing["rfdetr_error"] = repr(e)
json.dump(timing, open("/content/out/timing.json", "w"), indent=1, default=float)
shutil.make_archive("/content/posecmp_out", "zip", "/content/out")
print("DONE", flush=True)
