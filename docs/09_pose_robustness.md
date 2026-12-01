# Two-pass subject selection (2026-11-09)

`src/pose_track.py` now associates **all** local Halpe26 detections before selecting
one track. `build_tracks()` and `select_subject()` work directly on detection-dump
arrays. `extract_subject()` buffers full-frame detections and calls the same
selector; optional small-torso ROI refinement runs only after subject selection.
No model inference or network was needed for the offline rerun below. This
replaces the former largest/central initializer, which tracked posters and
bystanders. High `valid_frac` measures available torso observations, not actor
identity, anatomical correctness or technique correctness.

## Association and selection

- Mask nonfinite, low-confidence and outside-image joints before association.
  Keep candidates with enough visible joints even when shoulders/head are missing.
  Use the detector bbox when supplied; live inference uses a visible-keypoint
  envelope because its injectable model API provides only keypoints/scores.
- Build concurrent tracks with Hungarian one-to-one assignment over predicted bbox
  centroids, common COCO keypoint displacement and IoU. Distances use observed
  torso length when available. For partial bodies only, bbox height times
  `partial_torso_ratio` supplies an explicitly heuristic association/motion scale;
  this is never reported as a measured torso size.
- Near ties abstain instead of selecting one overlapping person. Keep dormant
  tracks for `track_gap_seconds`; after a gap consider predicted and previous
  positions. Re-entry far away or after that interval starts a separate track.
  No appearance model is available: matching geometry does not prove identity.
- Smooth keypoints with Savitzky-Golay separately within finite temporal runs.
  For each track compare common joints against observations at least
  `motion_lag_seconds` later, excluding gaps over the association interval.
  Mean motion is the mean of capped median keypoint speeds in torso units/second.
  Motion energy = max(0, mean motion - noise floor). Static penalty =
  min(1, median joint excursion / static excursion threshold); joint excursion
  uses the configured coordinate percentiles, normalized by median torso scale.
- Score = observed duration in seconds x motion energy x sqrt(mean bbox area /
  image area) x mean COCO confidence x static penalty. Duration counts observed
  frames, not the span across missing frames. Exact static figures have zero
  score, and small detector jitter is suppressed. All-zero rankings remain
  available for review but explicitly mark intended actor unknown.
- `initial_point=(x,y)` overrides ranking by selecting a nearby observed torso at
  the first detected frame. A remote point or a seed without an observed torso
  abstains; it cannot silently initialize on someone appearing later.
- Interpolate only bounded compatible gaps (`interpolate_seconds`); interpolated
  joints retain zero confidence, and `track_ids=-1` records missing observations.
  Smooth finite runs; mask image boundaries again. Long gaps remain NaN.

## Output and framing

Archives in `data/pose2/subjects/*.npz` contain `kp17`, `conf17`, `feet`,
`feet_conf`, `fps`, full image dimensions, `subject_bbox`, `track_ids`,
`source_video` and a non-pickle `meta_json` string. Metadata includes every
candidate's score, duration, mean motion, mean **measured** torso pixels, selected
track id, all threshold provenance, and precise uncertainty reasons.
`actor_identity_verified` is false: three screenshots are not identity labels.

`meta.framing` gives head (COCO 0..4), torso (5,6,11,12), and legs (11..16)
visible fractions. Every joint in a region must be finite, confident and inside
the full image; denominator = all clip frames, before interpolation/refinement.
These fractions combine cropping, occlusion, model confidence and tracking loss;
2D keypoints cannot identify which cause applies in every frame. Region flags
use `framing_min_fraction`. Tiny subjects, short tracks, low region visibility,
close ranking scores and no measurable motion explicitly set `meta.unsure`.
A false flag is not certification. No anatomical/technique verdict is emitted.

## Reproduce and inspect

```powershell
D:\NITS\.venv\Scripts\python -u tools\select_subject.py
D:\NITS\.venv\Scripts\python -u tools\select_subject.py --only clips_D1_mart570_dribble_high
D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider tests\test_pose_track.py
D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider
```

`--initial-point X Y` requires exactly one dump selected by `--only`. It replaces
that selection's archive and contact sheet and records the seed; automatic
outputs below were produced without overrides. Each run prints **every clip's**
chosen id, duration, mean motion and measured torso pixels (plus leading candidate
metrics and a final unsure list). Contact sheets in `data/pose2/overlays/*.jpg`
show first/middle/last full video frames with green observed skeletons; amber
segments have zero-confidence interpolated coordinates. Empty frames remain
empty rather than drawing another person. All 23 dumps have selected outputs and
three-frame sheets; the six duplicated PLOS clips are listed separately.

## Per-clip measurements

Motion below is torso lengths/second, before subtracting the noise floor.
Torso px excludes partial-body size estimates. Duration is observed duration.
Visibility fractions below are head/torso/legs. `unsure` is the automatic flag.

| Dump / contact-sheet stem | Track | Duration s | Mean motion | Mean torso px | Visible H/T/L | Unsure |
|---|---:|---:|---:|---:|---|---|
| clips_D1_bball_youth_dribble_01.ogv | 2 | 6.003 | 1.897 | 43.94 | 0.87/0.87/0.87 | yes |
| clips_D1_mart570_dribble_crossover.mp4 | 1 | 4.838 | 2.376 | 48.26 | 1.00/1.00/1.00 | yes |
| clips_D1_mart570_dribble_high.mp4 | 3 | 4.705 | 5.275 | 31.72 | 0.97/0.97/0.91 | yes |
| clips_D1_mart570_dribble_low_left.mp4 | 0 | 3.470 | 0.905 | 111.76 | 0.24/0.37/0.95 | yes |
| clips_D1_mart570_dribble_low_right.mp4 | 0 | 4.471 | 0.795 | 146.98 | 0.80/0.93/0.97 |  |
| clips_D1_mart570_dribble_protect.mp4 | 0 | 3.670 | 2.127 | 216.32 | 0.96/0.98/0.01 | yes |
| clips_E2_bball_youth_shot_05.ogv | 0 | 3.322 | 3.264 | 37.26 | 0.46/0.46/0.44 | yes |
| clips_E2_marianna_tolo_freethrow.ogv | 0 | 4.071 | 1.624 | 150.57 | 0.91/0.90/0.71 | yes |
| clips_E2_plos_pone_s001_set_shot.ogv | 0 | 3.871 | 1.043 | 105.33 | 1.00/1.00/1.00 |  |
| clips_E3_plos_pone_s009_jump_shot.ogv | 0 | 4.438 | 2.310 | 128.53 | 1.00/1.00/0.97 |  |
| clips_E4_plos_pone_s003_layup_1leg.ogv | 0 | 3.871 | 3.442 | 123.79 | 1.00/1.00/1.00 |  |
| clips_E4_plos_pone_s006_layup_2leg.ogv | 0 | 3.337 | 1.656 | 183.43 | 1.00/1.00/1.00 |  |
| clips_E4_plos_pone_s008_layup_run.ogv | 0 | 3.537 | 2.376 | 133.50 | 1.00/1.00/1.00 |  |
| clips_G3_bball_youth_defense_footwork_06.ogv | 1 | 6.667 | 2.091 | 31.87 | 1.00/1.00/1.00 | yes |
| plos_s001.ogv | 0 | 3.871 | 1.043 | 105.33 | 1.00/1.00/1.00 |  |
| plos_s002.ogv | 0 | 4.004 | 1.246 | 139.13 | 1.00/1.00/1.00 |  |
| plos_s003.ogv | 0 | 3.871 | 3.442 | 123.79 | 1.00/1.00/1.00 |  |
| plos_s004.ogv | 0 | 2.669 | 3.007 | 180.57 | 1.00/1.00/0.96 |  |
| plos_s005.ogv | 0 | 2.536 | 2.410 | 180.47 | 1.00/1.00/1.00 |  |
| plos_s006.ogv | 0 | 3.337 | 1.656 | 183.43 | 1.00/1.00/1.00 |  |
| plos_s007.ogv | 0 | 3.370 | 1.323 | 138.21 | 1.00/1.00/1.00 |  |
| plos_s008.ogv | 0 | 3.537 | 2.376 | 133.50 | 1.00/1.00/1.00 |  |
| plos_s009.ogv | 0 | 4.438 | 2.310 | 128.53 | 1.00/1.00/0.97 |  |

## Visual findings and remaining unknowns

The PLOS s003 layup sheet (also `clips_E4_plos_pone_s003_layup_1leg.ogv`)
selects the moving athlete, not the painted wall silhouettes. The high-dribble
sheet selects the black-shirted running dribbler, not the stationary spectator.
These are visual checks of sampled frames, not quantitative identity accuracy.

- `mart570_dribble_high`: moving actor selected; small torso resolution and
  partly framed exit remain unreliable. `mart570_dribble_crossover`: intended
  dribbler visible in all sampled frames, but small torso resolution is flagged.
- `mart570_dribble_low_left`: head visible in 23.6%, torso in 37.3% and legs in
  94.5% of clip frames. Retains the foreground partial actor instead of choosing
  a small background person with a more complete skeleton.
- `mart570_dribble_protect`: legs visible in only 0.9%; lower-body technique is
  unknown. `mart570_dribble_low_right`: some cropped head frames remain even
  though its head fraction reaches the automatic 80% flag boundary.
- `bball_youth_dribble_01`: multiple moving players. The selected pink-shirted
  player appears to be a defender while another player handles the ball at the
  sampled beginning/middle. This is an unresolved semantic actor-selection
  failure, already marked unsure because the pose is tiny. Motion ranking alone
  cannot determine ball possession. Do not treat this as a dribbler exemplar.
- `bball_youth_shot_05`: several moving players, close scores and selected track
  absent in the later sheet frames. Shooter identity and late-shot coverage are
  unresolved; a seed cannot recover missing detections or arbitrary re-entry.
- `marianna_tolo_freethrow`: the ranking still selects white #26, not the
  black-shirted shooter. Competing score margin triggers unsure. This is a known
  unresolved semantic selection failure; use an explicit seed after human review.
- `bball_youth_defense_footwork_06`: both visible people handle basketballs; right
  player selected. Intended subject and the filename's defense action label are
  unverified. Small torso resolution is flagged.

All remaining PLOS sheets were generated; only the motivating s003 sheet was
inspected directly in this run. Other PLOS selections are not certified by a
non-flagged score. Camera motion moves murals in image coordinates; the current
static penalty does not compensate camera movement. A jittery mural can retain
nonzero energy. Static bystanders with real limb movement can also score.
Completely overlapping people, camera cuts, long absences and similar geometry
can cause undetected switches or fragmentation. These require appearance,
camera-motion estimation or human identity labels; confidence is not a solution.

No owned technique action/check/error is part of this task; no traceability rows
or textbook contradictions were modified or assessed. B/H/R technique unknowns
(ball trajectory/possession, hand/finger mechanics, foot contact) stay outside
this extractor; no proxy or textbook-line attribution is fabricated. No >=90%
fidelity or accuracy claim is possible from these identity-unlabelled clips.

## Threshold provenance: every guessed setting

The authorized paths do not include a standalone YAML file, so the owned module
contains `CONFIG_YAML`. Every entry has `value`, `unit` and
`source: heuristic - needs calibration`; none is attributed to the textbook.
These are all engineering guesses, including retained inference/ROI settings.

| Setting | Value | Unit |
|---|---:|---|
| confidence | 0.3 | score |
| small_torso | 80 | px |
| target_torso | 150 | px |
| max_width | 1920 | px |
| max_jump | 1.5 | torso lengths per observation |
| keypoint_gate | 1.5 | torso lengths |
| ambiguity_margin | 0.15 | matching cost |
| interpolate_seconds | 0.1 | seconds |
| roi_padding | 1.4 | bbox side multiplier |
| max_upscale | 6 | scale factor |
| smooth_window | 5 | frames |
| smooth_order | 2 | polynomial degree |
| minimum_bbox_points | 6 | keypoints |
| position_weight | 1.0 | matching cost weight |
| shape_weight | 1.0 | matching cost weight |
| iou_weight | 0.25 | matching cost weight |
| fallback_fps | 30 | frames per second |
| inference_threads | 2 | CPU threads per model |
| track_gap_seconds | 2 | seconds |
| motion_lag_seconds | 0.2 | seconds |
| motion_noise_floor | 0.15 | torso lengths per second |
| static_excursion | 0.15 | torso lengths |
| motion_cap | 10 | torso lengths per second |
| partial_torso_ratio | 0.35 | bbox height fraction |
| framing_min_fraction | 0.8 | fraction of clip frames |
| selection_margin | 0.25 | relative score margin |
| minimum_track_seconds | 0.5 | seconds |
| excursion_percentile_low | 10 | percentile |
| excursion_percentile_high | 90 | percentile |

## Test results and limits

23 tracker tests pass, covering static large poster versus small moving person,
poster detector jitter, detection-order changes through crossings, bounded
leaving/re-entry, partial bodies and framing, all-static uncertainty despite
100% valid torso fraction, live/offline agreement, dropout interpolation with
zero confidence, geometric gates, manual override, ROI inverse mapping,
low-confidence feet, NaN/empty/short inputs and image-boundary masking.
These identity regression cases are validated on synthetic inputs only.
Real data have no identity or keypoint annotations; screenshots support only
sampled visual inspection. No technique accuracy was measured.

The requested full root command was run: collection stopped on three existing
access-denied directories (`.test_tmp_dribble_move_20261109_b`,
`label_test_run_01`, `passing_pytest_50f091ae18ee486c99fd769cc2d80ee6`).
A separate `pytest -q -p no:cacheprovider tests --ignore=tests/_pose_test_temp`
run completed with **297 passed, 63 failed, 2 skipped, 18 errors**. Failures are
in other rule/verdict modules; setup errors are access-denied temporary-directory
operations in label-tool tests. Tracker tests passed in that run. Those files
and directory permissions were left untouched because they are outside scope.
