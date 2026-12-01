Workdir D:\NITS. Read docs\01_taxonomy_dong_tac.md for context. Environment: Windows, Python 3.12, CPU only, currently only numpy/opencv-headless/onnxruntime installed.
Task: create the pose-feature foundation under D:\NITS\src (do not touch docs\ or agent_prompts\):
1. Create venv D:\NITS\.venv, install mediapipe (or if unavailable on py3.12 use an onnxruntime RTMPose/MoveNet approach), opencv-python, numpy, scipy, scikit-learn, pyyaml. Record versions in requirements.txt.
2. src/pose_extract.py: video -> per-frame 2D(+3D if available) keypoints (33 MediaPipe landmarks or COCO-17), saved as .npz with fps, confidence; smoothing (One-Euro or Savitzky-Golay); CLI: python -m src.pose_extract in.mp4 out.npz. Handle missing detections.
3. src/features.py: joint angles (knee, hip, elbow, shoulder, wrist), trunk lean, head pitch, hip-height oscillation, left/right symmetry, velocities, normalised by torso length; pure numpy functions with docstrings and unit tests in tests/test_features.py (use synthetic keypoints).
4. src/segment.py: simple phase/repetition segmentation from wrist/hip signals (peak detection) with unit tests.
5. A synthetic smoke test that runs without any real video (generate a fake skeleton sequence) and pass `python -m pytest`.
Keep code small and readable. Report: what installed, versions, test results, and anything blocked. Do not download large datasets.
