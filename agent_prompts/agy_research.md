You are a research agent. Project: a model that takes a short video clip of a basketball skill and outputs CORRECT / INCORRECT (plus which error). Read D:\NITS\docs\01_taxonomy_dong_tac.md (taxonomy of ~50 actions in 9 groups, with correct criteria and error labels, Tier P/B/R/X).
Constraints: Windows 11, CPU only (no GPU), Python 3.12.

Research with web search and write findings to D:\NITS\docs\02_research.md (do NOT edit other files). Cover, with URLs and licenses:
1. Public datasets usable for basketball skill/action quality: video of shooting form, dribbling, passing, defensive slides, layups; any with correct/incorrect or quality labels (e.g. SpaceJam, Basketball-51, NBA/shot datasets, FineGym-style AQA, Sports-1M subsets, BasketballAction, Kaggle shooting-form sets, YouTube coaching channels). State size, labels, license, whether downloadable.
2. Action Quality Assessment / form-correction prior art (papers + repos): pose-based rule/angle approaches vs learned (ST-GCN, CTR-GCN, MS-AGCN, PoseC3D, transformers). What worked with small data.
3. CPU-friendly pose estimators (MediaPipe Pose, RTMPose/RTMO via onnxruntime, YOLO-pose, MoveNet): speed on CPU, accuracy on fast sports motion, licenses, pip availability on Windows py3.12.
4. Ball detection/tracking options on CPU (YOLO variants, TrackNet-like, classical) and whether feasible.
5. A recommended minimal-data strategy: rule-based biomechanical checks on pose features + small learned classifier, how to build labeled data (self-recording protocol, number of clips per class, augmentation).
End with a ranked recommendation and risks. Be concrete and cite sources; flag anything you could not verify.
