"""Job server contract with a stubbed pipeline (no models, no video decoding)."""
import importlib
import pathlib
import time

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("NITS_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("NITS_API_KEYS", "k1,k2")
    monkeypatch.setenv("NITS_MAX_MB", "1")
    import src.server.app as mod
    mod = importlib.reload(mod)           # fresh DB handle, queue and worker per test
    seen = {}

    def fake(path, action, params):
        seen["exists_during"] = pathlib.Path(path).exists()
        seen["path"] = path
        if params.get("tay_nem") == "boom":
            raise RuntimeError("fail")
        return dict(verdict="DUNG", action=action, schema_version="x")
    monkeypatch.setattr(mod, "process", fake)
    with TestClient(mod.app) as c:
        c.seen = seen
        yield c


def wait(c, job, key="k1"):
    for _ in range(200):
        r = c.get(f"/v1/jobs/{job}", headers={"X-API-Key": key}).json()
        if r["status"] in ("done", "failed"):
            return r
        time.sleep(0.05)
    raise AssertionError("timeout")


def post(c, name="a.mp4", data=b"x" * 100, key="k1", **extra):
    return c.post("/v1/jobs", files={"file": (name, data)}, data=dict(action="E2", **extra),
                  headers={"X-API-Key": key})


def test_happy_path_and_video_deleted(client):
    r = post(client)
    assert r.status_code == 202
    out = wait(client, r.json()["job_id"])
    assert out["status"] == "done" and out["result"]["verdict"] == "DUNG"
    assert client.seen["exists_during"] is True
    assert not pathlib.Path(client.seen["path"]).exists()   # privacy: video deleted


def test_auth_and_ownership(client):
    assert post(client, key="bad").status_code == 401
    job = post(client).json()["job_id"]
    assert client.get(f"/v1/jobs/{job}", headers={"X-API-Key": "k2"}).status_code == 404


def test_validation(client):
    assert post(client, name="a.txt").status_code == 415
    assert client.post("/v1/jobs", files={"file": ("a.mp4", b"x")}, data=dict(action="ZZ"),
                       headers={"X-API-Key": "k1"}).status_code == 422
    assert post(client, data=b"x" * (2 * 1024 * 1024)).status_code == 413


def test_failure_reported_not_crash(client):
    job = post(client, tay_nem="boom").json()["job_id"]
    assert wait(client, job)["status"] == "failed"
    assert wait(client, post(client).json()["job_id"])["status"] == "done"   # worker still alive


def test_idempotency(client):
    h = {"X-API-Key": "k1", "Idempotency-Key": "abc"}
    a = client.post("/v1/jobs", files={"file": ("a.mp4", b"x")}, data=dict(action="E2"), headers=h).json()
    b = client.post("/v1/jobs", files={"file": ("a.mp4", b"x")}, data=dict(action="E2"), headers=h).json()
    assert a["job_id"] == b["job_id"] and b["duplicate"] is True


def test_meta_and_health(client):
    m = client.get("/v1/meta").json()
    assert m["schema_version"] and {"code": "E2", "name_vi": m["actions"][[a["code"] for a in m["actions"]].index("E2")]["name_vi"]}
    assert m["auth_required"] is True
    page = client.get("/")
    assert page.status_code == 200 and "Chấm kỹ thuật bóng rổ" in page.text
    assert client.get("/healthz").json()["ok"] is True


def test_restart_removes_leftover_uploads(tmp_path, monkeypatch):
    (tmp_path / "uploads").mkdir()
    (tmp_path / "uploads" / "left.mp4").write_bytes(b"x")
    monkeypatch.setenv("NITS_DATA_DIR", str(tmp_path))
    import src.server.app as mod
    mod = importlib.reload(mod)
    with TestClient(mod.app):
        pass
    assert not list((tmp_path / "uploads").glob("*"))


def test_duplicate_key_leaves_no_second_file(client):
    h = {"X-API-Key": "k1", "Idempotency-Key": "same"}
    for _ in range(2):
        client.post("/v1/jobs", files={"file": ("a.mp4", b"x")}, data=dict(action="E2"), headers=h)
    wait(client, client.post("/v1/jobs", files={"file": ("a.mp4", b"x")}, data=dict(action="E2"), headers=h).json()["job_id"])
    assert not list((pathlib.Path(client.seen["path"]).parent).glob("*"))


def test_subject_point_is_validated_and_forwarded(client):
    assert post(client, subject_x="0.5").status_code == 422             # needs both
    assert post(client, subject_x="1.5", subject_y="0.5").status_code == 422
    seen = {}
    import src.server.app as mod
    original = mod.process
    mod.process = lambda path, action, params: seen.update(params) or original(path, action, params)
    job = post(client, subject_x="0.25", subject_y="0.75").json()["job_id"]
    assert wait(client, job)["status"] == "done"
    assert (seen["subject_x"], seen["subject_y"]) == (0.25, 0.75)


def test_reference_endpoint(client):
    r = client.get("/v1/reference/E2")
    assert r.status_code == 200 and r.json()["license"] == "CC BY 4.0" and r.json()["examples"]
    assert client.get("/v1/reference/D1").status_code == 404
