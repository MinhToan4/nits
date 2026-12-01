# Steals, knockaways and interception: H1-H6

Entry point: `src.rules.steal.judge_steal(kp2d, conf, fps, action)`; module-level
SUPPORTED contains H1-H6 Vietnamese names. Not registered in shared routers,
which are outside this task's ownership. Uses the shared apply_verdict policy.

Validated on synthetic only. No real steal/knockaway/interception clip exists
in the provided exemplars. No accuracy or >=90% fidelity claim is justified.
A complete, correctly segmented action clip and fixed upright camera are
required for absence-of-step/advance and return-to-start observations.

## Audit implementation and traceability

All six formerly MISSING H action rows in docs/10_traceability.md now have
explicit specifications and sensor limitations. Every check/error/unchecked
item, including short/NaN exits, carries source textbook_lines. Line numbers
follow LF boundaries (`rg -n`); bare CR inside the file does not create a new
number. The textbook was read directly, not reconstructed from audit summaries.

| Action / source | Pose implementation | Explicit UNKNOWN requirements |
|---|---|---|
| H1 pull-back, 665/667 | Positive-only body_turn screen: consistent projected shoulder AND hip width change with stable torso length. Reports projected travel and width range. No failure for an absent turn signal: turning in depth can be invisible. | B: actual pull toward self and horizontal ball spin. H: grip, one hand above/one below ball. R: simultaneous turn/pull event, standing before opponent, foul/contact. |
| H2 push-out, 669 | Stable-profile forward ankle excursion, BOTH wrists advancing in facing direction (includes body travel), and hip advance/lunge. | B: two hands actually holding/pushing ball. R: approach from behind, step beside ball-handler, correct anatomical order conditional on opponent side, simultaneous push/contact and legal interaction. No opponent distance inferred. |
| H3 knock from two hands, 674/676 | Stable-profile forward step; straight elbow at maximum forward reach; at least one bent knee at that pose event; ankle return near start after a visible step. | B: striking toward the actual ball, brief/abrupt ball knock, direction from front OR below. H: finger pressure. R: opponent catch timing, approach proximity and no collision. Wrist maxima are NOT catch events. |
| H4 dribbling knockaway, 681/684 | No mandatory standalone pose criterion is in these paragraphs. Reports only general projected travel/width diagnostics when observable. | R: near hand relative to opponent, side vs behind variant, opponent's drive onset. B: ball just rising from floor. |
| H5 shot block, 688 | No generic arm-height or jump-height rule invented. | B: direct ball contact and placement beside/above ball. H: hand flexion. R: shot timing and avoiding illegal contact. |
| H6 interception, 694/695 | General projected body travel diagnostic only. No invented absolute minimum speed or arm spread. | R: maximum acceleration relative to capability, overtaking opponent toward incoming ball, shoulder/two-hand shield, conditional side lean near opponent, no collision. B: possession then immediate dribble. |

Local error IDs are H2_step/reach/lunge and H3_step/reach/knee/return. These
identify qualitative pose requirements, not new textbook foul/error names.
No contact, wrong ball timing, possession, distance or ball rotation error is
emitted from unrelated pose features. No H1 failure is inferred from absent
projection change. H4-H6 currently always abstain under the shared minimum
measurable-pose policy; H1 also abstains because at most one P check is measurable.

Disagreement with audit summary: row H3 compresses the technique to upward
striking. Line 676 permits front OR below, then recommends primarily below-up.
Consequently a horizontal/front reach is an allowed variant and has a regression
fixture. The module never imposes an upward-only wrist trajectory. Textbook
correctness takes priority over the shortened taxonomy/audit wording.

## Measurement and limits

COCO-17 shapes and positive finite fps are validated. Short clips and nonfinite
coordinates/confidence return unknowns, not exceptions. Savitzky-Golay smoothing
runs only within each joint's confident contiguous intervals. Clip-median
shoulder-to-hip midpoint distance L normalizes pixels. The input is copied.
Only complete, stable profile projections with consistent nose-ear facing
sign permit H2/H3 temporal decisions; changes in face direction, missing torso,
zoom/scale variation and ambiguous frontal/depth motion abstain. Full limb
support is required for temporal step/reach observations, never filled across gaps.

H2 wrist advance is measured in the image-facing direction, including trunk
travel; it does not require an invented elbow-extension sequence. H3 selects
maximum forward wrist reach as a pose-only event and evaluates the reaching
arm if projected upper/lower arm segments are long enough. Knee segments are
also screened against foreshortening. This does not verify reach toward the
ball or the identity of the contacting hand. Profile projected angle/step
screens remain susceptible to projection, tracking error, clothing occlusion
and an incorrectly segmented action. No force, 3D turn angle or collision
estimation is claimed. H1 projection change is one-sided evidence under the
fixed-camera assumption, never a reconstruction of axial rotation.

All core criteria and their B/H/R dependencies remain fixed per action. Unknown
B/H/R items lower coverage_all and evidence level. DUNG is possible for visible
H2/H3 pose observations only; it never asserts a legal or successful steal.
No verdict.py changes or local policy overrides were made. Every error carries
value/unit/provenance via its threshold and source lines at both top level and
in evidence. General diagnostics are measurements, not additional checks.

## Numeric thresholds: complete inventory

ALL numbers below are `heuristic - needs calibration`, not textbook numbers.
No quantitative steal limits were found in lines 664-697. No torso conversion
from cm or guessed human limb proportion is used.

Validation: 152 combined defense/steal focused tests passed. Root full-suite
collection was blocked by three inaccessible temporary directories. Running
the suite under `tests` reached 514 passed, 2 skipped, 8 unowned layup/verdict
failures and 18 label-tool setup permission errors. No unrelated files were
changed to make those checks pass.

| YAML key | Value | Unit |
|---|---:|---|
| confidence | 0.6 | score |
| valid_fraction | 0.8 | fraction |
| min_duration | 0.6 | s |
| smooth_window | 0.17 | s |
| smooth_order | 2 | polynomial_degree |
| min_torso | 1.0 | pixel |
| profile_width | 0.3 | torso |
| profile_face_offset | 0.15 | torso |
| scale_variation | 0.15 | fraction_of_median_torso |
| min_segment | 0.2 | torso |
| step | 0.2 | torso |
| reach | 0.2 | torso |
| lunge | 0.2 | torso |
| return | 0.2 | torso |
| elbow_extension | 150.0 | degree |
| knee | 170.0 | degree |
| turn_projection | 0.2 | torso |
