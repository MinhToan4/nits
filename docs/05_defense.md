# Defense: G1-G5 and I1-I4

2026-11-09: `judge_defense(..., extras=None)` accepts Halpe26 feet. Contact sequences, supported foot clearance, heel raise, parallel axes and frontal lateral-order/crossing proxies use the shared detector. No separable contact onsets means unknown step sequence. Intended I1 height still needs the caller-supplied existing subtype action; feet do not identify intent. No heel-click prohibition is invented. See [14_events.md](14_events.md) for methods, all threshold guesses, both audit summaries and real failures.

Entry point: `src.rules.defense.judge_defense(kp2d, conf, fps, action)`.
`SUPPORTED` also exposes I1_HIGH, I1_MEDIUM and I1_LOW. The caller labels the
action; plain I1 permits all three heights and never guesses a target subtype.

Validated on synthetic only. There is no real defense clip available; the PLOS
shooting clips are not defense validation. No accuracy or >=90% fidelity result
has been established. Implemented traceability does not measure accuracy.

## Audit disposition (docs/10_traceability.md)

All line references mean LF-delimited physical lines of the source file, as
reported by `rg -n`. Some lines contain additional bare CR characters: splitting
on every CR changes the numbers and must not be used to resolve these citations.
Every output check, error, error evidence and unchecked entry has textbook_lines,
including early exits. No audit file or shared rule/verdict file was edited.

| Audit item / action | Disposition and source lines |
|---|---|
| Contradiction 6: G1, G4, G5, I1_HIGH/MEDIUM, I2 opposite arm omitted | Fixed. One wrist raised AND the other outward, with either anatomical assignment allowed. G1/G4/G5/I2 require the other wrist near shoulder height, allowing a small slant; I1_HIGH/MEDIUM require it below shoulder. Lines 630, 654, 662, 706, 713, 715, 734. Both raised hands do not pass. Front-foot/raised-arm pairing is separately R unknown. |
| Contradiction 7: equal vs wider stance width | Fixed. G1/I1_HIGH use [0.85,1.15] shoulder widths; G2/G3/I1_MEDIUM require >=1.2. The tolerance gap is heuristic, not textbook numbers. Lines 630, 639, 646, 713, 715. No invented maximum width for wider stances. |
| Contradiction 9: frontal knee always unknown | Fixed partly: visible bending of BOTH nondegenerate legs may pass a conservative projected-bend screen. Straight frontal projections remain unknown; they do not prove straight sagittal knees. Profile angles can pass/fail. Lines 630, 639, 644, 646, 713-717, 742. No invented anthropometric standing-height baseline. |
| Contradiction 10 / NOT-IN-TEXTBOOK crossing prohibition | Deleted check, error path, threshold, core denominator and display name. Lines 646-662 contain no crossing prohibition. An ankle swap cannot produce a cross error. |
| G3 initial posture / stance | Bent-knee observation, G2-derived frontal width and support proxy. Parallel feet and eye gaze remain unknown (646). |
| G3 push-off / lead-follow / weight transfer | Explicit R step_sequence unknown (647), not inferred from ankle peaks. |
| G3 low posture, no bob, no high foot lift | Profile/visible frontal knee observation; stable-view hip-to-ankle bob proxy (658); foot_lift explicitly R unknown. |
| G3a unbalanced / slow slide | Support and bob failures use broad G3a; reaction_speed R unknown (658-659). No standalone absolute-speed diagnosis. |
| Missing G3b direction-change delay | Explicit reaction_speed R unknown: no opponent direction-change stimulus (658-659). Never emit an unobserved failure. |
| G3c coordination | Moving-side hand-down observation (661); body order changes, stationary motion, gaps or unsupported view abstain. |
| G1 stance, G2 stance | Distinct widths, bent-knee screen, support proxy, arms where specified (630,639). Heel raise/contact and foot orientation unknown; slight forward trunk lean explicitly unknown. |
| G4/G5 slide | Both arm roles fixed (654,662); posture/bob screen (644,658). Exact steps, foot contacts, push-off surfaces and heel/sole geometry stay unknown (654,656). |
| I1 high / medium / low | Distinct height ceilings and high/medium widths. Low requires both arms outward/down (713-717). Plain I1 leaves subtype-specific hands/width unknown. |
| Missing I1 speed / general I1 errors | reaction_speed and initiative explicitly R unknown (748-753); support remains a proxy, not observed success in stopping a drive. |
| I2 shot defense | Both arm roles fixed; front-foot pairing, opponent, textbook 1-2 step distance, and small adjustment contacts unknown (706,734). |
| I3 dribble defense | Both arms outward/down, parallel feet unknown (738). No inherited width target: 738 states no numeric/lateral width. |
| I4 drive defense | Low knee screen and BOTH arms outward/down now checked; support proxy. Gaze, opponent intent, tactical slide choice unknown (742,748-753). |

## Measurement, uncertainty and verdict

Input is COCO-17 [T,17,2] pixel coordinates, [T,17] confidence, positive finite
fps. Fixed upright camera, consistent anatomical labels and one tracked player
are prerequisites. Invalid shapes/fps raise ValueError. Empty/short/NaN/low
confidence clips return unknowns. Savitzky-Golay filtering runs separately in
contiguous confident joint intervals, without filling gaps. Coordinates divide
by median shoulder-midpoint to hip-midpoint length L. Frontal/profile screens
use projected shoulder width and, for profile, consistent face displacement.
These are heuristics, not calibrated camera reconstruction.

Profile knee value is mean projected knee angle, gated by visible segment
lengths. High/medium/low ceilings are 175/160/145 degrees, respectively. Frontal
positive-only evidence uses the larger angle (both legs must visibly bend enough).
A frontal straight-looking leg may actually bend in depth; do not turn that
unknown into SAI. Projected bending does not recover sagittal flexion; valgus,
view angle and pose errors can confound it. No population leg/torso ratio or
standing-height estimate is substituted for an unavailable personal baseline.

Support is shoulder-midpoint position relative to the horizontal ankle interval,
not actual center of mass or dynamic balance. Bob is the 90th minus 10th
percentile hip-to-ankle height, with full temporal support and stable torso scale.
Whole-body vertical translation cancels; moving feet, camera rotation and
perspective remain confounds. Error frame for bob begins an aggregate interval,
not a localized contact. Step segments are candidate projected ankle excursions,
never contact/push-off times or verified steps. Arms use outward direction
relative to anatomical shoulder order, not absolute wrist offset. A pattern
error's value is boolean_pattern_satisfied; its evidence lists all YAML
requirements, rather than claiming that this boolean is a physical arm height.

Core set remains knee, width, balance, hands and foot_alignment; slides add bob
and step_sequence. step_sequence is R, other core checks P. Unknowns stay in
fixed denominators. No cross criterion remains. No subtype-specific width is
invented for I1, I1_LOW, I2-I4 or G4/G5: width is unknown there.
`apply_verdict` is the sole policy, with no local overrides: any measured core
failure gives SAI; DUNG needs its quality gate, minimum measurable P count and
coverage_P threshold. DUNG means no evaluated proxy failed, not complete technique.
`coverage_all` retains sensor/context unknowns and limits the evidence label.
Legacy YAML coverage is inactive; see shared verdict YAML for active policy.

Remaining UNKNOWN tiers:

- P: foreshortened/ambiguous knees, widths and support; occluded arms; exact foot
  orientation; slight sagittal trunk lean; unspecified I1 subtype requirements.
- R: front-foot/arm pairing, foot contact/heel lift and step sequencing, gaze,
  opponent location, reaction delay, stopping success, initiative and I2 distance.
- B/H: no separate defense ball/hand-contact criterion is scored. Any future
  contest/contact evaluation requires the ball and hand/event sensors.

Textbook inconsistencies: line 638 labels the next subsection front/back again,
but line 639 explicitly describes parallel feet; follow the body text. Line 709
allows parallel feet at shoulder width, while the G2 basic stance at 639 says
wider than shoulders. Keep those contexts distinct instead of claiming all
parallel defensive stances must be wider. I2 at 734 says sideways arm; general
shot defense at 706 adds a slight downward slant. The I2 implementation allows
horizontal or slightly slanted placement, preserving the specific 734 variant.

## Numeric thresholds: complete inventory

Every entry below is a guess with source `heuristic - needs calibration`.
Qualitative textbook wording justifies the direction, never these numbers.
No cm-to-torso conversion or hidden body-proportion assumption was introduced.

Validation on this workspace: the combined defense/steal focused run passed
152 tests. The requested root full-suite command stopped on three inaccessible
temporary directories. A follow-up run scoped to `tests` reached 514 passed,
2 skipped, 8 failed and 18 setup errors: failures were in the unowned
test_verdict.py layup expectations; setup errors were label-tool temporary
directory permissions. Those files/directories were left untouched.

| YAML key | Value | Unit |
|---|---:|---|
| confidence | 0.6 | score |
| coverage | 0.6 | fraction |
| valid_fraction | 0.8 | fraction |
| min_duration | 0.6 | s |
| smooth_window | 0.17 | s |
| smooth_order | 2 | polynomial_degree |
| min_torso | 1.0 | pixel |
| min_segment | 0.2 | torso |
| frontal_width | 0.5 | torso |
| profile_width | 0.3 | torso |
| profile_face_offset | 0.15 | torso |
| orientation_consistency | 0.9 | fraction |
| scale_variation | 0.15 | fraction_of_median_torso |
| knee_high | 175.0 | degree |
| knee_medium | 160.0 | degree |
| knee_low | 145.0 | degree |
| balance_margin | 0.4 | torso |
| hand_up | 0.05 | torso_above_shoulder |
| hand_spread | 0.3 | torso_lateral_to_shoulder |
| hand_down | 0.1 | torso_below_shoulder |
| hand_side_height | 0.5 | torso_vertical_from_shoulder |
| bob | 0.25 | torso |
| failure_duration | 0.12 | s |
| motion_speed | 0.15 | torso_per_s |
| step_prominence | 0.12 | torso |
| step_distance | 0.25 | s |
| quantile_low | 0.1 | fraction |
| quantile_high | 0.9 | fraction |
| width_equal_min | 0.85 | shoulder_width |
| width_equal_max | 1.15 | shoulder_width |
| width_wider_min | 1.2 | shoulder_width |
