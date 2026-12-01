# 02 - Research: datasets, AQA prior art, CPU pose/ball, minimal-data strategy

Date of research: 2026-11-09. Target: Windows 11, CPU only, Python 3.12. Taxonomy: `D:\NITS\docs\01_taxonomy_dong_tac.md` (Tier P/B/R/X).

Legend: **[V]** = verified by me this session (fetched page, inspected wheel, or ran code). **[S]** = from a search-result summary or secondary source, not opened at the primary source. **[U]** = unverified / from memory; check before relying on it.

---

## 0. Executive summary (read this first)

1. **No public dataset has "correct vs incorrect form" labels for basketball skills.** Existing sets label action type (SpaceJam, MultiSubjects), event/outcome (BARD, made/miss), or player skill level on long highlight reels (BASKET, 1.8 TB, gated). You must record and label your own data. Public sets are useful only for pre-training/validation of the pose pipeline and for clip-level action recognition (what action is this?), not for the CORRECT/INCORRECT decision.
2. **Best-supported approach with little data = pose keypoints -> hand-designed biomechanical features (angles, timing, normalized positions) -> rule thresholds + small classical classifier (logistic regression / SVM / gradient boosting).** Deep skeleton models (ST-GCN, CTR-GCN, PoseC3D) are data-hungry; evidence on small data favors joint-angle features with simple classifiers. The one basketball few-shot project I read (Stanford CS231n 2024, 81 clips) found XGBoost on pose features far better than CNN+LSTM.
3. **Pose estimator choice on this machine:** `rtmlib` (RTMPose via onnxruntime, Apache-2.0) and legacy `mediapipe==0.10.21` (`mp.solutions.pose`) both work on py3.12 Windows. **Measured on this PC (AMD Ryzen AI 9 365, 20 threads):** MediaPipe Pose 10 / 13 / 38 ms per frame (lite / full / heavy); rtmlib Body 33 ms (lightweight mode) up to 189 ms (balanced) per frame including person detector. Note: `mediapipe 1.2.2` (latest on PyPI) has no `mp.solutions` and its native DLL was **blocked by a Windows Application Control policy** on this machine (see section 3).
4. **Ball detection is not needed for the MVP.** Start with Tier-P actions only (pose). Add a ball detector later only if Tier-B errors matter; use a small YOLOX/RTMDet-class ONNX model (Apache) fine-tuned on a few hundred of your own frames. Avoid `ultralytics` (AGPL-3.0) unless you accept the license.

---

## 1. Public datasets

### 1.1 Summary table

| Dataset | What it is | Size | Labels | License | Downloadable? | Useful for us? |
|---|---|---|---|---|---|---|
| **SpaceJam** (Francia et al.) | Single-player basketball action clips (16 RGB frames) + 2D joints | ~32,560 examples (clips + joints combined) [V] | Action class per clip, JSON; class list not on README page (I recall ~10 classes: block, pass, run, dribble, shoot, ball-in-hand, defend, pick, no-action, walk) [U] | MIT [V] (repo README fetched; license stated as MIT) | Yes, Google Drive link in README [V]: https://drive.google.com/open?id=1hLpbLmLFK2-GIvsmpJelGlEx94yQM2Ts | Action recognition only, no quality labels. Clips are short, low-res, broadcast; usable to test pose extractor on basketball motion or to pre-train an "which action" gate. |
| **BASKET** (Pan, Zhang, Bertasius, CVPR 2025) | Player highlight videos, skill-level estimation | 4,477 h, 32,232 players, 21 leagues, ~1.8 TB [V] | 20 skills rated 0-4 (0 poor, 4 excellent) at player level, CSV [V] | Not stated on GitHub page [V]; access form says research-use only, no commercial use or redistribution of annotations [S] | Gated: request via Hugging Face (huggingface.co/datasets/yulupan/BASKET) / Google form [V] | Closest thing to "quality" labels, but labels are per-player on 8-10 min reels, not per-action; 1.8 TB is impractical on a CPU-only PC. Not recommended. |
| **MultiSubjects** (Henu) | Single-person basketball actions, 1000 subjects | Count not stated [V] | 3 classes: dribble, lay-up, shoot; includes 33-keypoint BlazePose CSVs and NTU-style pose pkl [V] | CC-BY-NC-4.0 [V] | On request only (email authors) [V] | Action class only. Includes poses (handy to test a pipeline), but access is by email. |
| **BARD** (Univ. Brescia) | Basketball Action Recognition Dataset, multi-label | 60 games (2024-25), 14,676 clips after filtering, 720p [V] | Action (e.g., 2PT shot, rebound), player no., result, assist, team color; JSON [V] | Not stated [V] | Repo with download code linked from https://bodai.unibs.it/?p=1198 [V]; dataset files themselves not confirmed | Broadcast game events, not skill form. Low relevance. |
| **Basketball-51** (Shakya et al., 2021) | Broadcast clips classified by type of basket scored | Not confirmed | Scoring type | Unknown | Download location not found [S] | Not relevant to form. |
| **PoseShot free-throw set** | 75 free-throw videos with per-frame phase labels | 75 videos, 3,623 frames; dribble 906, hold 920, raise 525, throw 200, follow-through 1072 [V] | Phase of free throw (not correctness) | Dataset license not stated; paper CC BY 4.0 [V] | "On reasonable request" to author only [V] | Phase segmentation labels could inspire our own phase annotation; not obtainable freely. |
| **Stanford CS231n shot set** | 81 stationary-camera shot clips (30-50 frames, 480p) | 81 clips [V] | Make/miss (NOT form) [V] | Not stated; student project | Not published (no link found) | Shows protocol (phone on tripod, clip from shot start to before ball nears rim). |
| **ejding/shooters** | MediaPipe landmarks from BasketEvent clips | Not checked | Made/miss [S] | Not checked | GitHub | Outcome labels only. |
| **Kaggle sets** (Biomechanical Basketball Shooting Dataset; Basketball Shooting Simulation; NBA Player Shooting Motions; Projectile Motion in Basketball) | Wristband-sensor or tabular or 3D trajectory data | small/tabular | Shot outcome, release angle, etc. | Per-page (not checked) | Yes (Kaggle login) | Not video. Possibly synthetic ("simulation"). Not recommended. https://www.kaggle.com/datasets/ziya07/biomechanical-basketball-shooting-dataset [S] |
| **Roboflow Universe basketball/hoop detection sets** | Many community image sets with box labels | Hundreds to ~6,000 images each [S] | Ball/hoop/player boxes | Varies per project: several CC BY 4.0 (e.g., Gagan Bhusal, TesterSpace, LeBronPOSE "YOLO_Valid") [S] | Yes with Roboflow account | Useful to bootstrap a ball detector (section 4). Check each project's license page. |
| **Fitness-AQA** (Parmar et al., ECCV 2022) | Non-basketball: in-the-wild gym videos with expert error labels (back squat, barbell row, overhead press) | Not confirmed | Error types annotated by trainers (seven error types per summary) [S] | Non-commercial; request form [S] | Gated | Not basketball, but the best template for "form error labels + pose" and for how a benchmark is built. https://arxiv.org/abs/2202.14019 |
| **FineDiving / MTL-AQA / UNLV-Dive / AQA-7 / FineGym** | General sports AQA benchmarks (score regression) | MTL-AQA 1,412 samples; FineDiving 3,000 samples/52 classes [S] | Judge scores / procedure labels | Various | Mostly request-based | Use as reference for model design only; domain too different (diving/gym). |

### 1.2 Other sources named in the brief

- **YouTube coaching channels / NBA broadcast footage:** no license for ML redistribution; downloading may violate YouTube ToS. Reasonable for **private research use** to harvest a few dozen clips of good form (pros, coaches' "correct" demos) and of coaches demonstrating common mistakes, but results cannot be redistributed. Treat as **[U]** regarding legal status in Vietnam/your institution; get a decision from your advisor before publishing. Coaching videos typically show *demonstrated* errors, which are exaggerated relative to natural errors.
- **Sports-1M subsets, BasketballAction (Kinetics-style):** Sports-1M is YouTube URL lists (mostly dead links, coarse labels) [U]. I found no verified "BasketballAction" dataset matching the name; the search returned BARD, MultiSubjects and SpaceJam instead.
- **"Wonderful clips of playing basketball" (BDB-style localization DB, Springer 2020):** appeared in search; not opened [S].
- **A 2025 survey on sports pose datasets** lists NBA2K, an OpenPose-based basketball set, NCAA, APIDIS, MPII; none described as having form-quality labels: https://link.springer.com/article/10.1007/s10462-025-11344-1 [S].

### 1.3 Conclusion for datasets

The CORRECT/INCORRECT dataset must be self-recorded (section 5). Use SpaceJam (MIT, directly downloadable) only for (a) checking that the pose extractor behaves on basketball motion and (b) optionally an "is this a shot/dribble/pass" gate. Everything else public is gated, non-commercial, or not video of form.

---

## 2. Action Quality Assessment (AQA) and form-correction prior art

### 2.1 Surveys / benchmarks
- Zhou et al., *A Comprehensive Survey of Action Quality Assessment: Method and Benchmark*: https://arxiv.org/pdf/2412.11149 [S]
- Yin, Parmar et al. 2025, systematic review (195 papers, 26 datasets): https://arxiv.org/pdf/2502.02817 [S]
- Xu et al. 2022, *A Survey of Video-based AQA*: https://arxiv.org/pdf/2204.09271 [S]
- FineDiving (procedure-aware AQA, builds on CoRe contrastive regression): https://arxiv.org/pdf/2204.03646 [S]
- Take-away: mainstream AQA regresses a **score** from video features on datasets of 1-3k videos with judge scores. We have a **classification + error-type** problem with tiny data, which is closer to Fitness-AQA / exercise form assessment than to diving-score regression.

### 2.2 Basketball shooting-form work (small data)
- **Stanford CS231n 2024, "Scoring with Few Shots"**: https://cs231n.stanford.edu/2024/papers/scoring-with-few-shots-applying-few-shot-learning-to-basketball-.pdf [V, I read the PDF text]. 81 clips (own recordings, stationary phone), MoveNet keypoints, label = **make/miss**. Test accuracies: XGBoost 82.4%, gradient boosting 70.6%, MLP 64.7%, logistic regression 58.8%, CNN+LSTM 52.9% (near chance). Authors conclude estimator-based classifiers beat deep models in few-shot. Caveat: test set is tiny (about 17 clips given the reported numbers, my inference), so these numbers are noisy. The "86.3%" figure in that paper's related work belongs to Kuhlman et al. (wearable sensors, SVM, good vs bad form), not to the authors.
- **Kinematics of proficient vs non-proficient shooters** (open access, MDPI): https://pmc.ncbi.nlm.nih.gov/articles/PMC8822900/ [V]. 29 male participants (13 proficient, 16 non-proficient), 1,740 shots. 2-point: elbow angle, elbow height, release angle discriminated (62.1% correct classification); 3-point: hip angle, heel height, elbow angle (81.6%). Useful as evidence for *which features* matter (matches taxonomy E2: elbow angle at set point, elbow height, release angle); also a warning that even lab-grade features give modest separation.
- **PoseShot** (CNN + BiLSTM + transformer on MediaPipe joint angles; free-throw phase recognition, F1 95.8% on 75 videos): https://pmc.ncbi.nlm.nih.gov/articles/PMC13057263/ [V]. Phase detection, not correctness; uses 8 joint angles from MediaPipe's 33 landmarks.
- **Hobby repos (rule-based):** `nguyentrgnhi/basketball-shot-form-analysis` (MediaPipe + YOLO ball, elbow/knee angle thresholds from two pro clips) https://github.com/nguyentrgnhi/basketball-shot-form-analysis ; `AggieSportsAnalytics/ShotFormCorrecter` (shoulder-elbow-wrist angle at release) https://github.com/AggieSportsAnalytics/ShotFormCorrecter ; `chonyy/AI-basketball-analysis` https://github.com/chonyy/AI-basketball-analysis ; `nathsmith-cs/JNKS` (compares to NBA reference form) https://github.com/nathsmith-cs/JNKS . All [S]; no rigorous evaluation seen; license not checked.

### 2.3 Pose-rule vs learned skeleton models
- **Joint angles beat raw-keypoint ST-GCN on small data / subtle differences:** arXiv 2406.17443 *Using joint angles based on international biomechanical standards for human action recognition*: https://arxiv.org/pdf/2406.17443 [S]; the authors report GCNs need large data, and joint-angle inputs with standard models outperformed GCNs on subtle action differences.
- **Isometric pose benchmark** (threshold classifier vs graph networks; notes small-dataset overfitting): https://arxiv.org/abs/2506.11774 [S] (head-to-head numbers not read).
- **Rule pitfalls:** absolute angle thresholds fail across body proportions / camera angles; normalize (angle features are scale-invariant, but 2D projection changes with camera yaw) [S].
- **ST-GCN / MS-AGCN / CTR-GCN / PoseC3D:** all trained on NTU RGB+D-scale data (tens of thousands of clips). PYSKL benchmark (https://arxiv.org/pdf/2205.09443 [S]) gives reference implementations (MMAction2/PYSKL, Apache-2.0 [U]). PoseC3D claims robustness to noisy poses and good cross-dataset generalization (https://arxiv.org/pdf/2104.13586 [S]) but is slower than GCNs; I found **no published evidence of better sample-efficiency for any of them**. On CPU with ~100s of clips, training a PoseC3D/CTR-GCN from scratch is not advisable; fine-tuning from NTU weights is possible but domain-gap risk (NTU is Kinect 3D skeletons in 25-joint format; our poses are 2D COCO/BlazePose).
- **Fitness-AQA** (ECCV 2022): uses pose-derived, domain-knowledge-informed self-supervised representations to detect form errors with little labeled data; F1 varies widely by error type (reported 0.44 for squat knee-inward, 0.82 for overhead-press knee error per search summary) [S]. This tells us per-error-type performance will be uneven.

### 2.4 What worked with small data (evidence synthesis)
1. Hand-crafted pose features + SVM/XGBoost/logistic regression (CS231n, joint-angle papers).
2. Rule thresholds calibrated from "reference-good" clips (hobby repos; no rigorous evaluation, **[U]** on real accuracy).
3. Phase/segment first (e.g., detect set point / release / landing) then measure features at each phase (PoseShot, kinematics literature).
4. Deep end-to-end skeleton nets: not supported by small-data evidence.

---

## 3. CPU-friendly pose estimators

### 3.1 Measured on this PC (2026-11-09)
Machine: AMD Ryzen AI 9 365 w/ Radeon 880M, 20 logical cores, Windows 11, Python 3.12.10, single 640x425 COCO photo with one person, default onnxruntime threading. **Single-image microbenchmarks, not basketball footage; results are indicative only.**

| Pipeline | Per-frame time | Notes |
|---|---|---|
| `mediapipe==0.10.21`, `mp.solutions.pose`, model_complexity 0 (lite) | **10.0 ms** | Video/tracking mode (landmark model reuses previous ROI; detection not re-run each frame, so optimistic for fast motion) |
| same, complexity 1 (full) | 13.1 ms | |
| same, complexity 2 (heavy) | 37.7 ms | |
| `rtmlib` Body, mode `lightweight` (RTMPose-s body7 256x192 + YOLOX detector) | 32.8 ms | model downloads on first run |
| `rtmlib` Body, mode `balanced` (RTMPose-m + YOLOX-m) | 188.7 ms | detector dominates |
| `rtmlib` Body, mode `performance` (RTMPose-x 384x288 + YOLOX-x) | 540.9 ms | |

Interpretation: a 60-frame clip costs about 1-2 s (MediaPipe) to 2-11 s (rtmlib balanced/performance). For offline clip analysis that is acceptable. To speed rtmlib, run the detector only on the first frame or every N frames and reuse the bbox (single-person clips), which would bring RTMPose-m near the vendor figure below. [This optimization is untested.]

### 3.2 Vendor/paper figures (not measured by me)
- RTMPose ONNXRuntime latency on Intel i7-11700, pose model only, 256x192: t 3.20 ms, s 4.48 ms, m 11.06 ms, l 18.85 ms; AP (COCO, Body7/AIC+COCO table) 68.5 / 72.2 / 75.8 / 76.5 [V]: https://github.com/open-mmlab/mmpose/tree/main/projects/rtmpose . Paper: https://arxiv.org/pdf/2303.07399 (RTMPose-m 75.8 AP, 90+ FPS on i7-11700 CPU) [S].
- RTMO (one-stage, rtmlib supports RTMO-s/m/l): https://arxiv.org/pdf/2312.07526 ; claims ORT speed comparable to RTMPose for about 4 people and better accuracy than YOLO-Pose/KAPAO [S].
- MoveNet: fastest in a third-party benchmark (72 FPS) but lower accuracy [S]; Lightning ~7 ms on mobile CPU [S].
- Sport-climbing study: ViTPose best, MediaPipe second, YOLOv8-pose last for the downstream task; MediaPipe ~8 FPS on their hardware [S]: https://arxiv.org/pdf/2505.12854 .
- No controlled benchmark of fast **basketball** motion (shooting, layup, slides with motion blur) found. **Accuracy on fast sports motion is unverified; test on your own 60 fps recordings.** Intuition (unverified): top-down RTMPose with a person detector handles occlusion/self-occlusion and blur better than BlazePose's ROI-tracking, but MediaPipe is the fastest and easiest.

### 3.3 Options compared

| Option | Keypoints | License | pip on Windows py3.12 | Notes |
|---|---|---|---|---|
| **MediaPipe Pose (legacy `mp.solutions.pose`, v0.10.21)** | 33 (incl. heels, toes, finger-tips; also 3D "world" coords) | Apache-2.0 [V metadata of 1.2.2; 0.10.x same family] | `pip install mediapipe==0.10.21` works, **tested** | Single person. Foot points help G/I/A groups (stance, slides). Last version with `mp.solutions`. |
| **MediaPipe 1.x (Tasks API `PoseLandmarker`)** | 33 | Apache-2.0 [V] | `mediapipe 1.2.2` (released 2026-11-03) has a win_amd64 py3 wheel [V], but **no `mp.solutions` module in the wheel [V]**, needs a separate `.task` model download (URLs on https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker [V]); on this PC loading its native DLL failed with **WinError 4551 "An Application Control policy has blocked this file"** [V]. | Avoid 1.x on this machine unless the policy is lifted. Pin `0.10.21`. |
| **RTMPose / RTMO / RTMW via `rtmlib`** | 17 (COCO), 26 (Halpe26 incl. feet), 133 (wholebody) | rtmlib + RTMPose code Apache-2.0 [V]; weights trained on datasets with their own terms (README warns about COCO-WholeBody non-commercial) [V] | `pip install rtmlib` (0.0.16, py>=3.10, deps numpy/onnxruntime/opencv) works, **tested**; models auto-download from openmmlab | Best accuracy/speed trade-off on CPU in published numbers; multi-person; no mmcv needed. Halpe26 gives foot keypoints (use for G3 slides, A8 etc.). |
| **YOLO-pose (ultralytics, YOLOv8/11)** | 17 | **AGPL-3.0** [V from wheel metadata]; commercial license otherwise | `pip install ultralytics` (needs torch; wheels exist for py3.12) [V metadata, not installed] | Weakest accuracy in climbing study [S]; license is a problem for non-open-source use. |
| **MoveNet (TFLite/TF Hub)** | 17 | Apache-2.0 [U] | Needs `tensorflow` (2.21 on PyPI [V index]) or ONNX conversion; no `tflite-runtime` for Windows [U] | Fast, single person, lower accuracy; CS231n used it. |
| ViTPose / DWPose via rtmlib | 17-133 | Apache-2.0 [S] | via rtmlib | Higher accuracy, slower. |

### 3.4 Recommendation
Primary: **`mediapipe==0.10.21` (fast iteration, 33 points incl. feet)** for development and data collection; cross-check with **rtmlib RTMPose (Halpe26)** on a validation set and keep the feature code independent of the keypoint layout (map to a small common joint set: shoulders, elbows, wrists, hips, knees, ankles, heels/toes, nose/ears). Evaluate both on your own clips (pose-detection success rate, jitter) before committing. Use `onnxruntime` (1.31 installed globally) CPU provider.

---

## 4. Ball detection / tracking on CPU

| Option | Feasibility on CPU | License / notes |
|---|---|---|
| **Small YOLO-family detector (YOLOv8n/11n or YOLOX-nano/tiny) exported to ONNX** | Nano-class detectors typically run tens of FPS on a modern CPU at 640 px [U, not measured]; ball is small and blurred during release/dribbling, recall drops. Fine-tune on 300-1000 self-labeled frames. | YOLOv8/11 via `ultralytics`: AGPL-3.0 [V]. **YOLOX / RTMDet (Apache-2.0)** are license-safe alternatives; rtmlib already ships YOLOX person models [V]. |
| **Pretrained basketball weights/datasets** | Roboflow Universe has many ball/hoop sets, e.g. "Basketball Detection" (Gagan Bhusal), TesterSpace, LeBronPOSE (CC BY 4.0 per search) [S]; check each page. | https://universe.roboflow.com/ (see search results in section 1) |
| **TrackNet family (heatmap + frame stacking)** | Designed for tiny fast balls in tennis/badminton; V4 adds frame-differencing motion attention; V5 (arXiv 2512.02789) reports real-time with small FLOP increase [S]. A volleyball "vball-net" (58k params) claims 80 FPS at 1080p on an i5-10400F CPU (single-author blog, **unverified**) [S]: https://habr.com/ru/articles/1035966/ . No basketball TrackNet found. Needs training data (ball position labels on videos); training on CPU is slow. | Research code; licenses not checked. |
| **Classical (colour threshold + Hough circle + background subtraction + Kalman)** | Works in controlled self-recorded setups (fixed camera, orange ball, plain background) at very low cost; fragile with skin/orange clothing, hands occluding ball. | OpenCV (Apache-2.0). |
| **Proxy without ball** | Wrist/hand trajectory as a surrogate: release moment = peak of wrist speed / arm full extension; dribble cycle from wrist vertical oscillation. | Free; covers many Tier-B actions approximately. |

**Feasibility verdict:** a coarse ball detector on CPU is feasible offline (clips are short), but a robust one is a separate sub-project (labeling, fine-tuning, blur). **Defer to phase 2.** Phase 1 uses pose only (Tier P) and wrist-based proxies for release timing.

---

## 5. Recommended minimal-data strategy

### 5.1 Pipeline
1. Video (clip 1-4 s) -> person crop -> **pose keypoints per frame** (MediaPipe 0.10.21; fallback RTMPose Halpe26) -> smooth (One-Euro or Savitzky-Golay), fill gaps.
2. **Normalize:** translate to mid-hip, scale by torso length, optionally rotate so shoulders/hips are aligned to camera plane; use angles (scale-invariant) rather than raw coordinates; mirror left-handed performers so the "shooting arm" is always one side.
3. **Phase detection** (rules): e.g., for E2: dip -> set point -> release -> follow-through using wrist/elbow height and elbow-extension velocity; for G3 slides: step-cycle from ankle separation.
4. **Feature extraction per phase** (matches the Proxy column in the taxonomy): elbow angle at set point, elbow height vs shoulder, release angle, knee flexion at dip, hip vertical oscillation (G3 "nhap nho"), head pitch (D1 looking at ball), stance width ratio, foot-lead side, trunk lean, symmetry, extension timing delays between joints (C1/E2 kinetic chain).
5. **Layer A: rule engine** gives explainable error labels (the "which error" output) with thresholds from "good" clips (e.g., percentile bands per feature, robust to body size).
6. **Layer B: small classifier** (logistic regression, linear/RBF SVM, XGBoost/LightGBM with strong regularization, or kNN/DTW on feature curves) trained on features to output CORRECT / INCORRECT (+ error class), using leave-one-subject-out CV. Rules can be supplied as extra features so the classifier learns when to trust them.
7. Report calibrated confidence; return "cannot assess" when pose confidence/occlusion is poor.

### 5.2 Which taxonomy items first
Follow the MVP list in `01_taxonomy_dong_tac.md`, ordered by feasibility under pose-only:
1. **G3 defensive slide + I1 defensive stance** (Tier P, large body, clear angle features: hip-height oscillation, knee flexion, feet crossing). Easiest to label and measure.
2. **E2 set shot** (Tier P+B but release/elbow/knee/follow-through are pose-measurable; the "lệch chân sai bên", "khuỷu không nâng", "không gập cổ tay" subset works with wrist/finger keypoints; wrist flick is hard at 2D low-res, flag as risky).
3. **D1 dribbling** (head pitch, stance height, free-arm guard; ball position needs Tier B, skip ball position first).
4. **C1 chest pass** (kinetic-chain timing; needs good frame rate).
5. **E4 two-step layup** (travel detection is Tier R and hardest; do last).

### 5.3 Self-recording protocol
- **Camera:** phone on tripod, 1080p, **60 fps** if available (fast motions blur at 30 fps), fixed focal length, hip-to-chest height, full body + 1 m margin in frame. Two views per performance if possible: side (90 deg) and front-oblique (45 deg); camera view is a nuisance factor, so include several fixed angles rather than one, or train per-view.
- **Environment:** even lighting, plain background, contrasting clothing (not same colour as wall), no mirrors.
- **Subjects:** at least **8-10 different people** (varying height/sex/handedness) for the MVP; split train/validation/test **by person**, never by clip, otherwise accuracy is badly inflated.
- **Labels:** for each action define the error list from the taxonomy (operationalized Proxy column). Record **staged errors on purpose** (cue: "do the wrong version: elbow flared / stand tall / look at ball") plus **natural** attempts from beginners, because staged errors are exaggerated. Log label via a recording script/filename (e.g., `E2_subjectXX_viewYY_ERRcode_take03.mp4`). Have a coach (or the textbook criteria with a second rater) review a random 20% to estimate label agreement; report Cohen's kappa.
- **Clip count (guidance, derived from small-data practice, not a verified rule):**
  - Rule calibration only: 15-30 "correct" clips per action from 3-5 people.
  - Classifier, per action: **>= 40-60 clips per class** (CORRECT and each major error) from >= 8 people is a realistic minimum for logistic regression/SVM/boosting on ~10-30 features; with fewer than ~20 clips per error class, report that error only through the rule layer, not the classifier. Merge rare errors into "other error".
  - Total for MVP of 5-6 actions: roughly 6 x (50 correct + 3 errors x 40) = ~1,000 clips; at about 10 s per take this is a few long recording sessions.
- **Augmentation (on keypoints/features, cheap on CPU):** left-right mirroring (swap L/R joints, handedness-aware), small random rotation (+-10-15 deg) and scale (+-10%), Gaussian keypoint jitter (about 1-2% of torso length), random frame-drop/temporal speed 0.8-1.2x, random crop/shift before pose extraction, brightness/contrast/blur on video for robustness. Do **not** use augmentations that change the label (e.g., large view rotation for views-dependent angles; mirroring a "wrong foot forward" error). Synthetic error generation by perturbing joint angles is possible but risky (unverified benefit).
- **Public data to supplement:** SpaceJam/MultiSubjects clips for "good-ish" generic action examples and to stress-test pose extraction; YouTube coaching clips as extra "correct" references for private use.

### 5.4 Evaluation
Leave-one-subject-out CV; per-error precision/recall/F1 (not just accuracy; classes imbalanced); confusion matrix; compare rule-only vs classifier vs rule+classifier; always include a "majority-class" baseline. With a test set of < 30 clips, report confidence intervals; the CS231n results show how large the variance is.

---

## 6. Ranked recommendation

1. **(Recommended) Pose (MediaPipe 0.10.21, RTMPose cross-check) -> angle/timing features -> rule layer + tiny classifier (LogReg/SVM/XGBoost), self-recorded data, MVP = G3, I1, E2, D1, C1; E4 later.** Lowest compute, explainable per-error output (matches "which error" requirement), best match to small-data evidence.
2. Same as 1, but add **wrist-based proxy timing** and later a **fine-tuned small ball detector (YOLOX/RTMDet or classical)** for Tier-B items (dribble ball position, pass bounce point, release vs. foot lift).
3. **Fine-tune a pretrained skeleton model (CTR-GCN/PoseC3D via PYSKL) on your own data after you have >= several hundred clips per action.** Only worth it if feature+classifier plateaus; CPU training slow; no evidence of small-data advantage.
4. **Video foundation-model embeddings (VideoMAE/TimeSformer) + linear head:** likely to overfit background/person identity with ~100s of clips and slow on CPU; not recommended (no evidence collected).
5. **Train on public datasets (SpaceJam, BASKET):** they lack form labels; BASKET is 1.8 TB gated. Not recommended.

## 7. Risks

- **Label validity (biggest risk):** textbook errors like "không nhịp nhàng / không thả lỏng" are vague; operationalized thresholds may not match what coaches judge. Staged errors may not transfer to natural errors. Mitigate with coach review and kappa.
- **Tiny datasets:** high variance, subject leakage, overfitting; reported accuracies from papers (e.g., 82.4%) came from ~17 test clips (my estimate from the table).
- **2D projection and camera angle:** joint angles change with camera yaw; require a fixed capture protocol or train per view; depth ambiguity of arm angles.
- **Pose failure on fast motion/blur/occlusion** (shooting arm, layup): not benchmarked for basketball; need 60 fps and own test; wrist/finger-level cues (wrist snap, finger roll) are likely too fine for 2D body pose.
- **Tier R/B errors** (travelling, ball release timing, bounce point) need ball + rules; high false-positive risk; keep out of MVP.
- **Environment:** `mediapipe 1.x` DLL blocked by Windows Application Control policy on this PC (WinError 4551); pin `mediapipe==0.10.21` (legacy API, no longer updated) and keep a RTMPose fallback; also check whether the policy affects future `onnxruntime` upgrades (current `onnxruntime 1.31` worked).
- **Licenses:** `ultralytics` AGPL-3.0; BASKET and Fitness-AQA research/non-commercial only; MultiSubjects CC-BY-NC; RTMPose weights trained on datasets with non-commercial terms (check before commercial deployment); YouTube footage cannot be redistributed.
- **Multi-person items (I5/I6 marking assignment) and 2-person drills (H group cướp/phá bóng)** are out of scope for a single-person pose pipeline.

## 8. Items I could not verify

- Exact SpaceJam class list and per-class counts (README shows histogram as image only; my class list is from memory).
- Basketball-51 download location; BARD dataset file hosting and license; BASKET dataset license (access form says research only).
- Fitness-AQA size, error taxonomy details and license text (only secondary summaries).
- Quantitative head-to-head ST-GCN vs joint-angle rules (only via search summaries of arXiv 2406.17443 and 2506.11774).
- Basketball-specific accuracy of any pose estimator on fast motion; CPU speed of nano YOLO/TrackNet for ball on this machine.
- PYSKL / ST-GCN / CTR-GCN / PoseC3D repository licenses.
- Legal status of using YouTube coaching videos.

## 9. Key URLs

- SpaceJam: https://github.com/simonefrancia/SpaceJam
- BASKET: https://github.com/yulupan00/BASKET ; https://arxiv.org/abs/2503.20781
- MultiSubjects: https://huggingface.co/datasets/Henu-Software/Henu-MultiSubjects
- BARD: https://bodai.unibs.it/?p=1198
- PoseShot: https://pmc.ncbi.nlm.nih.gov/articles/PMC13057263/
- CS231n few-shot basketball: https://cs231n.stanford.edu/2024/papers/scoring-with-few-shots-applying-few-shot-learning-to-basketball-.pdf
- Proficient vs non-proficient shooters: https://pmc.ncbi.nlm.nih.gov/articles/PMC8822900/
- Fitness-AQA: https://arxiv.org/abs/2202.14019
- AQA surveys: https://arxiv.org/pdf/2412.11149 ; https://arxiv.org/pdf/2502.02817 ; https://arxiv.org/pdf/2204.09271
- Joint-angle vs GCN: https://arxiv.org/pdf/2406.17443 ; isometric benchmark https://arxiv.org/abs/2506.11774
- PYSKL: https://arxiv.org/pdf/2205.09443 ; PoseC3D: https://arxiv.org/pdf/2104.13586
- RTMPose: https://arxiv.org/pdf/2303.07399 ; MMPose RTMPose project: https://github.com/open-mmlab/mmpose/tree/main/projects/rtmpose ; RTMO: https://arxiv.org/pdf/2312.07526 ; rtmlib: https://github.com/Tau-J/rtmlib
- MediaPipe Pose Landmarker: https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker ; PyPI: https://pypi.org/project/mediapipe/
- TrackNetV5: https://arxiv.org/abs/2512.02789 ; vball-net blog: https://habr.com/ru/articles/1035966/
- Sports pose survey: https://link.springer.com/article/10.1007/s10462-025-11344-1
