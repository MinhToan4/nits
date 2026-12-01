# E1: two-hand chest set shot

Entry: `src.rules.chest_shot.judge_chest_shot(kp2d, conf, fps, action='E1')`.
`SUPPORTED` contains E1. Config: `src/rules/chest_shot_thresholds.yaml`.
Central registry integration is outside this task's owned paths; call the new
module directly. Source references use LF lines, preserving embedded CRs:
`read_bytes().decode('utf-8').split('\n')`. All checks/errors/unchecked entries
carry `textbook_lines`.

## E1 MISSING audit row: implemented or explicitly unknown

| Source | Criterion | Implementation |
|---|---|---|
| 434 | Shoulder-width feet, staggered **or parallel**, knees flexed | Frontal ankle/shoulder-width equality; profile knees flag too straight. No staggered-foot requirement. Load/low centre remains dependent on view/force. |
| 434 | Chest ball hold, fingers spread/V thumbs, elbows at ribs, gaze | Frontal elbow-to-shoulder lateral offset at chest-level arm phase; ball grip/path B unknown; fingers/gaze H unknown. |
| 435 | Ground push, rise forward, small upward ball arc | Ground push R unknown, arc B unknown. Actual arm ascent is separate, never a ball-flight proxy. |
| 436 | Extend forearms forward/up; turn wrists, thumb/index/middle push/roll | Both projected elbow extensions and upward wrist movement relative to shoulders; wrist/finger H unknown, true release B unknown. |
| 436 | Finish with body straight, weight on front foot | Profile trunk-thigh alignment; weight transfer R unknown without contact/force. |
| 438 | E1a low trajectory | B unknown: ball flight and basket/camera reference required. No wrist-angle trajectory substitute. |
| 443/446 | E1b uncoordinated whole-body force | R unknown: qualitative coordination/force is not a specified rigid peak sequence. |
| 447–449 | E1c insufficient range, wrist/finger exercises | Ball/basket/distance B unknown, wrist/finger contact H unknown. |

Measurable failures use separate criterion IDs: `E1_stance_width`,
`E1_prep_knees`, `E1_prep_elbows`, `E1_release_extension`, `E1_arm_ascent`,
`E1_final_body`. They never pretend to establish E1a/E1c ball flight or E1b
force. Each error contains source lines, frame, measurement, YAML threshold
and evidence. Release/follow-through pose is distinguished from hand mechanics.

## Method and limits

One action per clip; fixed upright camera, COCO-17 pixels, y down. Finite/confidence
masks, bounded short-gap interpolation and Savitzky–Golay smoothing on supported
runs precede clip-median torso normalization. Both arms must be observed.
The highest bilateral wrists relative to shoulders locate a **final arm event**,
not release. A preceding chest-level arm pose and sufficient excursion are
required. Cropped/ambiguous phase, missing or foreshortened arms abstain.
NaN/empty/short data returns KHONG_DU_DU_LIEU.

Frontal gates permit stance/elbow tuck, profile gates permit knee flexion and
final trunk-thigh alignment. Frontal straight-looking knees cannot disprove
flexion in depth. These are approximate view heuristics, not calibrated 3D.
Projected extension does not prove full 3D extension. Ribs/waist are not COCO
landmarks: shoulder/hip-relative measurements are explicit anatomical proxies.

Fixed core: six pose checks plus nine ball/hand/context checks. `apply_verdict`
is unchanged: any evaluated core failure gives SAI; otherwise DUNG requires
shared policy count/coverage and a supported event. DUNG means no evaluated
proxy failed, not full correctness. No local policy overrides.

Remaining unknown: **B** grip/path/arc, trajectory, spin, release, range-to-basket;
**H** fingers/thumbs/wrist roll and gaze; **R** push, weight transfer, force
coordination; **P** unsupported view, confidence, phase or foreshortening.

## Guessed thresholds and validation

Every threshold in `chest_shot_thresholds.yaml` is
`heuristic - needs calibration`; exact values/units are appended below.
No textbook numeric threshold or cm-to-torso conversion is asserted. The shared
verdict YAML owns coverage/count/evidence policy thresholds.

**Validated on synthetic only. No real E1 clip is available.**
`tests/test_chest_shot.py` tests correct frontal/profile skeletons, wider stance,
flared elbows, bent final elbows and straight preparation knees (each flips to
SAI with the right criterion ID), missing/NaN/short data, low coverage, occlusion,
invariance and metadata. This establishes controlled geometric sensitivity,
not accuracy or measured >=90% fidelity.

Textbook inconsistency: line 436 names thumb/index/middle as primary pushing
fingers, while corrective exercise 449 names index/middle as final fingers.
Both remain H unknown; no invented finger rule resolves that difference.
Line 434 permits parallel preparation, whereas 436 describes finishing weight
on a front foot; parallel preparation is not penalized.

The combined final E1/E2/E3 test run passes **48 tests**. Whole-suite attempts
are documented in `04_rules_e2_e3.md`; access-denied temporary directories and
unrelated layup/verdict expectations prevent a green repository-wide result.


## Complete local threshold inventory (all guessed)

| Key | Value | Unit | Source |
|---|---:|---|---|
| `confidence` | 0.6 | score | heuristic - needs calibration |
| `valid_fraction` | 0.8 | fraction | heuristic - needs calibration |
| `min_duration` | 0.6 | s | heuristic - needs calibration |
| `max_gap` | 0.1 | s | heuristic - needs calibration |
| `smooth_window` | 0.17 | s | heuristic - needs calibration |
| `smooth_order` | 2 | polynomial_degree | heuristic - needs calibration |
| `min_torso` | 1.0 | pixel | heuristic - needs calibration |
| `min_segment` | 0.18 | torso | heuristic - needs calibration |
| `event_window` | 0.8 | s | heuristic - needs calibration |
| `follow_window` | 0.13 | s | heuristic - needs calibration |
| `chest_offset` | 0.3 | torso_below_shoulders | heuristic - needs calibration |
| `prep_distance` | 0.55 | torso | heuristic - needs calibration |
| `prep_elbow_offset` | 0.4 | torso | heuristic - needs calibration |
| `frontal_width` | 0.45 | torso | heuristic - needs calibration |
| `profile_width` | 0.4 | torso | heuristic - needs calibration |
| `release_angle` | 145.0 | degree | heuristic - needs calibration |
| `stance_equal_ratio` | 1.0 | ankle_to_shoulder_width_ratio | heuristic - needs calibration |
| `stance_width_tolerance` | 0.65 | ratio_deviation | heuristic - needs calibration |
| `prep_knee_max` | 170.0 | degree | heuristic - needs calibration |
| `arm_ascent_min` | 0.15 | torso | heuristic - needs calibration |
| `body_angle_min` | 150.0 | degree | heuristic - needs calibration |
| `event_excursion_min` | 0.3 | torso | heuristic - needs calibration |
