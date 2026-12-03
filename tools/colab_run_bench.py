"""GPU benchmark for the NITS pipeline. Runs ON COLAB ONLY (never on the user's PC).

Measures, per clip and per pose mode (balanced / performance):
  decode, person detector, RTMPose, ball ONNX (preprocess / run / decode),
  CPU baseline, pose-session batching, and end-to-end extract_subject.
Also records whether CUDAExecutionProvider is really active in every session.
Output: /content/bench_out.json (+ BENCH lines on stdout, ASCII only).
"""
import glob, json, os, subprocess, sys, time, zipfile

os.chdir("/content")
if not os.path.isdir("/content/src"):
    zipfile.ZipFile("/content/payload.zip").extractall("/content")
sys.path.insert(0, "/content")
import numpy as np, onnxruntime as ort, cv2

OUT = {}
def log(key, value):
    OUT[key] = value
    print("BENCH", key, json.dumps(value, default=float), flush=True)

def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()

log("nvidia_smi", sh("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader"))
log("nvcc", sh("nvcc --version | tail -1"))
log("ort", dict(version=ort.__version__, providers=ort.get_available_providers(), device=ort.get_device()))
log("cpu_count", os.cpu_count())

# Download rtmlib weights for both modes into the default cache.
from rtmlib import BodyWithFeet
for m in ("balanced", "performance"):
    BodyWithFeet(mode=m, to_openpose=False, backend="onnxruntime", device="cpu")

clips = sorted(glob.glob("/content/data/bench/*"))
MAXF = 150

def read_frames(path, limit=MAXF):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames, t0 = [], time.perf_counter()
    while len(frames) < limit:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    dt = time.perf_counter() - t0
    h, w = frames[0].shape[:2]
    return frames, dict(w=w, h=h, fps=fps, n=len(frames), decode_fps=len(frames) / dt)

def ms(a):
    a = np.asarray(a) * 1000
    return dict(mean=float(a.mean()), p50=float(np.median(a)), p95=float(np.percentile(a, 95)))

def pose_bench(frames, mode, device, n):
    os.environ["POSE_MODE"] = mode
    os.environ["POSE_DEVICE"] = "cuda" if device == "gpu" else "cpu"
    from src.pose_track import local_body
    body = local_body()
    prov = dict(det=body.det_model.session.get_providers(), pose=body.pose_model.session.get_providers())
    use = frames[:n]
    for f in use[:3]:                      # warm-up
        body.pose_model(f, bboxes=body.det_model(f))
    td, tp, tn = [], [], []
    for f in use:
        t0 = time.perf_counter(); boxes = body.det_model(f); t1 = time.perf_counter()
        if len(boxes):
            body.pose_model(f, bboxes=boxes)
        t2 = time.perf_counter()
        td.append(t1 - t0); tp.append(t2 - t1); tn.append(len(boxes))
    tot = np.asarray(td) + np.asarray(tp)
    return dict(providers=prov, det_ms=ms(td), pose_ms=ms(tp), total_ms=ms(tot),
                pipeline_fps=float(len(use) / tot.sum()), persons_mean=float(np.mean(tn))), body

def batch_bench(body, mode, device):
    """Does the pose ONNX accept batch > 1, and how much does it help?"""
    s = body.pose_model.session
    inp = s.get_inputs()[0]
    res = dict(input_name=inp.name, input_shape=inp.shape)
    h, w = inp.shape[2], inp.shape[3]
    for b in (1, 4, 8, 16, 32):
        try:
            x = np.random.rand(b, 3, h, w).astype(np.float32)
            s.run(None, {inp.name: x})
            t0 = time.perf_counter()
            for _ in range(5):
                s.run(None, {inp.name: x})
            res["b%d_ms_per_sample" % b] = (time.perf_counter() - t0) / 5 / b * 1000
        except Exception as e:
            res["b%d" % b] = "FAIL " + str(e)[:80]
            break
    return res

def ball_bench(frames, device):
    from src.ball_detect import letterbox, decode
    path = "/content/own_best.onnx"
    prov = ["CUDAExecutionProvider", "CPUExecutionProvider"] if device == "gpu" else ["CPUExecutionProvider"]
    s = ort.InferenceSession(path, providers=prov)
    name = s.get_inputs()[0].name
    n = 60 if device == "gpu" else 12
    use = frames[:n]
    x0, _, _ = letterbox(use[0]); s.run(None, {name: x0}); s.run(None, {name: x0})
    tp, tr, td = [], [], []
    for f in use:
        t0 = time.perf_counter(); x, r, pad = letterbox(f); t1 = time.perf_counter()
        out = s.run(None, {name: x})[0]; t2 = time.perf_counter()
        decode(out, r, pad, f.shape); t3 = time.perf_counter()
        tp.append(t1 - t0); tr.append(t2 - t1); td.append(t3 - t2)
    tot = np.asarray(tp) + np.asarray(tr) + np.asarray(td)
    return dict(providers=s.get_providers(), pre_ms=ms(tp), run_ms=ms(tr), dec_ms=ms(td),
                total_ms=ms(tot), fps=float(len(use) / tot.sum()))

for clip in clips:
    key = os.path.basename(clip)
    frames, info = read_frames(clip)
    log(key + "/video", info)
    for mode in ("balanced", "performance"):
        r, body = pose_bench(frames, mode, "gpu", len(frames))
        log("%s/pose_gpu_%s" % (key, mode), r)
        if key == os.path.basename(clips[0]):
            log("%s/batch_gpu_%s" % (key, mode), batch_bench(body, mode, "gpu"))
    r, _ = pose_bench(frames, "balanced", "cpu", 20)
    log(key + "/pose_cpu_balanced", r)
    log(key + "/ball_gpu", ball_bench(frames, "gpu"))
    log(key + "/ball_cpu", ball_bench(frames, "cpu"))

# End-to-end: the real extract_subject entry point (decodes the video itself).
from src.pose_track import extract_subject
for clip in clips[:2]:
    for mode in ("balanced", "performance"):
        os.environ["POSE_MODE"] = mode; os.environ["POSE_DEVICE"] = "cuda"
        t0 = time.perf_counter(); d = extract_subject(clip); dt = time.perf_counter() - t0
        n = len(d["kp17"])
        log("%s/e2e_gpu_%s" % (os.path.basename(clip), mode), dict(frames=n, seconds=dt, fps=n / dt))

json.dump(OUT, open("/content/bench_out.json", "w"), indent=1, default=float)
print("DONE", flush=True)
