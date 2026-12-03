"""Speed-up variants for the SAME pose models, ON COLAB ONLY.

Variants: cuda_fp32 (reference), cuda_fp16 (onnxconverter-common), trt_fp16 (TensorRT EP + engine cache).
For each: phase timings (det pre/run/post, pose total) and keypoint drift versus cuda_fp32.
Output: /content/bench2_out.json
"""
import glob, json, os, subprocess, sys, time, traceback, zipfile

os.chdir("/content")
if not os.path.isdir("/content/src"):
    zipfile.ZipFile("/content/payload.zip").extractall("/content")
sys.path.insert(0, "/content")
import numpy as np, onnxruntime as ort, cv2

OUT = {}
def log(key, value):
    OUT[key] = value
    print("BENCH2", key, json.dumps(value, default=float)[:900], flush=True)
    json.dump(OUT, open("/content/bench2_out.json", "w"), indent=1, default=float)

log("ort", dict(version=ort.__version__, providers=ort.get_available_providers()))
try:
    import tensorrt
    log("tensorrt", tensorrt.__version__)
except Exception as e:
    log("tensorrt", "MISSING " + str(e)[:120])

from rtmlib import BodyWithFeet
for m in ("balanced", "performance"):
    BodyWithFeet(mode=m, to_openpose=False, backend="onnxruntime", device="cpu")

N = int(os.environ.get("BENCH_FRAMES", "60"))
def read(path, n=N):
    cap = cv2.VideoCapture(path); fr = []
    while len(fr) < n:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    return fr
CLIPS = {os.path.basename(p): read(p) for p in sorted(glob.glob("/content/data/bench/*")) if p.endswith(("s001.ogv", "t02.mp4"))}

def to_fp16(path):
    import onnx
    from onnxconverter_common import float16
    out = "/content/fp16_" + os.path.basename(path)
    if not os.path.exists(out):
        m = onnx.load(path)
        m16 = float16.convert_float_to_float16(m, keep_io_types=True)
        onnx.save(m16, out)
    return out

def make_session(path, variant, tag):
    so = ort.SessionOptions()
    if variant == "cuda_fp32":
        return ort.InferenceSession(path, so, providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
    if variant == "cuda_fp16":
        return ort.InferenceSession(to_fp16(path), so, providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
    if variant == "trt_fp16":
        opts = {"trt_fp16_enable": True, "trt_engine_cache_enable": True,
                "trt_engine_cache_path": "/content/trt_cache", "trt_max_workspace_size": 2 << 30}
        os.makedirs("/content/trt_cache", exist_ok=True)
        return ort.InferenceSession(path, so, providers=[("TensorrtExecutionProvider", opts),
                                    "CUDAExecutionProvider", "CPUExecutionProvider"])
    raise ValueError(variant)

def build_body(mode, variant):
    os.environ["POSE_MODE"] = mode; os.environ["POSE_DEVICE"] = "cuda"
    from src.pose_track import local_body
    body = local_body()
    if variant != "cuda_fp32":
        t0 = time.perf_counter()
        body.det_model.session = make_session(body.det_model.onnx_model, variant, "det")
        body.pose_model.session = make_session(body.pose_model.onnx_model, variant, "pose")
        body._build_s = time.perf_counter() - t0
    return body

def run_frames(body, frames):
    """Per-frame phase timing + outputs (boxes, keypoints, scores)."""
    det = body.det_model
    rows, outs = [], []
    warm = frames[:4]
    for f in warm:
        b = det(f)
        if len(b): body.pose_model(f, bboxes=b)
    t_pre, t_run, t_post, t_pose = [], [], [], []
    for f in frames:
        t0 = time.perf_counter()
        img, ratio = det.preprocess(f); t1 = time.perf_counter()
        raw = det.inference(img)[0]; t2 = time.perf_counter()
        boxes = det.postprocess(raw, ratio); t3 = time.perf_counter()
        if len(boxes):
            kp, sc = body.pose_model(f, bboxes=boxes)
        else:
            kp, sc = np.empty((0, 26, 2)), np.empty((0, 26))
        t4 = time.perf_counter()
        t_pre.append(t1 - t0); t_run.append(t2 - t1); t_post.append(t3 - t2); t_pose.append(t4 - t3)
        outs.append((np.asarray(boxes), np.asarray(kp), np.asarray(sc)))
    m = lambda a: float(np.mean(a) * 1000)
    tot = np.array(t_pre) + np.array(t_run) + np.array(t_post) + np.array(t_pose)
    return dict(det_pre_ms=m(t_pre), det_run_ms=m(t_run), det_post_ms=m(t_post), pose_ms=m(t_pose),
                total_ms=m(tot), fps=float(len(frames) / tot.sum())), outs

def drift(ref, test):
    """Median joint error / torso, matching persons by nearest box centre."""
    errs, miss = [], 0
    for (rb, rk, rs), (tb, tk, ts) in zip(ref, test):
        if not len(rb):
            continue
        for i in range(len(rb)):
            if not len(tb):
                miss += 1; continue
            c = (rb[i, :2] + rb[i, 2:]) / 2
            j = int(np.argmin(np.linalg.norm((tb[:, :2] + tb[:, 2:]) / 2 - c, axis=1)))
            good = (rs[i] > 0.3) & (ts[j] > 0.3)
            if good.sum() < 8:
                continue
            torso = np.linalg.norm(rk[i, [5, 6]].mean(0) - rk[i, [11, 12]].mean(0))
            if torso < 5:
                continue
            errs.append(np.linalg.norm(rk[i][good] - tk[j][good], axis=1) / torso)
        miss += max(0, len(rb) - len(tb))
    e = np.concatenate(errs) if errs else np.array([np.nan])
    return dict(median=float(np.nanmedian(e)), p95=float(np.nanpercentile(e, 95)),
                p99=float(np.nanpercentile(e, 99)), lost_persons=int(miss))

for mode in ("balanced", "performance"):
    for clip, frames in CLIPS.items():
        ref_out = None
        for variant in ("cuda_fp32", "cuda_fp16", "trt_fp16"):
            key = "%s/%s/%s" % (clip, mode, variant)
            try:
                t0 = time.perf_counter()
                body = build_body(mode, variant)
                res, outs = run_frames(body, frames)       # includes TRT engine build in warm-up
                res["wall_incl_build_s"] = time.perf_counter() - t0
                res["det_providers"] = body.det_model.session.get_providers()
                res["pose_providers"] = body.pose_model.session.get_providers()
                if variant == "cuda_fp32":
                    ref_out = outs
                elif ref_out is not None:
                    res["drift_vs_fp32"] = drift(ref_out, outs)
                log(key, res)
            except Exception as e:
                log(key, "FAIL " + repr(e)[:300])
                traceback.print_exc()
print("DONE", flush=True)
