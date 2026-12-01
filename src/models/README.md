# Pose models

## Default: MoveNet SinglePose Lightning (ONNX, COCO-17)

Expected local file: `src/models/movenet_singlepose_lightning.onnx`.

Selected for single-person clips: one small CPU model, no separate detector,
192x192 RGB input, 17 COCO joints. Full-frame letterboxing assumes the person
occupies a substantial part of the image; small/distant people may need cropping.

- Source: [Xenova ONNX conversion](https://huggingface.co/Xenova/movenet-singlepose-lightning).
- Pinned download: https://huggingface.co/Xenova/movenet-singlepose-lightning/resolve/3e8a9b8b66175104eb759d5a1b5d338eb013b5cb/onnx/model.onnx
- License: **Apache-2.0**, as declared by the conversion repository and
  [Google's original model card](https://storage.googleapis.com/movenet/MoveNet.SinglePose%20Model%20Card.pdf).
- License text: https://www.apache.org/licenses/LICENSE-2.0
- Model authors: Francois Belletti, Yu-Hui Chen, Ard Oerlemans, Ronny Votel (Google).

**Provisioning status (2026-11-09):** the sandbox blocked the download with
`URLError: <urlopen error [WinError 10061] No connection could be made because the target machine actively refused it>`.
The weights are **not included**, and real-model inference/CPU throughput have
not been validated here. Download attempts stopped after this failure. The
backend does not download models automatically. ONNX Runtime 1.31 is available
in system Python but was absent from `.venv` during implementation.

After provisioning the model and requirements in an environment with network
access, run:

```powershell
D:\NITS\.venv\Scripts\python -m src.pose_extract input.mp4 output.npz
```

ONNX input is NHWC RGB in [0,255]; output is `[1,1,17,3]` in normalized
`y,x,confidence` order. Letterbox padding is removed to recover video pixels.
The saved keys remain `kp2d`, `kp3d`, `conf`, `valid`, `fps`, with 17 joints;
`kp3d` is NaN. Frames require all four shoulder/hip scores >= 0.3 by default
(`--min-confidence` overrides it). Confidence is kept even for rejected frames.
Coordinates are interpolated/smoothed; validity and confidence are not.

`src.features` infers COCO-17 from array shape or accepts `COCO17_INDEX` via
`index_map`. Wrist angles are NaN because COCO has no finger landmarks.
Use native COCO indices or names such as `"r_wr"` for `normalised_speed`;
legacy MediaPipe integer constants refer only to MediaPipe arrays.

## Optional: MediaPipe PoseLandmarker Full

Existing file: `pose_landmarker_full.task` (33 MediaPipe landmarks).
Source: https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task

License: Apache-2.0; upstream documentation:
https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker

Select with `--backend mediapipe`. This backend remains subject to local App
Control policy. No policy changes or DLL unblocking are performed.
