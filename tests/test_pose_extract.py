"""Video plumbing tests use explicit doubles; real-model tests require local weights."""
import builtins
import sys
import time
import shutil
import uuid
from pathlib import Path
from types import SimpleNamespace

import cv2
import numpy as np
import pytest

from src import features as F
from src import pose_extract as P


@pytest.fixture
def tmp_path():
    # pytest's mode=0o700 directories cannot be accessed in this Windows sandbox.
    # Inherit the test workspace's normal ACL instead; keep all artifacts in tests/.
    path = Path(__file__).parent / (".pose-test-" + uuid.uuid4().hex)
    path.mkdir()
    try:
        yield path
    finally:
        shutil.rmtree(path)


def write_video(path, moving=False, frames=15):
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 15, (320, 240))
    assert writer.isOpened(), "test video encoder unavailable"
    try:
        for i in range(frames):
            frame = np.zeros((240, 320, 3), np.uint8)
            if moving:
                x = 100 + i * 4
                cv2.circle(frame, (x, 45), 15, (255, 255, 255), -1)
                for a, b in [((x, 60), (x, 150)),
                             ((x, 85), (x - 40, 110 - i * 2)),
                             ((x, 85), (x + 40, 110 + i * 2)),
                             ((x, 150), (x - 25, 220)),
                             ((x, 150), (x + 25, 220))]:
                    cv2.line(frame, a, b, (255, 255, 255), 9)
            writer.write(frame)
    finally:
        writer.release()
    return path


@pytest.fixture
def fake_ort(monkeypatch, tmp_path):
    """Exercise the actual adapter without requiring ORT or downloaded weights."""
    state = SimpleNamespace(calls=[], frames=[], result=None, fail=False)

    class Session:
        def __init__(self, model, sess_options, providers):
            assert providers == ["CPUExecutionProvider"]

        def get_inputs(self):
            return [SimpleNamespace(name="input", shape=[1, 192, 192, 3], type="tensor(int32)")]

        def get_outputs(self):
            return [SimpleNamespace(name="output")]

        def run(self, outputs, inputs):
            assert outputs == ["output"]
            image = inputs["input"]
            assert image.shape == (1, 192, 192, 3) and image.dtype == np.int32
            i = len(state.calls)
            state.calls.append(i)
            state.frames.append(image.copy())
            if state.fail:
                raise RuntimeError("inference failed")
            if state.result is not None:
                return [state.result]
            result = np.full((1, 1, 17, 3), 0.5, np.float32)
            if image.max() == 0:
                result[..., 2] = 0.01
            else:
                result[..., 1] = (100 + i * 4) / 320
                result[..., 2] = 0.9 if i != 7 else 0.01
            return [result]

    monkeypatch.setitem(sys.modules, "onnxruntime", SimpleNamespace(
        SessionOptions=SimpleNamespace, InferenceSession=Session))
    model = tmp_path / "fake.onnx"
    model.write_bytes(b"test double, not real model weights")
    return state, model


@pytest.mark.parametrize("moving", [False, True], ids=["blank", "moving_figure"])
def test_generated_video_with_controlled_model(tmp_path, fake_ort, monkeypatch, moving):
    state, model = fake_ort
    original_import = builtins.__import__

    def guard(name, *args, **kwargs):
        assert not name.startswith("mediapipe"), "default backend imported MediaPipe"
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guard)
    path = write_video(tmp_path / "synthetic.mp4", moving)
    out = P.extract(path, model=model)
    assert set(out) == {"kp2d", "kp3d", "conf", "valid", "fps"}
    assert out["kp2d"].shape == (15, 17, 2)
    assert out["kp3d"].shape == (15, 17, 3) and np.isnan(out["kp3d"]).all()
    assert out["conf"].shape == (15, 17)
    assert out["valid"].dtype == bool and out["fps"] == 15
    assert len(state.calls) == 15
    if moving:
        assert out["valid"].sum() == 14 and not out["valid"][7]
        assert np.allclose(out["conf"][7], 0.01)
        # The scripted linear trajectory survives interpolation and smoothing.
        assert np.isfinite(out["kp2d"]).all()
        np.testing.assert_allclose(out["kp2d"][:, 0, 0], 100 + np.arange(15) * 4, atol=1e-4)
    else:
        assert not out["valid"].any() and np.isnan(out["kp2d"]).all()
    saved = tmp_path / "pose.npz"
    np.savez_compressed(saved, **out)
    with np.load(saved) as loaded:
        for key in out:
            np.testing.assert_equal(loaded[key], out[key])


@pytest.mark.parametrize("shape", [(240, 320), (320, 240), (239, 321)])
def test_letterbox_rgb_and_pixel_mapping(fake_ort, shape):
    state, model = fake_ort
    result = np.full((1, 1, 17, 3), 0.5, np.float32)
    result[..., 2] = 0.9
    state.result = result
    estimator = P._OnnxPose(model, 0.3)
    h, w = shape
    bgr = np.full((h, w, 3), (10, 20, 30), np.uint8)
    points, _, scores, valid = estimator.detect(bgr, 0)
    scale = min(192 / w, 192 / h)
    rw, rh = round(w * scale), round(h * scale)
    expected = [(96 - (192 - rw) // 2) * w / rw,
                (96 - (192 - rh) // 2) * h / rh]
    np.testing.assert_allclose(points, np.tile(expected, (17, 1)), atol=1e-4)
    np.testing.assert_array_equal(state.frames[0][0, 96, 96], [30, 20, 10])
    assert valid and np.allclose(scores, 0.9)


def test_invalid_model_output_fails(fake_ort):
    state, model = fake_ort
    estimator = P._OnnxPose(model, 0.3)
    for result in (np.zeros((1, 17, 3)), np.full((1, 1, 17, 3), np.nan)):
        state.result = result
        with pytest.raises(ValueError, match="MoveNet"):
            estimator.detect(np.zeros((100, 100, 3), np.uint8), 0)


def test_errors_release_capture(fake_ort, monkeypatch):
    state, model = fake_ort
    state.fail = True
    cap = SimpleNamespace(isOpened=lambda: True, get=lambda _: 30,
                          read=lambda: (True, np.zeros((20, 20, 3), np.uint8)),
                          release=lambda: setattr(state, "released", True))
    monkeypatch.setattr(P.cv2, "VideoCapture", lambda _: cap)
    with pytest.raises(RuntimeError, match="inference failed"):
        P.extract("unused", model=model)
    assert state.released


def test_input_errors(tmp_path):
    with pytest.raises(ValueError, match="backend"):
        P.extract("unused", backend="unknown")
    with pytest.raises(ValueError, match="confidence"):
        P.extract("unused", min_confidence=0)
    with pytest.raises(FileNotFoundError, match="README"):
        P.extract("unused", model=tmp_path / "absent.onnx")


def test_cli_default_and_schema(tmp_path, fake_ort):
    _, model = fake_ort
    video = write_video(tmp_path / "blank.mp4", frames=3)
    output = tmp_path / "cli.npz"
    P.main([str(video), str(output), "--model", str(model)])
    with np.load(output) as out:
        assert out["kp2d"].shape == (3, 17, 2)


def test_explicit_mediapipe_backend_keeps_33_landmarks(tmp_path, monkeypatch):
    state = SimpleNamespace(closed=False)

    class MediaPipeDouble:
        count = 33

        def __init__(self, model, min_confidence):
            assert model == P.MEDIAPIPE_MODEL

        def detect(self, bgr, timestamp_ms):
            return np.zeros((33, 2)), np.ones((33, 3)), np.ones(33), True

        def close(self):
            state.closed = True

    monkeypatch.setattr(P, "_MediaPipePose", MediaPipeDouble)
    out = P.extract(write_video(tmp_path / "optional.mp4", frames=3), backend="mediapipe")
    assert out["kp2d"].shape == (3, 33, 2)
    assert out["kp3d"].shape == (3, 33, 3)
    assert out["valid"].all() and state.closed


@pytest.mark.parametrize("moving", [False, True], ids=["blank", "moving_figure"])
def test_real_onnx_generated_video(tmp_path, moving, record_property):
    if not P.MODEL.is_file():
        pytest.skip("real MoveNet weights absent: sandbox blocked model download (WinError 10061)")
    pytest.importorskip("onnxruntime", reason="ONNX Runtime is not installed in this interpreter")
    path = write_video(tmp_path / "real_model.mp4", moving, frames=30)
    start = time.perf_counter()
    out = P.extract(path)
    elapsed = time.perf_counter() - start
    record_property("cpu_fps_including_startup", 30 / elapsed)
    print(f"real ONNX {moving=}: {30 / elapsed:.2f} CPU fps including startup")
    assert out["kp2d"].shape == (30, 17, 2)
    assert np.isnan(out["kp3d"]).all()
    assert np.isfinite(out["conf"]).all()
    if not moving:
        assert not out["valid"].any()
    # Drawings are out-of-distribution; a real model need not detect this figure.
    if out["valid"].any():
        assert np.isfinite(F.torso_length(out["kp2d"])).all()
