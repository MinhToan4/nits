# Ball sensor: kết quả và giới hạn

Review ý tưởng/licence: [16_repo_review.md](16_repo_review.md).
Train model tốt hơn: [17_ball_training.md](17_ball_training.md).
Ngày đánh giá: 2026-11-30, CPU/offline, không execute code hoặc load weights ngoài.

## Phần đã giao

* `src/ball_track.py`: adapters hai cache numeric NPZ (`allow_pickle=False`),
  YOLOX score obj*ball-class và class argmax (không lấy player), undo đúng top-left
  letterbox /scale; fuse nearby candidates không double-count anchors một detector.
  Confidence không được giả định independent và không boost thành probability.
* Association vận tốc không đổi với update vận tốc exponential (alpha-beta
  equivalent), gates speed/residual theo projected torso/second, size/shape,
  ambiguity -> lost; wrist là prior mềm, không bắt bóng bay phải ở gần tay.
  Weak distant candidates không tự khởi tạo khi thiếu temporal/wrist/agreement
  support. Size lineage ngăn chuyển từ bóng lớn foreground sang bóng nhỏ background.
* Static clutter: gom vị trí cố định theo radius, đếm **distinct frames**, yêu
  cầu người chơi di chuyển, bảo vệ bóng gần cổ tay. Không áp dụng cho camera
  di chuyển; bóng đứng yên không thể tự phân biệt với biển tường nếu thiếu context.
* Chỉ nội suy linear gap ngắn có hai detection endpoints cùng segment, không
  lấp ambiguity, không extrapolate. `detected/interpolated/lost`, confidence mỗi
  frame; lost có NaN xy/zero confidence. Pose cổ tay/torso Savitzky-Golay theo
  từng run có support, không smooth xuyên NaN. Ball detections giữ nguyên vị trí
  đo để không dời extrema ở cú nảy; nội suy không xác nhận event.
* `src/shot_events.py`: held **proximity** intervals theo từng tay, sustained
  ball–wrist departure + uncertainty interval, observed ball apex. Không gọi
  proximity là contact. Nhiều tay/departures -> unknown nếu thiếu hand/segment.
  Shot departure phải có upward flight; `kind='departure'` dùng cho pass/dribble.
* Optional **rim-opening** box: local linear regression x(t),y(t), descending
  crossing bracketed bởi detections, residual gate, image-plane entry angle.
  Không singular ở đường thẳng đứng. MAKE/MISS chỉ là **projection proxy**;
  `physical_make` luôn unknown vì một view 2D không chứng minh xuyên vành 3D.
  Không tái dùng rebound buffer của avishah3. Box cả backboard/net không hợp lệ
  về ngữ nghĩa; cần annotate/convert rim opening trước khi gọi API.

API:

```python
from src.ball_track import load_candidates, track_ball
from src.shot_events import detect_shot_events
from src.rules.registry import judge_action

candidates = load_candidates(top_path, coco_path, n_frames=len(kp17))
ball = track_ball(candidates, {'kp17': kp17, 'conf17': conf17}, fps)
events = detect_shot_events(ball, {'kp17': kp17, 'conf17': conf17}, fps,
                            shooting_hand='right')
result = judge_action('E3', kp17, conf17, fps, extras={
    'ball': ball, 'ball_events': events,
    'feet': feet, 'feet_conf': feet_conf,
    'shooting_hand': 'right',
    'ball_context': {'camera_upright': True, 'subject_ball_verified': True},
})
```

`candidates_per_frame` = list T, mỗi phần tử list dict `xy:[x,y], conf:score,
source:str, box:optional xyxy`. Array hoặc dict pose/conf được chấp nhận. Không
có torso thì fallback median ball diameter/0.22 để ước scale, được ghi rõ là
**assumption**, không dùng fallback đó để chấm kỹ thuật. Không cả torso/box -> lost.
`meta.identity_verified=False`: tracker không xác minh danh tính bằng confidence.
Khi dùng rules, context identity chỉ đặt true nếu thực sự đã xác minh người/bóng.

## Rules và traceability

`event_checks.enrich` chuyển feet + `extras['ball']` vào adapter mới
`rules/ball_checks.py` trước `apply_verdict`. Không sửa policy hoặc thresholds
cũ. E4 thêm `ball_path` vào fixed core denominator; E1/E2/E3 thêm các thành phần
ball ascent/lift có manifest riêng, luôn tier B. Không promote B thành P để làm
audit đẹp. `extras['ball_events']` được recompute từ track/pose cùng frame để tránh
stale cache; không tin một release_frame không khớp numeric input.

| Audit item / clause | Kết quả thực hiện | Phần vẫn UNKNOWN |
|---|---|---|
| E3a contradiction, dòng 496; timing 488/493 | Dùng ball departure interval + independently supported foot-defined body apex; chỉ fail LATE, không abs(lag). Release/body-apex uncertainty straddle tolerance -> unknown | Finger contact, secure hold, sparse release; ball apex không thay body apex |
| E2 path / ball_set 453–454 | `ball_lift`: thành phần độ cao chest -> head trên segment đã xác minh; citations [453,454] | `ball_set` đầy đủ vẫn unknown: grip, tay đỡ, khoảng trán 5cm, vị trí ngang theo tay |
| E3 path 487–488 | `ball_lift`: waist -> head, starting band KHÁC E2 | Grip/guide-hand timing/force không có |
| E1 path 435–436 | `ball_ascent`: thành phần nâng bóng lên so với vai; không bắt E1 lên trên đầu | Small arc shape/full chest grip/flight angle không được giả vờ đã đo |
| C1/C2/C4/C6/C8 preparation ball 227/244/280/302/339 | Conditional `preparation_ball`: different upper-abdomen/waist/chest bands, known profile/forward direction và actual ball detections | Không có preparation segment hoặc frontal/depth ambiguity -> unknown; không chấm từ wrist |
| E4 ball_path 511 | Waist -> shoulder projected path, actual ball + wrist association trên labelled interval; không dùng đường cổ tay thay bóng | Gather/contact/force/foot-step count không tự suy ra từ proximity |
| C2 bounce location 245/257 | Giữ explicit unknown; nhận đúng 2/3 FROM PASSER và defender-dependent alternative | Chưa implement ratio từ uncalibrated 2D; cần verified bounce, receiver, ground plane, defender context |
| D1 ball_position 377/389, bounce height 376 | Nối ball extras + diagnostics độ cao detected ball so hông; cập nhật precise unknown reason | Không coi detected max là bounce apex; chưa đủ full cycles/variant/body court bearing. Không kết luận central image-x = in front in depth |

Audit E3a cũ nói `abs(lag)`; baseline phiên này đã bỏ lỗi đó khỏi pose-only
verdict. Vì thế **không nhận công sửa lại baseline**: đóng góp mới là đo conditional
timing từ ball, giữ đúng late-only direction. Các UNKNOWN/MISSING trên vẫn được
liệt kê, không tuyên bố đã xử lý toàn bộ 289 items hay đạt >=90%.

Giáo trình có điểm cần diễn giải: dòng 245 mở đầu “ở 1/3 khoảng cách giữa người
bắt và người chuyền” nhưng ngoặc giải thích rõ “2/3 khoảng cách tới người chuyền,
1/3 ... người bắt”, sau đó cho phép điểm cạnh chân defender xa. Chưa gán một
threshold bất biến cho cả ba tình huống. Dòng 377 yêu cầu trước **và bên cạnh
chân** còn 389 nói không ở **trước mặt người**; có thể là hai mốc khác nhau, không
coi đây chắc chắn là mâu thuẫn. Fadeaway allowed ở dòng 503 không bị phạt.

### Evidence context cần có

* `ball_context.camera_upright=True`: independently verified fixed upright view.
* `subject_ball_verified=True`: xác minh ball thuộc actor này, đặc biệt footage
  nhiều bóng. Không được tự đặt chỉ vì detector confidence cao.
* Passing: `preparation_interval:[start,end)` đã segment, `view:'profile'`,
  `forward_sign:1|-1`; còn có profile shoulder-width gate và scale consistency.
* E1/E2/E3/E4 lift/path: `path_interval:[start,end)` được gán theo pha thật, không
  tự chọn endpoints thuận lợi. Toàn interval phải actual detections, pose support,
  ổn định scale, ball cạnh cổ tay cùng actor. Không có context -> unknown.
* E3 timing: cần feet + supported jump_apex; departure uncertainty interval phải
  nằm trong flight, tolerance late được áp dụng bảo thủ lên toàn lag interval.

CLI đọc NPZ có sẵn, không load ball model:

```powershell
.\.venv\Scripts\python -m src.ball_track --evaluate
.\.venv\Scripts\python -m src.judge_video data\pose2\subjects\plos_s009.ogv.npz --action E3 --ball-track data\pose2\ball_overlays\plos_s009.ogv.track.npz --shooting-hand right
```

Optional `--ball-context <JSON file>` theo fields trên, `--hoop-box x1 y1 x2 y2`
chỉ cho rim opening. Không context thì có diagnostics, không tự đánh dấu verified.
Khác frame count/FPS -> ValueError, không silent resampling. D1 segment input
được crop đồng bộ; diagnostic events trong segment ghi `meta.frame_origin`.

## Validation và UNKNOWN còn lại

Đã đọc contact sheets 8 frame mẫu cho mỗi clip độc lập (23 cache, gồm 5 alias
PLOS, tức 18 video độc lập). Không annotate mọi frame; không tính FP rate/accuracy.
Màu: candidate YOLOX cyan, COCO magenta; selected detected green, interpolated
yellow, wrists white. Tệp JPG và numeric tracks nằm ở `data/pose2/ball_overlays/`.

* s001 bỏ sót rất nhiều preparation/release; s006/s008 cũng thưa. s003 giữ được
  nhiều bóng lúc layup; s002/s007 giữ vài điểm hook flight nhưng vẫn thiếu event.
* s004/s005 một số bóng ở rim bị che/cắt, không suy make/miss.
* mart570 low_left: bóng foreground rất lớn, torso bị cắt/đổi perspective;
  conservative size gate bỏ nhiều detection đúng. Không nới gate để tăng coverage.
* low_right: phát hiện nhảy sang bóng nhỏ người phía sau ở frame 38/57; sau size
  lineage gate, ảnh mẫu đã bám lại bóng foreground. Không khẳng định hết ID switches.
* crossover tương đối nhiều support nhưng còn missing lúc chuyển động nhanh.
  high/protect còn yếu; high camera pan/actor nhỏ, protect ball occluded.
* bball_youth D1: actor selector đang bám áo hồng, trong khi action ball chủ yếu
  ở người áo đen; vài marker đúng một quả bóng nhưng **sai actor**. E2 youth crowd
  và camera chuyển cũng không đáng tin. Identity context bắt buộc, không chấm.
* G3 có **hai bóng/hai người**; track samples đi theo bóng người phải nhưng
  không có identity annotation. Không coi raw coverage 100% là thành công.
* marianna_tolo có crowd/blur, detection thưa quanh release; không suy timing.
* Static rejection không loại candidate nào ở 23 real caches với preset này;
  tính năng wall-sign rejection **chỉ được xác nhận synthetic**, không claim đã
  sửa wall-sign thực tế. Không chạy camera compensation/multi-ball identity model.

Trên cả 23 caches, event detector mặc định **không xác nhận được release duy
nhất** với các preset này: thiếu actual detections liên tiếp quanh departure.
Held proximity intervals có ở nhiều clips. Không nới thresholds để tạo release.
Không có hoop-opening annotations nên make/miss/entry-angle trên real clips
**chưa validate**; chỉ synthetic. Không có real E1/passing clips tương ứng: các
ball technique checks E1/C* **validated on synthetic only**. E2/E3/E4 sensitivity
cũng chủ yếu synthetic; real clips chỉ sanity/no-new-ball-failure, không accuracy.

UNKNOWN theo tier: B = sparse ball, identity, spin, secure hold, full cycles,
floor contact/receiver; H = grip/finger roll/gaze/wrist tension; R = court depth,
defender, force/weight, verified gather/contact. P còn chịu foreshortening,
NaN/confidence, foot/torso/camera support. DUNG vẫn chỉ no evaluable core failed,
policy `apply_verdict` giữ nguyên; coverage_P và coverage_all vẫn báo riêng.

Training preflight: 16 offline tests; pseudolabel dry-run 32 proposals trước
deduplicate aliases, chưa ghi ảnh/labels. Không train, chưa có mAP/model mới.
Full suite chạy sau mỗi stage: baseline/review 636 passed + 2 skipped; tracker
651 + 2; training 667 + 2; events 679 + 2. Kết quả final ở cuối tài liệu.

Một test scratch directory `tests/ball_track_4gsrsz2g` tạo bằng TemporaryDirectory
bị Windows managed sandbox từ chối access; automatic approval review chặn cleanup.
Test đã chuyển BytesIO; conftest chỉ ignore đúng thư mục rỗng này. Không thay
Windows App Control, không bỏ qua test source.

## Coverage per clip và toàn bộ thresholds

Bảng dưới được sinh từ `coverage.json` sau lần chạy final tracker. Raw detector
coverage tại cùng score >=0.10, YOLOX còn yêu cầu class argmax là ball; không
thể so trực tiếp với “28–44%” từ một cutoff/protocol khác. Union là trước lọc;
after detected/support có thể giảm do loại FP/ambiguity/shape/motion. Không coi
coverage tăng là accuracy tăng. Aliases không phải independent experiments.

Tất cả số trong các YAML mới đều **heuristic - needs calibration**. Không có
textbook numerical threshold mới: đặc biệt không convert 5cm hoặc 2/3 thành
pixel/torso bằng một giả định ẩn. Tables bên dưới liệt kê từng giá trị đã chọn.

| Clip cache | Frames | YOLOX before % | COCO before % | Union before % | After detected % | After detected+interpolated % |
|---|---:|---:|---:|---:|---:|---:|
| clips_D1_bball_youth_dribble_01.ogv | 207 | 15.0 | 11.6 | 20.8 | 19.3 | 19.8 |
| clips_D1_mart570_dribble_crossover.mp4 | 145 | 97.9 | 94.5 | 100.0 | 77.2 | 77.9 |
| clips_D1_mart570_dribble_high.mp4 | 145 | 9.7 | 31.7 | 32.4 | 15.2 | 15.9 |
| clips_D1_mart570_dribble_low_left.mp4 | 110 | 36.4 | 88.2 | 88.2 | 45.5 | 45.5 |
| clips_D1_mart570_dribble_low_right.mp4 | 135 | 46.7 | 94.1 | 94.8 | 80.0 | 83.0 |
| clips_D1_mart570_dribble_protect.mp4 | 110 | 1.8 | 19.1 | 19.1 | 19.1 | 20.9 |
| clips_E2_bball_youth_shot_05.ogv | 210 | 6.2 | 0.5 | 6.2 | 2.9 | 2.9 |
| clips_E2_marianna_tolo_freethrow.ogv | 134 | 0.7 | 54.5 | 54.5 | 39.6 | 42.5 |
| clips_E2_plos_pone_s001_set_shot.ogv | 116 | 7.8 | 17.2 | 24.1 | 14.7 | 16.4 |
| clips_E3_plos_pone_s009_jump_shot.ogv | 133 | 36.1 | 54.9 | 66.2 | 57.9 | 63.2 |
| clips_E4_plos_pone_s003_layup_1leg.ogv | 116 | 31.0 | 56.0 | 63.8 | 59.5 | 62.1 |
| clips_E4_plos_pone_s006_layup_2leg.ogv | 100 | 25.0 | 23.0 | 34.0 | 33.0 | 35.0 |
| clips_E4_plos_pone_s008_layup_run.ogv | 106 | 17.9 | 28.3 | 32.1 | 22.6 | 23.6 |
| clips_G3_bball_youth_defense_footwork_06.ogv | 200 | 100.0 | 53.5 | 100.0 | 40.0 | 52.5 |
| plos_s001.ogv | 116 | 7.8 | 17.2 | 24.1 | 14.7 | 16.4 |
| plos_s002.ogv | 120 | 23.3 | 39.2 | 43.3 | 35.8 | 39.2 |
| plos_s003.ogv | 116 | 31.0 | 56.0 | 63.8 | 59.5 | 62.1 |
| plos_s004.ogv | 80 | 43.8 | 48.8 | 63.7 | 48.8 | 48.8 |
| plos_s005.ogv | 76 | 50.0 | 40.8 | 61.8 | 52.6 | 53.9 |
| plos_s006.ogv | 100 | 25.0 | 23.0 | 34.0 | 33.0 | 35.0 |
| plos_s007.ogv | 101 | 29.7 | 43.6 | 46.5 | 42.6 | 44.6 |
| plos_s008.ogv | 106 | 17.9 | 28.3 | 32.1 | 22.6 | 23.6 |
| plos_s009.ogv | 133 | 36.1 | 54.9 | 66.2 | 57.9 | 63.2 |
| **Weighted across caches (aliases included)** | 2915 | 31.3 | 41.7 | 50.8 | 37.6 | 40.2 |

Raw union: 50.8%; accepted detected+interpolated: 40.2%. COCO raw: 41.7%. Fusion does NOT demonstrate a net coverage or accuracy gain over COCO alone after conservative filtering. Ground truth is absent.


### ball_thresholds.yaml (ALL sources: heuristic - needs calibration)

| Setting | Value | Unit |
|---|---:|---|
| min_conf | 0.1 | detector score |
| acquire_conf | 0.35 | score to initialise without wrist or cross-detector support |
| pose_conf | 0.3 | pose score |
| min_torso | 5.0 | px |
| diameter_torso | 0.22 | ball diameter per torso |
| min_size | 0.025 | torso lengths |
| max_size | 0.85 | torso lengths |
| max_aspect | 3.0 | aspect ratio |
| max_size_change | 2.5 | diameter ratio across observations (except near wrist) |
| fuse_radius | 0.18 | torso lengths |
| max_speed | 40.0 | torso lengths per second |
| prediction_radius | 0.55 | torso lengths |
| acceleration | 100.0 | torso lengths per second squared |
| velocity_alpha | 0.65 | blend fraction |
| max_gap | 0.1 | seconds of missing observations |
| reset_gap | 0.3 | seconds |
| interpolation_conf | 0.65 | endpoint confidence multiplier |
| wrist_radius | 0.65 | torso lengths |
| wrist_weight | 0.25 | association score bonus |
| prediction_weight | 0.5 | association score penalty |
| agreement_weight | 0.15 | association score bonus |
| ambiguity_margin | 0.06 | association score |
| static_radius | 0.12 | torso lengths |
| static_fraction | 0.45 | distinct frame fraction |
| static_seconds | 0.6 | seconds of repeated observations |
| static_wrist_fraction | 0.2 | cluster frames near a wrist |
| subject_excursion | 0.8 | torso lengths |
| smooth_frames | 5 | frames |
| smooth_order | 2 | polynomial degree |
| percentile_low | 10 | percentile |
| percentile_high | 90 | percentile |
| overlay_samples | 8 | frames per contact sheet |
| overlay_width | 480 | px |
| fallback_fps | 30 | frames per second |

### shot_events_thresholds.yaml (ALL sources: heuristic - needs calibration)

| Setting | Value | Unit |
|---|---:|---|
| event_conf | 0.25 | detector score |
| held_distance | 0.45 | torso lengths from wrist (NOT contact) |
| held_seconds | 0.1 | seconds |
| release_distance | 0.7 | torso lengths from wrist |
| release_window | 0.1 | seconds sustained separation |
| transition_window | 0.2 | seconds from held to detached |
| release_growth | 0.15 | torso lengths over separation window |
| distance_jitter | 0.025 | torso lengths per frame |
| shot_ascent | 0.1 | torso lengths after departure |
| apex_window | 0.1 | minimum seconds of observed flight each side of ball apex |
| apex_prominence | 0.15 | torso lengths of ascent and descent |
| rim_fit_seconds | 0.08 | seconds each side of crossing |
| rim_residual | 0.1 | rim width |
| rim_edge_margin | 0.1 | rim width |

### ball_rules_thresholds.yaml (ALL sources: heuristic - needs calibration)

| Setting | Value | Unit |
|---|---:|---|
| late_release | 0.17 | seconds AFTER body apex only |
| body_apex_uncertainty | 0.05 | seconds each side of hip apex |
| preparation_seconds | 0.1 | seconds of measured preparation |
| chest_low | 0.0 | shoulder-to-hip torso fraction |
| chest_high | 0.55 | shoulder-to-hip torso fraction |
| abdomen_low | 0.45 | shoulder-to-hip torso fraction |
| abdomen_high | 0.9 | shoulder-to-hip torso fraction |
| waist_low | 0.75 | shoulder-to-hip torso fraction |
| waist_high | 1.25 | shoulder-to-hip torso fraction |
| front_margin | 0.1 | torso lengths behind torso tolerated in known profile |
| profile_width | 0.45 | projected shoulder width per torso |
| max_torso_ratio | 1.5 | max/min projected torso length over measurement |
| path_seconds | 0.3 | seconds of independently segmented ball path |
| path_endpoint_tolerance | 0.35 | torso lengths from waist/shoulder |
| path_min_rise | 0.4 | torso lengths |
| head_margin | 0.15 | torso lengths below visible nose tolerated |
| chest_shot_ascent | 0.1 | torso lengths of ball ascent relative to shoulders |

### ball_training_thresholds.yaml (ALL sources: heuristic - needs calibration)

| Setting | Value | Unit |
|---|---:|---|
| imgsz | 960 | px |
| baseline_imgsz | 1280 | px (existing COCO cache protocol) |
| epochs | 100 | epochs |
| batch | 8 | images per batch |
| patience | 25 | epochs |
| workers | 2 | workers |
| seed | 17 | RNG seed |
| mosaic | 1.0 | probability |
| close_mosaic | 10 | final epochs |
| scale | 0.5 | scale augmentation magnitude |
| hsv_h | 0.015 | hue augmentation magnitude |
| hsv_s | 0.5 | saturation augmentation magnitude |
| hsv_v | 0.4 | brightness augmentation magnitude |
| translate | 0.1 | image fraction |
| fliplr | 0.5 | probability |
| degrees | 5.0 | degrees augmentation |
| mixup | 0.0 | probability (small ball dilution avoided) |
| eval_conf | 0.1 | score (same raw-coverage cutoff as ball tracker) |
| map_conf | 0.001 | score for mAP PR sweep |
| iou | 0.7 | NMS IoU |
| onnx_opset | 17 | ONNX opset |
| base64_max_bytes | 2000000 | bytes |
| base64_line | 4000 | characters |
| pseudo_conf | 0.5 | minimum score for EACH detector |
| pseudo_iou | 0.5 | detector box agreement IoU |
| pseudo_wrist | 0.65 | torso lengths |
| pseudo_stride | 5 | frames between saved samples |
| pseudo_quality | 95 | JPEG quality |

## Final verification and fidelity

Full suite: **699 passed, 2 skipped**, including the offline CLI UTF-8 JSON test.
The two skips already existed at baseline. New tests: ball tracking 16, training
preflight/pseudolabel 16, shot events 12, ball rules/CLI 19. Citation guard passes.

Tracked-subject poses (NOT the original *_pose.npz files), with feet+ball and
verified camera/actor context for PLOS, but WITHOUT invented path intervals:

| Clip/action | Before ball | After ball | New ball errors | coverage_all after |
|---|---|---|---:|---:|
| s001 / E2 | KHONG_DU_DU_LIEU | KHONG_DU_DU_LIEU | 0 | 0.000 |
| s003 / E4 | KHONG_DU_DU_LIEU | KHONG_DU_DU_LIEU | 0 | 0.000 |
| s006 / E4 | KHONG_DU_DU_LIEU | KHONG_DU_DU_LIEU | 0 | 0.067 |
| s008 / E4 | KHONG_DU_DU_LIEU | KHONG_DU_DU_LIEU | 0 | 0.067 |
| s009 / E3 | DUNG | DUNG | 0 | 0.133 |

No correct-form exemplar acquired a new SAI from ball checks. Sparse detections
prevented evaluation: this is abstention sanity, NOT real technique validation.
The original PLOS poses have different coverage; no improvement is claimed by
switching pose sources. All 23 final caches still have UNKNOWN unique release;
see data/pose2/ball_overlays/events_report.json for per-clip reasons.

**Before**: `python tools/tier_audit.py docs/12_traceability_v2.csv`

```text
downgrades: {'key not declared for action -> UNKNOWN_R': 15, 'tier B -> UNKNOWN_B': 43, 'tier R -> UNKNOWN_R': 82, 'tier H -> UNKNOWN_H': 1}
corrected status: {'PROXY': 195, 'UNKNOWN_B': 123, 'UNKNOWN_H': 60, 'UNKNOWN_R': 200, 'NOT_IN_TEXTBOOK': 1}
observable=576 faithful-after-tier-correction=195 FIDELITY=33.9%
by group: {'A': '41/73', 'B': '4/27', 'C': '20/111', 'D': '6/25', 'E': '50/192', 'F': '0/27', 'G': '39/52', 'H': '8/32', 'I': '27/37'}
```

**After**: `python tools/tier_audit.py docs/12_traceability_v2.csv docs/12_traceability_v2_after_ball.csv`

```text
downgrades: {'key not declared for action -> UNKNOWN_R': 15, 'tier B -> UNKNOWN_B': 43, 'tier R -> UNKNOWN_R': 82, 'tier H -> UNKNOWN_H': 1}
corrected status: {'PROXY': 195, 'UNKNOWN_B': 123, 'UNKNOWN_H': 60, 'UNKNOWN_R': 200, 'NOT_IN_TEXTBOOK': 1}
observable=576 faithful-after-tier-correction=195 FIDELITY=33.9%
by group: {'A': '41/73', 'B': '4/27', 'C': '20/111', 'D': '6/25', 'E': '50/192', 'F': '0/27', 'G': '39/52', 'H': '8/32', 'I': '27/37'}
```

**Delta 0.0 percentage points; 90% target NOT achieved.** This mechanical audit
calls all-NaN pose WITHOUT sensor extras and retains B/R/H prerequisite tiers.
It does not measure conditional sensor coverage, recall or technique accuracy.
Original CSV, audit tool, verdict policy and old thresholds were not changed.
A better detector, manual labels and valid context remain necessary; a future
sensor-aware audit must keep its metric distinct from this pose-only baseline.

Stage 5 remains PARTIAL: C2 bounce ratio, D1 full-cycle bounce height/front-vs-side
depth, E1 full small arc, E2/E3 grip/5cm/guide-hand and layup gather/contact-based
step checks remain UNKNOWN. GPU training/export and own-frame mAP have NOT run.
No accuracy is claimed at any stage.


# Ball2 revision - 2026-11-30 (current results)

This section supersedes earlier coverage/event results above. All results are
ball-location measurements or abstention checks, **not technique accuracy**.
The requested detected-only false-alarm ceiling and 90% fidelity bar were NOT
met. The previous model's scores are preserved; no relabelling or hold-out
retuning was performed. The referee, verdict policy, judge.py and thresholds.yaml
were not edited.

## Implementation and reproducibility

`load_candidates(top_path, coco_path, n_frames, own_path=None)` preserves the
original positional arguments. Own/COCO caches must contain numeric arrays only;
object arrays, strings, malformed boxes, non-finite/out-of-range scores and
misaligned frame counts fail explicitly. Missing optional files produce no
candidates. Sources are `yolox`, `coco`, `own`. Raw bounded scores are retained:
the labels do not justify estimating source-specific probability calibration.
`evaluate()` now defaults to own+old. Numeric track NPZs include `evidence`.

The offline tracker smooths supported pose runs with Savitzky-Golay, measures
subject proximity to confident wrists/hips/ankles in median projected torso
lengths, and retains static-clutter/shape/size-lineage/prediction/ambiguity gates.
A distant candidate below the higher score cutoff needs consecutive motion
support. This is not proof of ownership; the older acquisition gate still
requires wrist/cross-source/score evidence to initialize an unowned trajectory.
Two-frame support verifies speed; three/four-frame sweep alternatives also check
acceleration. A one-point run without a nearby same-segment measured point is
removed before bridging. Short gaps with same-track measured neighbours can
survive; isolated points never create their own interpolation support.

`status` remains `detected/interpolated/lost` for compatibility. New `evidence`
is `detected/bridged/lost`. Release, apex and rule measurements require BOTH
measured status and detected evidence. Legacy caches without `evidence` derive
it from status. Explicit bridged evidence vetoes even a legacy detected status.
Interpolated positions are only geometry bridges, never presence/contact proof.

Runtime: `python -m src.judge_video VIDEO --action E3` performs local pose ->
own CPU ONNX -> association -> events -> judge with `extras['ball']`.
`--no-ball` disables it, `--ball-model PATH` changes the local export, and
`--ball-track PATH` retains the offline numeric-cache path. Pose NPZ input
without a track stays model-free. Missing ball ONNX/onnxruntime records
`quality.ball_runtime.reason` and leaves ball checks unknown; alignment errors
are explicit. Old ball detectors are offline caches only. Camera uprightness,
actor identity and view are never inferred from a detector score. Runtime can
therefore abstain on every ball criterion despite useful geometry. Pose-loader
messages are redirected to stderr so stdout is a JSON document.

Reproduction (all offline):

```powershell
D:\NITS\.venv\Scripts\python tests/ball2_experiments.py
# Optional training-only grid; never loads hold-out frames into scoring:
D:\NITS\.venv\Scripts\python -c "from tests.ball2_experiments import sweep; sweep()"
D:\NITS\.venv\Scripts\python tests/ball2_runtime_check.py
D:\NITS\.venv\Scripts\python tests/ball2_report.py
D:\NITS\.venv\Scripts\python tools/eval_ball_own.py
D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider
```

The referee was run before changes into `16_ball2_baseline.md` without opening
its hold-out output, and once after settings were frozen into
`16_ball2_final_referee.md`. Both were opened together at the end. Do not use
these held-out results for another round of tuning.

## Train-only tuning and trade-off

Of 189 labels, train has 132 ball + 17 no-ball frames; hold-out has 18 ball +
22 no-ball frames from four unseen clips. Baseline own+old train detections
already have **zero** detected false positives. It is impossible to choose a
false-positive classifier from those zero training errors. The grid and
synthetic cases select a conservative continuity filter without looking at
hold-out labels. No threshold was fitted on hold-out.

Train-only table (coverage here is mean over labelled TRAIN clip streams, not
all 23 streams; full 27-point grid is `train_sweep.json` in the overlay folder):

| Variant / radius / far confidence / support k | Train hit | Train detected FA | Train FA incl. bridge | Train clip coverage |
|---|---:|---:|---:|---:|
| Baseline own+old | 96/132 (72.7%) | 0/17 | 2/17 | 69.43% |
| Filter / 1.0 / 0.50 / 2 | 92/132 (69.7%) | 0/17 | 1/17 | 66.84% |
| Filter / 1.5 / 0.50 / 2 | 93/132 (70.5%) | 0/17 | 1/17 | 67.08% |
| Filter / 1.5 / 0.65 / 3 | 92/132 (69.7%) | 0/17 | 1/17 | 66.12% |
| Filter / 1.5 / 0.80 / 4 | 91/132 (68.9%) | 0/17 | 1/17 | 64.90% |
| **Selected / 1.5 / 0.80 / 2** | **93/132 (70.5%)** | **0/17** | **1/17** | **67.42%** |

The selected candidate has the best training hit count among filtered variants
and highest training coverage among those ties. A two-frame run does not prove
an arc or ownership. Synthetic flight and bounce tests ensure speed-consistent
airborne points can survive; this is not a ball-flight physics classifier.

## Referee before/after, frozen hold-out

Hit = supported point inside the user's labelled box enlarged by 50%, exactly
as defined by the unmodified referee. It includes bridges; FA detected-only is
reported separately. Coverage is an unweighted mean over 23 cache streams,
including PLOS aliases; they are not 23 independent scenes.

| Stage / source | Tracked fraction | Hit all | Hit hold-out | Detected FA all | Detected FA hold-out | FA with bridges all | FA with bridges hold-out |
|---|---:|---:|---:|---:|---:|---:|---:|
| Before old | 41.2% | 72/150 (48.0%) | 9/18 (50.0%) | 1/39 (2.6%) | 1/22 (4.5%) | 1/39 (2.6%) | 1/22 (4.5%) |
| Before own | 65.1% | 103/150 (68.7%) | 12/18 (66.7%) | 6/39 (15.4%) | 6/22 (27.3%) | 11/39 (28.2%) | 9/22 (40.9%) |
| Before own+old | 69.1% | 109/150 (72.7%) | 13/18 (72.2%) | 7/39 (17.9%) | 7/22 (31.8%) | 12/39 (30.8%) | 10/22 (45.5%) |
| After old | 39.8% | 68/150 (45.3%) | 8/18 (44.4%) | 1/39 (2.6%) | 1/22 (4.5%) | 1/39 (2.6%) | 1/22 (4.5%) |
| After own | 63.1% | 103/150 (68.7%) | 12/18 (66.7%) | 6/39 (15.4%) | 6/22 (27.3%) | 8/39 (20.5%) | 7/22 (31.8%) |
| **After own+old** | **66.7%** | **106/150 (70.7%)** | **13/18 (72.2%)** | **7/39 (17.9%)** | **7/22 (31.8%)** | **9/39 (23.1%)** | **8/22 (36.4%)** |

Own+old loses 2.0 hit-rate points, within the allowed 3-point loss. Detected FA
stays at 17.9%, above the requested <=10%; **target failed**. Only interpolated
false presence decreased (12 -> 9). Continuity cannot remove persistent or
near-subject false boxes, especially from a different scene distribution. The
training split has no such detected false-positive examples; there is no honest
hold-out trade-off curve to optimize. The table above is the training trade-off,
not a post-hoc search over hold-out. The youth-defense cache still needs old:
final own 1.0%, old 50.0%, fusion 50.0% coverage (baseline fusion 52.5%).

## Runtime export verification

The packaged ONNX is 38,138,327 bytes; SHA-256 and AGPL-3.0 caveat are in
[`models/ball/README.md`](../models/ball/README.md). The export was inspected with
CPU onnxruntime: `[1,3,960,960]` float input, `[1,5,18900]` output. NumPy centred
letterbox, RGB normalisation, decoded box conversion and single-class greedy
NMS were written locally; no `.pt` load or Ultralytics inference is used.

Thirty fixed, equally spaced cached-present frames from s001, s009 and youth
E2 were checked against the cached TOP box, comparing to runtime's TOP box.
**28/30 (93.3%) have IoU >=0.9**, satisfying the requested >=90% sample criterion.
s001 frames 103 and 115 fail (IoU 0.773, 0.761). Scores differ, including much
lower confidence on frame 103. The cache producer used PT rectangular inference
whereas this fixed ONNX uses a square; this is a plausible source of differences,
not proven causation. Full records: `runtime_equivalence.json`. Mean measured
CPU inference time was 0.224 s/frame with four threads, with another CPU job
running; no mobile benchmark or Core ML/TFLite portability claim.

A full s009 video -> pose -> own ball -> events -> verdict smoke run completed:
133 frames, 90.23% detected above event score, verdict DUNG, no errors, release
unknown (contiguous departure support missing). Camera/identity context remained
unverified, so ball rule passes were not invented. This is an execution smoke
test, not proof the clip was classified correctly. It exposed rtmlib startup
prints on stdout; those are now redirected to stderr, with a regression test.

## All-clip event results

Frame indices are zero-based; held intervals are per-wrist proximity runs, not
verified contact and not necessarily separate possessions. D1/G3 use
`kind=departure` and must not be interpreted as shot releases. E/PLOS use
`kind=shot`. No shooting hand or shot segment was guessed. Ball apex is not
body apex. All release/apex support is detected evidence only.

Reason keys: **D** = held proximity, but no contiguous same-track sustained
separation/ascent; **N** = no sustained detected proximity to a visible wrist;
**M** = multiple departures/hands (requires a labelled single-shot segment or
known hand). A release without physical finger contact remains a proxy.

| Clip | Held intervals | Release frame or UNKNOWN reason | Ball apex |
|---|---:|---|---|
| clips_D1_bball_youth_dribble_01.ogv | 1 | UNKNOWN D | UNKNOWN |
| clips_D1_mart570_dribble_crossover.mp4 | 6 | UNKNOWN D | UNKNOWN |
| clips_D1_mart570_dribble_high.mp4 | 4 | 87 (dribble departure) | UNKNOWN |
| clips_D1_mart570_dribble_low_left.mp4 | 3 | UNKNOWN D | UNKNOWN |
| clips_D1_mart570_dribble_low_right.mp4 | 8 | 47 (dribble departure) | UNKNOWN |
| clips_D1_mart570_dribble_protect.mp4 | 7 | UNKNOWN D | UNKNOWN |
| clips_E2_bball_youth_shot_05.ogv | 1 | UNKNOWN D | UNKNOWN |
| clips_E2_marianna_tolo_freethrow.ogv | 0 | UNKNOWN N | UNKNOWN |
| clips_E2_plos_pone_s001_set_shot.ogv | 7 | UNKNOWN M | UNKNOWN |
| clips_E3_plos_pone_s009_jump_shot.ogv | 8 | UNKNOWN D | UNKNOWN |
| clips_E4_plos_pone_s003_layup_1leg.ogv | 6 | UNKNOWN D | UNKNOWN |
| clips_E4_plos_pone_s006_layup_2leg.ogv | 5 | UNKNOWN D | UNKNOWN |
| clips_E4_plos_pone_s008_layup_run.ogv | 2 | UNKNOWN D | UNKNOWN |
| clips_G3_bball_youth_defense_footwork_06.ogv | 0 | UNKNOWN N | UNKNOWN |
| plos_s001.ogv | 7 | UNKNOWN M | UNKNOWN |
| plos_s002.ogv | 5 | UNKNOWN M | UNKNOWN |
| plos_s003.ogv | 6 | UNKNOWN D | UNKNOWN |
| plos_s004.ogv | 1 | UNKNOWN D | UNKNOWN |
| plos_s005.ogv | 4 | UNKNOWN D | UNKNOWN |
| plos_s006.ogv | 5 | UNKNOWN D | UNKNOWN |
| plos_s007.ogv | 4 | 72 (proxy) | 78 |
| plos_s008.ogv | 2 | UNKNOWN D | UNKNOWN |
| plos_s009.ogv | 8 | UNKNOWN D | UNKNOWN |

Unique departures were found on 3/23 streams: high dribble frame 87, low-right
dribble frame 47, and hook s007 frame 72. Only s007 has a measured ball apex.
The other 20 releases remain UNKNOWN for the exact reasons in
`events_report_ball2.json`. No physical contact or made-basket outcome is proved.

Six videos and contact sheets are in `data/pose2/ball_overlays/`:
`plos_s001.ogv.ball2.*`, `plos_s003.ogv.ball2.*`, `plos_s007.ogv.ball2.*`,
`plos_s009.ogv.ball2.*`, `clips_E2_bball_youth_shot_05.ogv.ball2.*`,
`clips_G3_bball_youth_defense_footwork_06.ogv.ball2.*` (MP4 + JPG).
Green=detected, yellow=bridged; release frame is marked red when observed,
otherwise explicitly UNKNOWN. All six sheets were visually inspected: youth
E2 still includes an apparent backboard detection and identity switches are a
risk in the multiple-player scenes. s001 contains preparatory/pass motion as
well as the shot; a unique departure should not be guessed from this full clip.
These observations were documented after thresholds froze, without retuning.

## Textbook audit work and remaining limits

- C2 `bounce_location` (245,257): implemented conditionally with actual detected
  presence, externally verified floor contact and calibrated ball-contact,
  passer and receiver floor positions. Ordinary branch uses 2/3 from passer,
  equivalent to 1/3 from receiver. If context declares a distant defender, the
  alternative compares to that defender's measured foot; it does NOT apply 2/3.
  Without defender context/contact/court calibration this stays UNKNOWN_B.
- C8 `bounce_location` (344): same measured court-distance branch, with its own
  numeric textbook provenance. These new bounce checks are **validated on
  synthetic only**; no real C2/C8 pass clip or calibrated contact annotations
  exist here. No textbook error code was invented: diagnostic codes are
  `C2_bounce_location_proxy`/`C8_bounce_location_proxy`.
- E3a late-only contradiction (488,493,496): already corrected in the baseline
  adapter; retained and strengthened by evidence veto. Early departure is never
  E3a; late release must exceed tolerance with uncertainty, supported body apex,
  verified camera/actor context and observed ball departure. Synthetic late
  perturbation still flips to SAI/E3a. No threshold was weakened.
- E3 allowed fadeaway (503): baseline correction retained; this revision adds no
  drift penalty. Audit suggestions to penalise generic image displacement or
  rename early release as a new error were not adopted without a source clause.
- Missing E3 waist-to-head (488), E2 chest-to-head (453-455), E4 waist-to-shoulder
  (511), E1 ascent (435-436) and passing preparation height clauses
  (227/244/280/302/339): baseline ball checks retained, now require evidence
  detected. They still need independently segmented intervals; full grip/spin
  compliance is never replaced by a measured vertical component.
- D1 `ball_position` (377,389): remains UNKNOWN_B. Line 377 expressly permits
  forward AND beside-foot bounces; line 389 says to keep it beside the body,
  not centrally in front while moving. A 2D centre/wrist proxy cannot resolve
  court bearing and full dribble-cycle context. We do not penalise a legitimate
  forward, same-side bounce. This part of goal 5 remains incomplete.

Source inconsistencies read directly: line 245 first says "ở 1/3 khoảng cách
  giữa người bắt và người chuyền" without a reference endpoint, then explicitly
  specifies "2/3 ... tới người chuyền, 1/3 ... tới người bắt" and the defender
  exception. The parenthetical determines the ordinary branch; the opening
  wording is not turned into the opposite threshold. C2 line 256 describes
  dropping the ball when pulling it back (apparently catch text in a pass table),
  while corrections 260-261 discuss even passing force. We do not create a new
  pull/catch ball error from that inconsistency.

Remaining UNKNOWN tiers:

| Tier | Unresolved prerequisite |
|---|---|
| B | Sparse detections, clutter/identity risk; unsegmented preparation/path; 3D forehead 5 cm distance; D1 lateral/front and complete bounce cycles; real C2/C8 court/contact data; spin/trajectory identity |
| H | Finger roll, grip, guide-hand contact, wrist orientation, palm support; COCO-17 has no fingers/hand surface |
| R | Foot-ground events, ball-floor contact verification, court calibration, receiver/defender context, known hand/single-shot segment, camera/facing evidence; made basket is not provable from centres alone |
| P/view | Missing/low-confidence or foreshortened torso/limbs still block pose checks; no failure is inferred from a hidden joint |

Correct-form abstention sanity using the same tracked-subject poses as the
baseline (verified PLOS camera/identity, feet where available, no fabricated
path intervals):

| Clip/action | Before ball | After ball | New ball errors | coverage_all |
|---|---|---|---:|---:|
| plos_s001.ogv/E2 | KHONG_DU_DU_LIEU | KHONG_DU_DU_LIEU | 0 | 0.000 |
| plos_s003.ogv/E4 | KHONG_DU_DU_LIEU | KHONG_DU_DU_LIEU | 0 | 0.000 |
| plos_s006.ogv/E4 | KHONG_DU_DU_LIEU | KHONG_DU_DU_LIEU | 0 | 0.067 |
| plos_s008.ogv/E4 | KHONG_DU_DU_LIEU | KHONG_DU_DU_LIEU | 0 | 0.067 |
| plos_s009.ogv/E3 | DUNG | DUNG | 0 | 0.133 |

No new SAI on these real correct-form inputs, but the checks mainly abstain;
this does not validate detection of real technique errors.

## Every new numeric setting and provenance

Every entry below lives in the named YAML with value/unit/source. Apart from
the two literal textbook 2/3 values, all are engineering heuristics and need
calibration. Existing tracker, shot-event and ball-rule tolerances listed in the
older tables above remain guesses; none were weakened to pass correct clips.
Torso conversion uses median projected shoulder-midpoint to hip-midpoint length,
not a physical cm estimate. The new court ratios require common calibrated floor
coordinates; no torso-to-centimetres or airborne homography assumption is made.

### ball_thresholds.yaml

| Setting | Value | Unit | Source |
|---|---|---|---|
| subject_radius | 1.5 | torso lengths to nearest supported wrist/hip/ankle | heuristic - needs calibration |
| far_conf | 0.8 | detector score without consecutive motion support | heuristic - needs calibration |
| support_frames | 2 | consecutive frames (no interpolation) | heuristic - needs calibration |
| support_acceleration | 250.0 | torso lengths per second squared | heuristic - needs calibration |
| min_detection_run | 2 | consecutive measured frames | heuristic - needs calibration |
| isolation_window | 0.1 | seconds to another same-segment measured point | heuristic - needs calibration |

### ball_detect_thresholds.yaml

| Setting | Value | Unit | Source |
|---|---|---|---|
| imgsz | 960 | px square ONNX input | heuristic - needs calibration |
| letterbox_value | 114 | uint8 channel value | heuristic - needs calibration |
| round_offset | 0.1 | px rounding offset for symmetric padding | heuristic - needs calibration |
| conf | 0.05 | detector score (cache producer cutoff) | heuristic - needs calibration |
| iou | 0.7 | NMS intersection over union (cache producer default) | heuristic - needs calibration |
| max_det | 10 | candidates per frame | heuristic - needs calibration |
| threads | 4 | CPU intra-op threads | heuristic - needs calibration |
| pixel_max | 255.0 | uint8 normalisation divisor | heuristic - needs calibration |
| equivalence_iou | 0.9 | IoU acceptance (requested verification criterion) | heuristic - needs calibration |
| equivalence_fraction | 0.9 | fraction of checked frames (requested verification criterion) | heuristic - needs calibration |

### ball_rules_thresholds.yaml

| Setting | Value | Unit | Source |
|---|---|---|---|
| c2_bounce_fraction | 0.6666666666666666 | fraction of passer-to-receiver court distance | textbook: "điểm chạm nền 2/3 khoảng cách tới người chuyền, 1/3 khoảng cách tới người bắt" (line 245) |
| c8_bounce_fraction | 0.6666666666666666 | fraction of passer-to-receiver court distance | textbook: "điểm chạm đất khoảng 2/3 quãng đường từ người chuyền" (line 344) |
| bounce_fraction_tolerance | 0.1 | absolute court distance fraction error | heuristic - needs calibration |
| defender_bounce_radius | 0.08 | fraction of passer-to-receiver court distance from defender foot | heuristic - needs calibration |
| court_collinearity | 0.1 | perpendicular court distance per passer-receiver distance | heuristic - needs calibration |

### ball2_experiment_thresholds.yaml

| Setting | Value | Unit | Source |
|---|---|---|---|
| subject_radius | [1.0, 1.5, 2.0] | torso lengths | heuristic - needs calibration |
| far_conf | [0.5, 0.65, 0.8] | detector score | heuristic - needs calibration |
| support_frames | [2, 3, 4] | consecutive frames | heuristic - needs calibration |
| runtime_samples | 10 | equally spaced cached-present frames per clip | heuristic - needs calibration |

## Fidelity before and after (unchanged metric)

Before: `python tools/tier_audit.py docs/12_traceability_v2.csv`

```text
downgrades: {'key not declared for action -> UNKNOWN_R': 15, 'tier B -> UNKNOWN_B': 43, 'tier R -> UNKNOWN_R': 82, 'tier H -> UNKNOWN_H': 1}
corrected status: {'PROXY': 195, 'UNKNOWN_B': 123, 'UNKNOWN_H': 60, 'UNKNOWN_R': 200, 'NOT_IN_TEXTBOOK': 1}
observable=576 faithful-after-tier-correction=195 FIDELITY=33.9%
by group: {'A': '41/73', 'B': '4/27', 'C': '20/111', 'D': '6/25', 'E': '50/192', 'F': '0/27', 'G': '39/52', 'H': '8/32', 'I': '27/37'}
```

After: `python tools/tier_audit.py docs/12_traceability_v2.csv docs/12_traceability_v2_after_ball2.csv`

```text
downgrades: {'key not declared for action -> UNKNOWN_R': 15, 'tier B -> UNKNOWN_B': 43, 'tier R -> UNKNOWN_R': 82, 'tier H -> UNKNOWN_H': 1}
corrected status: {'PROXY': 195, 'UNKNOWN_B': 123, 'UNKNOWN_H': 60, 'UNKNOWN_R': 200, 'NOT_IN_TEXTBOOK': 1}
observable=576 faithful-after-tier-correction=195 FIDELITY=33.9%
by group: {'A': '41/73', 'B': '4/27', 'C': '20/111', 'D': '6/25', 'E': '50/192', 'F': '0/27', 'G': '39/52', 'H': '8/32', 'I': '27/37'}
```

**Delta 0.0 points; 90% faithful target NOT achieved.** The mechanical audit
passes all-NaN pose without ball/contact/context extras and conservatively keeps
B/H/R tiers. It cannot measure conditional ball-sensor coverage. We do not edit
the audit or promote prerequisite tiers to inflate the number. Output CSV is
the explicitly requested `docs/12_traceability_v2_after_ball2.csv`.

The implementation is partial with respect to goals 2 and 5: the detected
false-alarm target failed, and D1 full front/side handling plus automatic C2
contact/court context remain unresolved. No 90% fidelity or technique accuracy
claim is made.

Final short real-video smoke: 10 frames, stdout parsed as one JSON document after diagnostic redirection; camera/actor context stayed unverified. Raw JSON: `16_ball2_runtime_json.md`.

Final verification after the stdout fix: targeted ball/citation tests **124 passed**;
whole requested suite **724 passed, 2 skipped in 14.60 s**. No new ball failures
on the selected real correct-form exemplars. These results supersede the earlier
723-test run in `16_ball2_pytest.md` (one stdout regression test was added).
