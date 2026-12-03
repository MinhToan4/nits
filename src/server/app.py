"""Vendor-neutral job server: phone uploads a short clip, GPU worker returns the JSON result.

Run:  uvicorn src.server.app:app --host 0.0.0.0 --port 8000
Config (environment): NITS_DATA_DIR, NITS_API_KEYS (comma list; empty = open, dev only),
NITS_MAX_MB (default 100), NITS_KEEP_HOURS (result retention, default 24).
Privacy: the uploaded video is deleted as soon as processing ends (success or failure).
One worker thread = one GPU job at a time (clips are short; add workers only when measured).
"""
import hashlib
import json
import logging
import os
import queue
import secrets
import sqlite3
import threading
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse

API_VERSION = "v1"
ALLOWED = (".mp4", ".mov", ".m4v", ".webm", ".ogv", ".avi")
DATA = Path(os.environ.get("NITS_DATA_DIR", "server_data"))
MAX_BYTES = int(float(os.environ.get("NITS_MAX_MB", "100")) * 1024 * 1024)
KEEP_SECONDS = float(os.environ.get("NITS_KEEP_HOURS", "24")) * 3600
KEYS = {k.strip() for k in os.environ.get("NITS_API_KEYS", "").split(",") if k.strip()}

_jobs = queue.Queue()
_db_lock = threading.Lock()
_con = None


def _db():
    global _con
    if _con is None:
        DATA.mkdir(parents=True, exist_ok=True)
        _con = sqlite3.connect(DATA / "jobs.sqlite3", check_same_thread=False)
        _con.execute("""CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, owner TEXT, idem TEXT, status TEXT,
                        action TEXT, params TEXT, result TEXT, error TEXT, created REAL, finished REAL)""")
        _con.execute("CREATE UNIQUE INDEX IF NOT EXISTS idem_idx ON jobs(owner, idem) WHERE idem IS NOT NULL")
    return _con


def _owner(key):
    # Constant-time comparison against every configured key (no early exit on a prefix match).
    if KEYS and not any([secrets.compare_digest((key or "").encode(), k.encode()) for k in KEYS]):
        raise HTTPException(401, "API key không hợp lệ")
    return hashlib.sha256((key or "anonymous").encode()).hexdigest()[:16]


def process(video_path, action, params):
    """Run the real pipeline (GPU if POSE_DEVICE=cuda). Replaced by tests."""
    from src.judge_video import judge_video
    from src.user_context import build_context
    hand, ctx = build_context(params.get("tay_nem"), params.get("camera_thang"),
                              params.get("mot_nguoi"), params.get("goc_ben"))
    point = (params["subject_x"], params["subject_y"]) if params.get("subject_x") is not None else None
    return judge_video(video_path, action, ball_context=ctx or None, shooting_hand=hand, subject_point=point)


def _purge():
    with _db_lock:
        _db().execute("DELETE FROM jobs WHERE finished IS NOT NULL AND finished < ?", (time.time() - KEEP_SECONDS,))
        _db().commit()


def _finish(job_id, status, result=None, error=None):
    with _db_lock:
        _db().execute("UPDATE jobs SET status=?, result=?, error=?, finished=? WHERE id=?",
                      (status, result, error, time.time(), job_id))
        _db().commit()


def _worker():
    """One job at a time. Nothing a job does may kill this thread or keep its video."""
    while True:
        job_id, path = _jobs.get()
        try:
            with _db_lock:
                row = _db().execute("SELECT action, params FROM jobs WHERE id=?", (job_id,)).fetchone()
                _db().execute("UPDATE jobs SET status='running' WHERE id=?", (job_id,))
                _db().commit()
            result = process(str(path), row[0], json.loads(row[1]))
            _finish(job_id, "done", json.dumps(result, ensure_ascii=False, default=float))
        except Exception as exc:                                   # report the failure, keep serving
            try:
                _finish(job_id, "failed", error=f"{type(exc).__name__}: {exc}"[:500])
            except Exception:
                pass                                               # DB unavailable: startup sweep fails it later
        finally:
            Path(path).unlink(missing_ok=True)                     # privacy: raw video never kept


_started = False


def start_worker():
    global _started
    if not _started:
        _started = True
        threading.Thread(target=_worker, daemon=True, name="nits-worker").start()


@asynccontextmanager
async def lifespan(_app):
    if not KEYS:
        logging.getLogger("uvicorn.error").warning(
            "NITS_API_KEYS is empty: the server is OPEN and all callers share one identity. Dev use only.")
    # Jobs interrupted by a restart cannot resume (their queue entry is gone); their videos are
    # removed too, so a crash or deploy never leaves raw footage on disk.
    for leftover in (DATA / "uploads").glob("*"):
        leftover.unlink(missing_ok=True)
    with _db_lock:
        _db().execute("UPDATE jobs SET status='failed', error='Máy chủ khởi động lại', finished=? "
                      "WHERE status IN ('queued','running')", (time.time(),))
        _db().commit()
    _purge()
    start_worker()
    yield


app = FastAPI(title="NITS basketball technique server", version=API_VERSION, lifespan=lifespan)


@app.get("/healthz")
def healthz():
    try:
        import onnxruntime as ort
        providers = ort.get_available_providers()
    except Exception:
        providers = []
    return dict(ok=True, api=API_VERSION, cuda="CUDAExecutionProvider" in providers,
                pose_mode=os.environ.get("POSE_MODE", "balanced"),
                pose_device=os.environ.get("POSE_DEVICE", "cpu"))


@app.get("/")
def index():
    return FileResponse(Path(__file__).with_name("static") / "index.html")


@app.get("/v1/meta")
def meta():
    import yaml
    from src.rules.registry import supported
    from src.scoring import SCHEMA_VERSION
    names = yaml.safe_load((Path(__file__).resolve().parents[1] / "rules" / "action_names_vi.yaml")
                           .read_text(encoding="utf-8"))
    return dict(api=API_VERSION, schema_version=SCHEMA_VERSION,
                actions=[dict(code=c, name_vi=names.get(c, c)) for c in supported()],
                max_upload_mb=MAX_BYTES // (1024 * 1024), auth_required=bool(KEYS))


@app.get("/v1/reference/{action}")
def reference(action: str):
    """Expert example skeletons (CC BY 4.0) for the ghost overlay; 404 if the action has none."""
    from src.visual import reference_for
    data = reference_for(action)
    if not data:
        raise HTTPException(404, "Chưa có tư thế mẫu cho động tác này")
    return data


@app.post("/v1/jobs", status_code=202)
async def submit(file: UploadFile = File(...), action: str = Form(...),
                 tay_nem: str = Form(None), camera_thang: bool = Form(None), mot_nguoi: bool = Form(None),
                 goc_ben: str = Form(None), subject_x: float = Form(None), subject_y: float = Form(None),
                 x_api_key: str = Header(None), idempotency_key: str = Header(None)):
    owner = _owner(x_api_key)
    from src.rules.registry import supported
    if action not in supported():
        raise HTTPException(422, f"Mã động tác không hỗ trợ: {action}")
    if (subject_x is None) != (subject_y is None) or any(
            v is not None and not 0.0 <= v <= 1.0 for v in (subject_x, subject_y)):
        raise HTTPException(422, "subject_x và subject_y phải đi cùng nhau, mỗi giá trị trong [0, 1]")
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED:
        raise HTTPException(415, f"Định dạng video không hỗ trợ ({suffix or 'không rõ'})")
    job_id = uuid.uuid4().hex
    upload = DATA / "uploads"
    upload.mkdir(parents=True, exist_ok=True)
    path, size = upload / f"{job_id}{suffix}", 0
    params = dict(tay_nem=tay_nem, camera_thang=camera_thang, mot_nguoi=mot_nguoi, goc_ben=goc_ben,
                  subject_x=subject_x, subject_y=subject_y)
    try:
        with open(path, "wb") as out:
            while chunk := await file.read(1 << 20):
                size += len(chunk)
                if size > MAX_BYTES:
                    raise HTTPException(413, "Video quá lớn")
                out.write(chunk)
        with _db_lock:
            try:
                _db().execute("INSERT INTO jobs(id, owner, idem, status, action, params, created) "
                              "VALUES(?,?,?,?,?,?,?)",
                              (job_id, owner, idempotency_key, "queued", action, json.dumps(params), time.time()))
                _db().commit()
            except sqlite3.IntegrityError:                         # same Idempotency-Key retried/concurrent
                row = _db().execute("SELECT id, status FROM jobs WHERE owner=? AND idem=?",
                                    (owner, idempotency_key)).fetchone()
                path.unlink(missing_ok=True)
                return dict(job_id=row[0], status=row[1], duplicate=True)
    except BaseException:                                          # any failure: do not keep the upload
        path.unlink(missing_ok=True)
        raise
    _purge()
    _jobs.put((job_id, path))
    return dict(job_id=job_id, status="queued")


@app.get("/v1/jobs/{job_id}")
def status(job_id: str, x_api_key: str = Header(None)):
    owner = _owner(x_api_key)
    with _db_lock:
        row = _db().execute("SELECT status, result, error, owner FROM jobs WHERE id=?", (job_id,)).fetchone()
    if not row or not secrets.compare_digest(row[3], owner):
        raise HTTPException(404, "Không tìm thấy công việc")
    body = dict(job_id=job_id, status=row[0])
    if row[0] == "done":
        body["result"] = json.loads(row[1])
    elif row[0] == "failed":
        body["error"] = row[2]
    return body
