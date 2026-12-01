# Foot contact and jump events (2026-11-09)

This implementation adds measurable **2D proxies**, not validated technique accuracy.
The requested >=90% textbook fidelity is **not achieved**: the mechanical tier audit
increases from 170/576 (29.5%) to 195/576 (33.9%). Declaring a key P means the
pose-plus-feet sensor can support its measurement under the specified view and
quality conditions; it does not mean that the current real clips satisfy them.
In particular, all three available PLOS layups fail the current floor model.

## API and data

`src.events.foot_events(kp17, conf17, feet, feet_conf, fps)` is NumPy/SciPy only
apart from loading its configuration. `feet` is `[T,6,2]` in full-frame pixels:
LBigToe, RBigToe, LSmallToe, RSmallToe, LHeel, RHeel. It does not accept the
raw 26-joint layout as its feet argument. Inspected subject NPZ keys:
`kp17`, `conf17`, `feet`, `feet_conf`, `fps`, `width`, `height`,
`subject_bbox`, `track_ids`, `meta_json`, `source_video`.

The detector returns `[T,2]` contacts with 1=contact, 0=off, NaN=unknown;
per-foot contact intervals and contact-onset/contact-end events; bilateral flight
intervals; per-phase departure and landing frames, takeoff side, landing
synchrony, and an interior hip apex. Intervals are half-open, frame indices zero
based. `heel_strike` is named for API convenience but its `kind` explicitly says
heel OR toe onset; it is not proof that the heel touched first. Likewise toe-off
is the end of observed support, not a pressure measurement. `primary_jump` is
the longest supported bilateral flight containing a rise/fall hip apex; None
means no such phase could be established. Per-event reliability and reasons are
returned. Reliability is observation support, **not** calibrated probability.

`release_proxy(kp17, conf17, fps, apex_frame=..., shooting_hand=...)` locates a
distinct highest wrist near the apex, and rejects ambiguous arms, flat or
boundary peaks, and occlusion. Every returned result says `is_proxy=True`.
It does not establish ball release or possession.

`judge_action(action, kp2d, conf, fps, *, extras=None)` and all module entry
points accept `extras`. The usual fields are `feet` and `feet_conf`. Supported
optional independent context includes `shooting_hand`, `approach_side` for E6,
`gather_frame`, `release_frame`, and `pivot_foot`. These are caller assertions,
not inferred ball events. Layup's existing `events=` annotations merge with
extras when feet are provided. For dribble/movement `segment=`, feet are sliced
to the same interval and emitted error/check frame indices retain the original
clip offset. Event diagnostic frames are relative to that segment.

`python -m src.judge_video SUBJECT.npz --action E4` carries existing feet through
without inference. Video input now uses `pose_track.extract_subject` with its
explicit local model files and selected track; it cannot silently download
weights. `extract_coco17` keeps the three-value return unless
`return_extras=True`. Its legacy mode/max_width arguments are retained for
call compatibility; extraction uses pose_track's configuration instead.
No pose_track modification was necessary: it already exposes feet.

## Method and limits

1. Check torso and per-foot support. Normalize distances by the clip median
   shoulder-midpoint to hip-midpoint length. No cm-to-torso conversion is made.
2. Detect abrupt common raw pose acceleration before smoothing. Common jumps
   in image coordinates can be camera shake or tracking failure; either causes
   abstention. **Smooth camera pan, zoom, and body motion cannot always be
   separated from one person's keypoints.** A fixed camera is an assumption,
   not a verified fact about background pixels.
3. Smooth each confident contiguous run with Savitzky-Golay. Do not bridge gaps.
4. Estimate a lower image envelope: bin foot samples by image x, retain the
   highest-y quantile in each bin, fit a line, and set its offset from a robust
   residual quantile. Reject excessive slope or envelope residual.
5. Contact needs a confident heel or toe near this line with low vertical speed.
   Off-ground needs a visible heel AND toe and all supported foot points above
   the clearance threshold. Other frames remain unknown. Very short contact
   fragments are discarded, not relabelled airborne.
6. Bilateral off-ground runs define candidate flights. Supported contact endings
   establish the last support foot; short uncertain boundary regions are bounded,
   while long unknown gaps and truncated support abstain. Both landings must be
   observed to test synchrony. A delayed second landing can be found beyond the
   initial boundary window only without a long unresolved gap.

A single image line cannot represent arbitrary court depth, changing perspective,
foot occlusion, a curved approach toward the camera, cropped toes, or multiple
floor planes. A floor residual rejection does not diagnose camera movement;
it says these explanations cannot be distinguished with the present evidence.
Real PLOS subjects change depth and apparent scale substantially. This detector
must not claim a takeoff from those rejected fits. No thresholds were relaxed
to make correct-form examples pass.

Projected toe axes and thigh angles require visible segment length and supported
view. Feet crossing requires stable frontal anatomical shoulder order. A shoulder
turn, depth overlap, or track ambiguity makes this test unknown. Pivot drift uses
the mean forefoot points of a supplied pivot side, allowing heel rotation.
The result is not an official travelling ruling. Step counts require independent
ball gather/release plus supported contact transitions; bounded unknown transition
frames do not become invented ball events. Step length/low are assessed only in
profile from the same two approach contacts. These remain tier B because feet
alone cannot establish which contacts followed possession.

Legacy no-feet measurements are preserved where already evaluated, as requested.
When feet are supplied, the contact-dependent adapter supersedes those legacy
ankle-height/settling proxies, including their errors. An unreliable feet fit
makes them unknown; a pose-only DUNG can therefore become insufficient data.
Missing new feet checks explicitly say `feet keypoints not supplied` and keep
their declared P tier. Shared `apply_verdict` is unchanged. E3 `jump_apex` is a
noncore observation; `takeoff_both` is a core criterion. E4 thigh lowering adds
one fixed P core prerequisite even when feet are absent.

## Textbook audit disposition (physical LF lines)

Read using `python tools/textbook_line.py N`; embedded standalone CR is not a
line break. All evaluated checks and errors use the owning TEXTBOOK_LINES map.

* E3 (488,493): added observed flight apex and two-foot takeoff timing. Keep
  force, true release timing, and air balance unknown. Existing preparation
  repairs, directional drift abstention, and fadeaway allowance remain intact.
* E4 and inherited E5-E8 (510-513; inheritance 541,556,567-568,576-577): replace
  ankle-height contact guesses when feet are present with contact-defined
  takeoff side, landing synchrony, hang-duration proxy, and swing-thigh ascent.
  Step count, airborne gather, and two-step geometry are implemented with
  independently supplied gather/release; their whole prerequisite is B.
* E4/E9 thigh lowering (513/590): compare visible swing-thigh lowering with the
  labelled highest-wrist PROXY, never claim true release timing. E9 takeoff
  uses the opposite foot clause in 586.
* A8 (145): two successive final support contacts after an approach; heel-first
  loading, outward heel rotation, and oblique court-relative posture remain
  unknown. Contact onset alone does not measure the requested pressure/drag.
* A9 (150): contact-defined flight and one-foot takeoff, with either simultaneous
  OR sequential landings accepted. **Disagree with docs/10 row A9's simultaneous-
  only interpretation**: source says "hai ch?n c?ng m?t l?c ho?c l?n l??t ch?m
  ??t". Controlled regression covers both variants.
* A10 (159,161): forefoot drift on an independently identified pivot side,
  permitting heel rotation. Legal pivot selection and pressure remain unknown.
* A4 (122-123): heel-to-toe heading versus projected travel. **Do not add the
  same criterion to A1/A3**: 106 specifies foot contact surface and 118 specifies
  back toward travel, not a toe-heading rule. Those actions keep their existing
  cited checks and unknown contact/heading context.
* G1/G2 (630,639): projected heel raise and G2 parallel foot axes with supported
  feet; pressure is unknown. G3 (646-647) adds a lateral order/crossing proxy and
  contact-sequence proxy. G4/G5 (654,656) use a supported profile, consistent
  heel-to-toe facing axis, travel direction, and lead/trail contact order.
  G3-G5 foot clearance is a proxy for "b?n ch?n tr??t kh?ng nh?c cao" (658).
* **No heel-click ban found** in 646-658; no invented heel-distance failure.
  Sliding may retain toe contact: if no separable contact onsets appear, step
  sequence is unknown, not proof of a missed step.
* I1 target height is context, not a foot event. The caller must use existing
  I1_HIGH/I1_MEDIUM/I1_LOW variants. Generic I1 still permits all three and
  keeps stance_height_subtype unknown; feet cannot determine intended subtype.
* **No E3 landing-technique clause in 488-494**. Landings are event diagnostics,
  with no invented E3 landing failure. No forward-step requirement in C1 (228)
  or E1 (435-436): these say push and weight transfer. Both now carry foot-event
  diagnostics but retain force/loading unknown. C4's 282 says "Th??ng th?c
  hi?n ... m?t b??c l?n tr??c" (usually), so absence is not a mandatory error.
* Other MISSING/CONTRADICTION entries in docs/10 had already been addressed by
  the current modules (e.g. E3 preparation, D1 elbow stability, C1 knees, I1
  distinct stance widths). This events task does not claim to have fixed those
  earlier changes. It does not clear all 289 original audit items.

## Exact re-tiering

R -> P (20 existing action/key pairs):

* E4: thigh_lowering.
* E7, E8: takeoff_foot, knee_drive, hang_time, landing (each action).
* E9: takeoff_foot, thigh_lowering.
* A10: pivot_foot_drift.
* G1, G2: heel_raise (each action).
* G3, G4, G5: step_sequence, foot_lift (each action).

E3 takeoff_both and jump_apex, and G3 feet_crossing are newly declared P keys,
not R -> P conversions. A4 foot_direction, A8 two_step_stop, A9 jump_stop,
G2 foot_alignment, and E4-E6 takeoff/landing/hang/knee were already P: their
measurement changed, not their declared tier.

R -> B: E4-E8 step_count, gather_airborne, step_length, step_low (20 pairs).
This deliberately prevents a misleading P promotion based on contacts alone.
Remaining B: possession, secure catch, ball path, true ball release and flight,
ball-hand support, dribbling subtype. Remaining H: wrist/fingers/palm orientation,
spin/finger roll, and actual eye fixation where applicable. Remaining R:
force/pressure, opponent stimulus/reaction, target/court bearing, tactical intent,
weight distribution, legal pivot identity and official travelling decisions,
generic I1 target subtype. At runtime even P checks stay unknown on unsuitable
view, confidence, missing feet or unreliable floor.

## Mechanical audit, before and after

Command (both times):
`D:\NITS\.venv\Scripts\python tools\tier_audit.py docs\12_traceability_v2.csv docs\12_traceability_v2_corrected.csv`

Before:

```text
downgrades: {'key not declared for action -> UNKNOWN_R': 16, 'tier R -> UNKNOWN_R': 126, 'tier B -> UNKNOWN_B': 23, 'tier H -> UNKNOWN_H': 1}
corrected status: {'PROXY': 170, 'UNKNOWN_B': 103, 'UNKNOWN_H': 60, 'UNKNOWN_R': 245, 'NOT_IN_TEXTBOOK': 1}
observable=576 faithful-after-tier-correction=170 FIDELITY=29.5%
by group: {'A': '40/73', 'B': '4/27', 'C': '20/111', 'D': '6/25', 'E': '36/192', 'F': '0/27', 'G': '29/52', 'H': '8/32', 'I': '27/37'}
```

After:

```text
downgrades: {'key not declared for action -> UNKNOWN_R': 15, 'tier B -> UNKNOWN_B': 43, 'tier R -> UNKNOWN_R': 82, 'tier H -> UNKNOWN_H': 1}
corrected status: {'PROXY': 195, 'UNKNOWN_B': 123, 'UNKNOWN_H': 60, 'UNKNOWN_R': 200, 'NOT_IN_TEXTBOOK': 1}
observable=576 faithful-after-tier-correction=195 FIDELITY=33.9%
by group: {'A': '41/73', 'B': '4/27', 'C': '20/111', 'D': '6/25', 'E': '50/192', 'F': '0/27', 'G': '39/52', 'H': '8/32', 'I': '27/37'}
```

This tool reclassifies static audit rows using declared tiers on all-NaN input.
It does **not** measure successful event recovery, classification accuracy, or
per-clip textbook correctness. The gain of 25 rows must be read with the real
failures below. The corrected CSV is generated by the requested audit tool;
the source audit CSV was not edited.

## Real subjects: all 23 smoke observations

The subject extraction duplicates several PLOS clips under two filenames. They
are not independent samples. Baseline verdicts were captured before editing;
comparisons below use the same supplied action with feet enabled after editing.
Dash means event-only smoke (no baseline classification was captured).

| File | Before -> with feet | Contact support | Air phases | Floor residual (torso) / reason |
|---|---|---:|---:|---|
| clips_D1_bball_youth_dribble_01.ogv.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.00 | 0 | 0.283; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| clips_D1_mart570_dribble_crossover.mp4.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.00 | 0 | 0.397; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| clips_D1_mart570_dribble_high.mp4.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.00 | 0 | 0.461; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| clips_D1_mart570_dribble_low_left.mp4.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.00 | 0 | -; Insufficient confident torso for pixel-to-torso normalization |
| clips_D1_mart570_dribble_low_right.mp4.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.00 | 0 | 0.155; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| clips_D1_mart570_dribble_protect.mp4.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.00 | 0 | -; Low feet confidence: floor/contact evidence insufficient for one or both feet |
| clips_E2_bball_youth_shot_05.ogv.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.00 | 0 | -; Insufficient confident torso for pixel-to-torso normalization |
| clips_E2_marianna_tolo_freethrow.ogv.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.00 | 0 | -; Low feet confidence: floor/contact evidence insufficient for one or both feet |
| clips_E2_plos_pone_s001_set_shot.ogv.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.70 | 3 | 0.149; candidate phases; see limitations |
| clips_E3_plos_pone_s009_jump_shot.ogv.npz | DUNG -> DUNG | 0.00 | 0 | 0.576; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| clips_E4_plos_pone_s003_layup_1leg.ogv.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.00 | 0 | 0.509; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| clips_E4_plos_pone_s006_layup_2leg.ogv.npz | SAI -> KHONG_DU_DU_LIEU | 0.00 | 0 | 0.167; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| clips_E4_plos_pone_s008_layup_run.ogv.npz | DUNG -> KHONG_DU_DU_LIEU | 0.00 | 0 | 0.336; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| clips_G3_bball_youth_defense_footwork_06.ogv.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.00 | 0 | 0.218; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| plos_s001.ogv.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.70 | 3 | 0.149; candidate phases; see limitations |
| plos_s002.ogv.npz | - -> - | 0.94 | 2 | 0.120; candidate phases; see limitations |
| plos_s003.ogv.npz | KHONG_DU_DU_LIEU -> KHONG_DU_DU_LIEU | 0.00 | 0 | 0.509; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| plos_s004.ogv.npz | - -> - | 0.00 | 0 | 0.268; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| plos_s005.ogv.npz | - -> - | 0.88 | 2 | 0.080; candidate phases; see limitations |
| plos_s006.ogv.npz | SAI -> KHONG_DU_DU_LIEU | 0.00 | 0 | 0.167; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| plos_s007.ogv.npz | - -> - | 0.00 | 0 | 0.764; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| plos_s008.ogv.npz | DUNG -> KHONG_DU_DU_LIEU | 0.00 | 0 | 0.336; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |
| plos_s009.ogv.npz | DUNG -> DUNG | 0.00 | 0 | 0.576; Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit |

Every real-clip verdict change (including duplicate filenames):

* clips_E4_plos_pone_s006_layup_2leg.ogv.npz and plos_s006.ogv.npz:
  SAI -> KHONG_DU_DU_LIEU. Before: E4a, landing ankle-height asymmetry
  0.28589528091404626 torso > heuristic 0.25 torso. With feet: floor residual
  0.16706355518659624 > 0.15 torso; true landing timing is unknown. No threshold
  was changed. The old height proxy was superseded by the contact check.
* clips_E4_plos_pone_s008_layup_run.ogv.npz and plos_s008.ogv.npz:
  DUNG -> KHONG_DU_DU_LIEU. Floor residual 0.3359070454333741 > 0.15 torso;
  contact-dependent core coverage falls. No failed check was suppressed as pass.
* No other captured verdict changes and no remaining SAI among these 19
  baseline-labelled subject files with feet enabled. This largely reflects
  abstention, not improved accuracy.

PLOS s003/s006/s008 and s009 do not meet the intended real airborne/takeoff smoke
criterion: the current floor fit rejects all four. Tests explicitly verify
honest abstention rather than pretending these phases were recovered. s001
produces apparent flight phases with unsupported takeoff boundaries; these are
not accepted technique conclusions. s002 and s005 yield interior supported
phases (s002 77-89, s005 46-62), but no contact ground truth validates them.
Observed weaknesses should motivate a calibrated floor/camera or independently
annotated contact phase, not a relaxed threshold.

## Validation

`tests/test_events.py`: controlled walking/contact order, bilateral and single
foot takeoff, landing lag, camera shake, gaps/low confidence, NaN/short clips,
release proxy, exact citation guard with extras across every action, A8 stops,
A9 permitted landing variants, A10 fixed forefoot/rotating heel versus drift,
A4 toe-heading reversal, E4 thigh lowering and possession-anchored contact count,
scale/translation invariance, and four real subject smoke/abstention fixtures.
Passing/E1 and movement actions without local real examples are **validated on
synthetic only** for the added event integration. E5-E9, G1/G2/G4/G5 event
technique conclusions also have no action-labelled real validation in this task;
G3 and D1 have local clips but the current floor fit abstains. No accuracy claim.

Final runs: `tests/test_events.py`: **31 passed**. Full required command
`D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider`: **636 passed,
2 skipped** (10.28 s). This includes the textbook citation guard and original
module regressions.

## Every new numeric threshold

All live in `src/rules/events_thresholds.yaml`, with value/unit/source. All except
layup_steps and airborne_contacts are **guesses requiring calibration**. The two
text-derived values count the two described approach contacts and zero ground
contacts at airborne gather; no camera metric conversion or anatomical length
assumption is presented as textbook fact. Integer landmark IDs and binary contact
labels are array/schema definitions, not calibrated thresholds.

| Key | Value | Unit | Source |
|---|---:|---|---|
| confidence | 0.3 | score | heuristic - needs calibration |
| valid_fraction | 0.6 | fraction | heuristic - needs calibration |
| min_torso | 1.0 | px | heuristic - needs calibration |
| smooth_seconds | 0.1 | s | heuristic - needs calibration |
| smooth_order | 2 | polynomial degree | heuristic - needs calibration |
| min_duration | 0.3 | s | heuristic - needs calibration |
| floor_quantile | 0.9 | fraction | heuristic - needs calibration |
| floor_bins | 8 | bins | heuristic - needs calibration |
| floor_slope | 0.5 | px/px | heuristic - needs calibration |
| floor_noise | 0.15 | torso | heuristic - needs calibration |
| contact_height | 0.12 | torso | heuristic - needs calibration |
| contact_speed | 1.2 | torso/s | heuristic - needs calibration |
| air_height | 0.18 | torso | heuristic - needs calibration |
| contact_duration | 0.06 | s | heuristic - needs calibration |
| flight_duration | 0.08 | s | heuristic - needs calibration |
| boundary_window | 0.3 | s | heuristic - needs calibration |
| simultaneous | 0.08 | s | heuristic - needs calibration |
| shake_acceleration | 0.08 | torso/frame squared | heuristic - needs calibration |
| shake_agreement | 0.8 | fraction | heuristic - needs calibration |
| shake_fraction | 0.1 | fraction of transitions | heuristic - needs calibration |
| apex_excursion | 0.12 | torso | heuristic - needs calibration |
| release_window | 0.25 | s | heuristic - needs calibration |
| arm_separation | 0.15 | torso | heuristic - needs calibration |
| release_prominence | 0.08 | torso | heuristic - needs calibration |
| profile_width | 0.55 | torso | heuristic - needs calibration |
| frontal_width | 0.55 | torso | heuristic - needs calibration |
| min_foot_length | 0.12 | torso | heuristic - needs calibration |
| direction_speed | 0.25 | torso/s | heuristic - needs calibration |
| direction_cosine | 0.5 | cosine | heuristic - needs calibration |
| cross_margin | 0.12 | torso | heuristic - needs calibration |
| foot_parallel | 25 | degrees | heuristic - needs calibration |
| heel_raise | 0.02 | torso | heuristic - needs calibration |
| foot_clearance | 0.25 | torso | heuristic - needs calibration |
| pivot_drift | 0.12 | torso | heuristic - needs calibration |
| thigh_lowering | 0.08 | torso | heuristic - needs calibration |
| thigh_lag | 0.15 | s | heuristic - needs calibration |
| knee_parallel | 0.2 | torso | heuristic - needs calibration |
| hang_time | 0.2 | s | heuristic - needs calibration |
| step_ratio | 1.05 | first/second step | heuristic - needs calibration |
| step_low | 0.08 | torso | heuristic - needs calibration |
| layup_steps | 2 | steps | textbook: "rơi xuống bằng chân phải"; "chân trái bước lên một bước ngắn hơn" (line 510) |
| airborne_contacts | 0 | contacts | textbook: "bật lên trên không hai tay bắt bóng" (line 510) |
| takeoff_mismatch | 0 | boolean mismatch | heuristic - needs calibration |

## Events2 follow-up (2026-11-30)

The hand-labelled timing follow-up supersedes the floor-model limitations and
wrist-proxy behavior described above. See [the complete events2 report](16_events2.md)
for both verbatim referee outputs, side-by-side in-sample/leave-one-clip-out
tables, every new guessed threshold, abstentions, audit rows and verdict changes.

The primary detector now uses smoothed torso-normalised hip/sole trajectories.
With six parameters selected by leave-one-clip-out validation, takeoff and landing
answer 8/10 jump clips (median absolute errors 0.5 and 2 frames); pose-only release
answers 9/10 (median 1 frame). No answered error exceeds 8 frames. s001's former
wrong jump segment is corrected. These are internal timing measurements, not
technique accuracy or calibrated confidence.

Aggregate boundaries do not establish separate foot contacts. Foot-specific
checks remain unknown without separate support; thigh lowering versus actual
release now requires independent ball timing (tier B). The stricter ball release
detector still has only 1/11 unique answers. Its added `release_estimate` field
prefers measured ball departure and otherwise labels the pose estimate as a proxy.

Whole suite: **751 passed, 2 skipped**, including the citation guard. Correcting
three overstated thigh/release audit rows reduces static fidelity from 195/576
(33.9%) to 192/576 (33.3%); the 90% fidelity objective remains unmet. No technique
threshold, judge.py, thresholds.yaml, verdict policy, referee or label file changed.
