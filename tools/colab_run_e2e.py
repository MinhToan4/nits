"""End-to-end check of the job server on a GPU, ON COLAB ONLY (in-process TestClient: no port is opened).

Uploads real clips through POST /v1/jobs, polls GET /v1/jobs/{id}, and records timings plus the result
(verdict, score, feedback, overlay) exactly as the phone app would receive it.
Output: /content/e2e_out.json
"""
import glob, json, os, sys, time, zipfile

os.chdir("/content")
if not os.path.isdir("/content/src"):
    zipfile.ZipFile("/content/payload.zip").extractall("/content")
sys.path.insert(0, "/content")
os.environ.update(POSE_DEVICE="cuda", POSE_MODE="performance", NITS_DATA_DIR="/content/server_data",
                  NITS_API_KEYS="colab-test-key", NITS_MAX_MB="100")
os.makedirs("/content/models/ball", exist_ok=True)
if os.path.exists("/content/own_best.onnx"):
    os.replace("/content/own_best.onnx", "/content/models/ball/own_best.onnx")
from rtmlib import BodyWithFeet
BodyWithFeet(mode="performance", to_openpose=False, backend="onnxruntime", device="cpu")   # fetch weights

from fastapi.testclient import TestClient
import src.server.app as app_module

H = {"X-API-Key": "colab-test-key"}
JOBS = [  # (clip, action, form fields)
    ("E2/plos_pone_s001_set_shot.ogv", "E2", dict(tay_nem="phai", camera_thang="true", mot_nguoi="true")),
    ("E3/plos_pone_s009_jump_shot.ogv", "E3", dict(tay_nem="phai", camera_thang="true", mot_nguoi="true")),
    ("D1/mart570_dribble_high.mp4", "D1", dict(camera_thang="true", mot_nguoi="true")),
    ("E2/bball_youth_shot_05.ogv", "E2", dict(tay_nem="phai", subject_x="0.5", subject_y="0.6")),   # tap-to-select path
]
OUT = {}
with TestClient(app_module.app) as client:
    print("E2E health", client.get("/healthz").json(), flush=True)
    for rel, action, fields in JOBS:
        path = "/content/data/open/clips/" + rel
        t0 = time.perf_counter()
        with open(path, "rb") as f:
            r = client.post("/v1/jobs", files={"file": (os.path.basename(path), f)},
                            data=dict(action=action, **fields), headers=H)
        t_upload = time.perf_counter() - t0
        job = r.json()["job_id"]
        status = None
        while time.perf_counter() - t0 < 900:
            status = client.get("/v1/jobs/" + job, headers=H).json()
            if status["status"] in ("done", "failed"):
                break
            time.sleep(0.5)
        total = time.perf_counter() - t0
        res = status.get("result") or {}
        OUT[rel] = dict(http=r.status_code, upload_s=t_upload, total_s=total, status=status["status"],
                        error=status.get("error"), verdict=res.get("verdict"), score=res.get("score"),
                        n_criteria=len(res.get("criteria", [])), schema=res.get("schema_version"),
                        feedback=res.get("feedback"), input=res.get("quality", {}).get("input"),
                        ball=res.get("quality", {}).get("ball_runtime"))
        print("E2E", rel, status["status"], res.get("verdict"), "%.1fs" % total, flush=True)
    leftovers = glob.glob("/content/server_data/uploads/*")
    OUT["uploads_left_after_jobs"] = leftovers
    print("E2E uploads left:", leftovers, flush=True)
json.dump(OUT, open("/content/e2e_out.json", "w"), indent=1, default=float, ensure_ascii=False)
print("DONE", flush=True)
