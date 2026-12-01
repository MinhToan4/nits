# Offline ball detector (experimental)

`own_best.onnx` is a byte-for-byte copy of `data/pose2/own_best.onnx`, trained on
own labelled frames plus Roboflow data with Ultralytics YOLO11s. No `.pt` file or
Ultralytics package is loaded at inference. The clean-room NumPy decoder uses
CPU ONNX Runtime and OpenCV resize/video decoding. There are no downloads.

- File: 38,138,327 bytes (36.37 MiB).
- SHA-256: `9b0c1a2f435411bd5566607a310fc704f86f22b55e5fbb664325d362d404790f`.
- Input: `images`, float32 RGB `[1,3,960,960]`, centred letterbox, `/255`.
- Output: `output0`, `[1,5,18900]`, decoded `cx,cy,w,h,class_score`.
- Single class: Basketball; no separate objectness multiplication/sigmoid.
- Export metadata: Ultralytics 8.4.223, opset 17, fixed batch/shape, no built-in NMS.
- Score cutoff 0.05, NMS IoU 0.7, maximum 10 candidates/frame: numeric settings
  and their provenance live in `src/rules/ball_detect_thresholds.yaml`.

The export declares **AGPL-3.0** in its own metadata. As already described in
[the mobile roadmap](../../docs/18_mobile_roadmap.md), training with Ultralytics
creates an AGPL caveat for weights and a distributed/networked product using
them. A clean-room decoder does not remove that caveat. This copy is for
experiments. Before a proprietary release, review licensing and either obtain
suitable licensing or retrain/export with a suitably licensed stack. Dataset
permissions/attribution remain separate (see existing dataset SOURCES files).
This README records the existing project caveat, not a new licensing clearance.

Offline verification: `python tests/ball2_runtime_check.py` compares top-ranked
boxes on 30 predetermined frames of three local clips to cached own detections.
28/30 (93.3%) have IoU >= 0.9; late s001 frames 103/115 fail (0.773/0.761).
The cache was made with `.pt`/rectangular inference, whereas this fixed export
uses a square input; scores are not identical. This comparison is not ball
recall, false-alarm validation, or technique accuracy. Mean CPU time observed
was 0.224 s/frame with four intra-op threads, with another CPU job running;
not a mobile benchmark. Full rows: `data/pose2/ball_overlays/runtime_equivalence.json`.
ONNX Runtime Mobile remains a possible consumer; Core ML/TFLite portability,
quantization and device performance have not been tested.

Run: `python -m src.judge_video clip.mp4 --action E3`.
`--no-ball` skips ball inference. `--ball-model PATH` selects another compatible
local export. If the model or ONNX Runtime is missing, pose judging continues,
ball evidence stays unknown, and `quality.ball_runtime.reason` explains why.
Runtime uses own only; old detectors exist only as offline caches. Its coverage
must not be assumed to match offline own+old fusion. Actor identity, upright
camera, view and court/contact context are never certified by confidence scores.


## Cập nhật 2026-12-01 (theo quyết định của người dùng: dự án dùng cá nhân, chọn mô hình tốt hơn)
- `own_best.onnx` = **vòng 2, biến thể B** (nhãn riêng 269 khung + 76 khung từ video YouTube + dữ liệu Roboflow). Đo trên 88 khung giữ riêng: tìm đúng bóng 84,4%, báo bóng giả 10,7%.
- `own_best_r2a.onnx` = biến thể A (không dùng dữ liệu YouTube): 84,4% / 16,1%. **Đây là bản phải dùng nếu sau này phát hành thương mại** (video YouTube không được dùng cho sản phẩm).
- `own_best_round1.onnx` = vòng 1 (so sánh).
- Trọng số huấn luyện bằng Ultralytics chịu AGPL-3.0, xem `docs/18_mobile_roadmap.md`.
