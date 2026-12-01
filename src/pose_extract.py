"""Video -> pose .npz. Default: ONNX MoveNet COCO-17; optional: MediaPipe-33.

Arrays: kp2d (T,K,2) pixels, kp3d (T,K,3), conf (T,K), valid (T,), fps.
ONNX kp3d is NaN; MediaPipe kp3d is hip-centred world coordinates in metres.
Coordinates of missing frames are interpolated and Savitzky-Golay smoothed.
Confidence and validity always describe original detections, before interpolation.
"""
import argparse
from pathlib import Path

import cv2
import numpy as np
from scipy.signal import savgol_filter

MODEL_DIR = Path(__file__).parent / "models"
MODEL = MODEL_DIR / "movenet_singlepose_lightning.onnx"
MEDIAPIPE_MODEL = MODEL_DIR / "pose_landmarker_full.task"


class _OnnxPose:
    """Single-person MoveNet: letterboxed RGB [0,255], NHWC, COCO-17 y/x/score."""

    count = 17

    def __init__(self, model, min_confidence):
        import onnxruntime as ort

        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(
            str(model), sess_options=options, providers=["CPUExecutionProvider"])
        inputs, outputs = self.session.get_inputs(), self.session.get_outputs()
        if len(inputs) != 1 or len(outputs) != 1:
            raise ValueError("expected MoveNet SinglePose with one input and output")
        self.input, self.output = inputs[0], outputs[0]
        shape = self.input.shape
        if (len(shape) != 4 or shape[0] != 1 or shape[3] != 3
                or not all(isinstance(n, int) and n > 0 for n in shape[1:3])):
            raise ValueError("MoveNet input must have fixed NHWC shape [1,H,W,3]")
        dtypes = {"tensor(int32)": np.int32, "tensor(uint8)": np.uint8,
                  "tensor(float)": np.float32}
        if self.input.type not in dtypes:
            raise ValueError(f"unsupported MoveNet input type: {self.input.type}")
        self.dtype = dtypes[self.input.type]
        self.height, self.width = shape[1:3]
        self.min_confidence = min_confidence

    def detect(self, bgr, timestamp_ms):
        h, w = bgr.shape[:2]
        scale = min(self.width / w, self.height / h)
        rw, rh = max(1, round(w * scale)), max(1, round(h * scale))
        left, top = (self.width - rw) // 2, (self.height - rh) // 2
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        image = np.zeros((self.height, self.width, 3), self.dtype)
        image[top:top + rh, left:left + rw] = cv2.resize(rgb, (rw, rh))
        result = np.asarray(self.session.run(
            [self.output.name], {self.input.name: image[None]})[0])
        if result.shape != (1, 1, 17, 3):
            raise ValueError(f"expected MoveNet output [1,1,17,3], got {result.shape}")
        result = result[0, 0]
        conf = result[:, 2].astype(float)
        if not np.isfinite(result).all() or np.any((conf < 0) | (conf > 1)):
            raise ValueError("MoveNet returned non-finite coordinates or invalid confidence")
        points = np.column_stack(((result[:, 1] * self.width - left) * w / rw,
                                  (result[:, 0] * self.height - top) * h / rh))
        # Require shoulders and hips: head/limb-only guesses do not establish a pose.
        valid = bool(np.min(conf[[5, 6, 11, 12]]) >= self.min_confidence)
        if not valid:
            points[:] = np.nan
        return points, np.full((17, 3), np.nan), conf, valid

    def close(self):
        pass


class _MediaPipePose:
    count = 33

    def __init__(self, model, min_confidence):
        # Optional: the default backend never imports the blocked MediaPipe DLLs.
        from mediapipe import Image, ImageFormat
        from mediapipe.tasks.python import BaseOptions, vision

        self.Image, self.ImageFormat = Image, ImageFormat
        opts = vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(model)),
            running_mode=vision.RunningMode.VIDEO,
            min_pose_detection_confidence=min_confidence)
        self.landmarker = vision.PoseLandmarker.create_from_options(opts)

    def detect(self, bgr, timestamp_ms):
        h, w = bgr.shape[:2]
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        res = self.landmarker.detect_for_video(
            self.Image(self.ImageFormat.SRGB, rgb), timestamp_ms)
        if not res.pose_landmarks:
            return np.full((33, 2), np.nan), np.full((33, 3), np.nan), np.zeros(33), False
        p, world = res.pose_landmarks[0], res.pose_world_landmarks[0]
        return (np.array([[q.x * w, q.y * h] for q in p]),
                np.array([[q.x, q.y, q.z] for q in world]),
                np.array([q.visibility for q in p]), True)

    def close(self):
        self.landmarker.close()


def fill_missing(x, valid):
    """Linearly interpolate frames where valid is False (edges hold nearest value).

    x: (T, ...) array. Returns a float copy; unchanged if no frame is valid."""
    x = np.asarray(x, float).copy()
    if valid.all() or not valid.any():
        return x
    t, idx = np.arange(len(x)), np.flatnonzero(valid)
    flat = x.reshape(len(x), -1)
    for j in range(flat.shape[1]):
        flat[:, j] = np.interp(t, idx, flat[idx, j])
    return flat.reshape(x.shape)


def smooth(x, window=9, order=2):
    """Savitzky-Golay smoothing along time (axis 0). Window shrinks for short clips."""
    n = len(x)
    window = min(window, n if n % 2 else n - 1)
    if window <= order:
        return x
    return savgol_filter(x, window, order, axis=0)


def extract(video, model=None, backend="onnx", min_confidence=0.3):
    """Return pose arrays. Models must be local; see models/README.md.

    ONNX frame validity requires all four torso scores >= min_confidence.
    Individual joints retain their own confidence; consult conf before computing
    features from low-confidence joints in an otherwise valid frame.
    """
    if backend not in ("onnx", "mediapipe"):
        raise ValueError("backend must be 'onnx' or 'mediapipe'")
    if not 0 < min_confidence <= 1:
        raise ValueError("min_confidence must be in (0,1]")
    model = Path(model) if model is not None else (
        MODEL if backend == "onnx" else MEDIAPIPE_MODEL)
    if not model.is_file():
        raise FileNotFoundError(f"missing {backend} model: {model}; see {MODEL_DIR / 'README.md'}")
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        cap.release()
        raise IOError(f"cannot open {video}")
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not np.isfinite(fps) or fps <= 0:
        fps = 30.0
    kp2d, kp3d, conf, valid = [], [], [], []
    estimator = None
    try:
        estimator = (_OnnxPose if backend == "onnx" else _MediaPipePose)(model, min_confidence)
        i = 0
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            # Strictly increasing millisecond timestamps, including fps > 1000.
            p, world, scores, detected = estimator.detect(bgr, max(i, round(i * 1000 / fps)))
            i += 1
            kp2d.append(p)
            kp3d.append(world)
            conf.append(scores)
            valid.append(detected)
    finally:
        cap.release()
        if estimator is not None:
            estimator.close()
    count = estimator.count
    valid = np.array(valid, bool)
    out = dict(kp2d=np.array(kp2d, float).reshape(-1, count, 2),
               kp3d=np.array(kp3d, float).reshape(-1, count, 3),
               conf=np.array(conf, float).reshape(-1, count), valid=valid, fps=fps)
    for k in ("kp2d", "kp3d"):
        # ONNX has no world coordinates; SciPy cannot fit all-NaN edge windows.
        if valid.any() and not np.isnan(out[k]).all():
            out[k] = smooth(fill_missing(out[k], valid))
    return out


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("output")
    parser.add_argument("--backend", choices=("onnx", "mediapipe"), default="onnx")
    parser.add_argument("--model", type=Path)
    parser.add_argument("--min-confidence", type=float, default=0.3)
    args = parser.parse_args(argv)
    out = extract(args.video, args.model, args.backend, args.min_confidence)
    np.savez_compressed(args.output, **out)
    detected = out['valid'].mean() if len(out['valid']) else 0.0
    print(f"{len(out['valid'])} frames, {detected:.0%} detected, fps={out['fps']:.1f}")


if __name__ == "__main__":
    import sys

    main(sys.argv[1:])
