# E2 / E3: textbook traceability and observable limits

2026-11-09: all entry points accept `extras=None`. Feet support new E3 core `takeoff_both` (488) and noncore `jump_apex` (488,493). True release/apex timing stays B; force stays R; landing is diagnostic because 488-494 supplies no E3 landing-technique rule. Fadeaway remains allowed. See [14_events.md](14_events.md) for methods, all threshold guesses, both audit summaries and real failures.

Entry points: `src.rules.judge.judge` and `judge_e2_e3(kp2d, conf, fps, action)`.
One action per clip, COCO-17 pixels, image y down, upright fixed camera.

Source numbering is **LF-based**, matching `rg -n` and the audit. The textbook
contains embedded lone carriage returns: reproduce citations with
`Path(...).read_bytes().decode('utf-8').split('\n')`, not `read_text().splitlines()`.
Every returned check, error, evidence and unchecked record has `textbook_lines`.
Quality gates cite the technique they support; their numeric requirements are
engineering choices, not textbook prescriptions.

## Audit disposition

| Audit item | Resolution and source actually read |
|---|---|
| E2c contradiction, 471 | “Không gập được cổ tay và miết ngón tay theo bóng” is **H unknown**. No elbow angle or wrist height emits E2c. |
| NOT-IN-TEXTBOOK wrist-above-head penalty | Deleted. Wrist height cannot establish wrist flexion or correct release. |
| Separate E2 extension | `release_extension` uses `E2_extension`, justified by “Khi tay gần thẳng hết” (455), never E2c. |
| E2 rib-side elbows, 453 | `prep_elbows` measures lateral elbow-to-shoulder offset at chest-level arm preparation. The audit's claim that the former elbow-to-wrist offset at a forehead pose measured rib-side preparation was too generous. |
| E2 stance, 453/462 | Frontal shoulder-width stance added. Profile facing-relative leading-foot measurement is diagnostic; target-relative stance is **R unknown** without basket direction. |
| E2 ball 5cm from forehead, 454 | **B unknown**. Wrist-near-forehead only localizes a phase for elbow height, not ball position or 5cm distance. No cm-to-torso conversion asserted. |
| E2 force sequence / early extension, 455/467/476–479 | Projected knee→hip→elbow→wrist peaks retained with motion/segment/visibility gates. Early forearm cites 467, chain checks cite 455/477. |
| E3 preparation MISSING, 487 | Frontal stance width and profile knee flexion added. Flag knees too straight, never too bent. Waist-level ball preparation/path explicitly **B unknown**. |
| E3a contradiction, 496 | “Bóng ra tay không chính xác thường muộn”: late only. True release timing **B unknown**. Wrist-event lag is diagnostic with a one-sided `lag > apex_lag` indicator; no early/late wrist motion emits E3a. |
| E3c / fadeaway MISSING, 494/503 | Absolute image-x drift penalty removed. Forward lunge **R unknown** without calibrated facing/basket axis. Neither sign of image travel nor backward lean is penalized. No automatic fadeaway identification claimed. |
| E3 reduced extension, 502 | “không cần duỗi tay có bóng với biên độ lớn”: no E3 full-extension check or inherited E2b/c/d codes. Head-region arm raise is separate. |
| E3 coordination, 488/499 | **R unknown**. Disagree with audit praise for rigid E2 peak ordering: 488 says “Đồng thời với động tác bật nhảy”, not a knee→hip→elbow peak sequence. |
| E3 other details, 488/492–504 | Guide-hand departure, ground push, balance, preparation speed and ball/hand mechanics explicitly unknown with sensor-specific reasons. |

The audit's suggestion to invent an early-release warning is not adopted: line
496 names late release, while exact-apex timing (488/493) needs ball release.
A late wrist event does not prove late ball release. Profile nose direction
alone also cannot provide the calibrated target axis needed for signed drift.

## Method and verdict

Bounded short gaps are interpolated, valid runs smoothed with Savitzky–Golay,
then normalized by clip-median shoulder-midpoint to hip-midpoint length.
Long gaps, missing joints, foreshortening, ambiguous arm selection and boundary
events abstain. Width/view gates are heuristics, not camera calibration; 2D
cannot eliminate depth ambiguities.

E2 pose core (6): elbow height, prep elbow tuck, equal-width stance, final arm
extension, kinetic chain, early forearm. E3 pose core (3): prep knees,
equal-width stance, head-region arm raise. Ball/hand/context prerequisites stay
in fixed all-tier denominators. `apply_verdict` is unchanged: evaluated core
failure wins; otherwise minimum pose count, coverage and quality must pass.
DUNG means no evaluated proxy failed, never full certainty. Shared verdict YAML
owns policy thresholds. Local `coverage_threshold` is legacy/read-only policy
metadata, not used to override the shared policy.

`release_frame` is a historical final-arm event field, **not true release**.
E3 also needs supported hip rise/fall near it; otherwise its quality gate fails.
Hip x travel is diagnostic only. Unsupported actions have no technique checks
and return an explicit quality reason with KHONG_DU_DU_LIEU.

## Remaining unknown by tier

- **B:** ball hold and forehead/waist-to-head path, true release, trajectory,
  spin, secure hold, guide-hand departure and E3 apex timing.
- **H:** wrist flexion, finger opening/contact/roll and eye fixation; E2c stays H.
- **R:** target-relative leading foot/forward lunge, push/weight transfer,
  E3 force coordination, flight balance and tactical preparation time.
- **P:** view-dependent knees/stance/elbows and E2 motion sequence when support
  is insufficient. s001 chain is unknown because arm 6–8 is 0.15267 torso at
  frame 58, not because leg confidence is missing. s009 knees are view-limited.

## Guessed thresholds and validation

**Every numeric tolerance in `src/rules/thresholds.yaml` is guessed and marked
`heuristic - needs calibration`.** The exact complete list is appended below.
None is a textbook number. The ball–forehead 5cm (454) is not converted; printed
“750” (469) is not treated as a validated angle.

Tests: `tests/test_rules_e2.py`. Matching real exemplars s001/E2 and s009/E3
produce DUNG, no errors, pose coverage 4/6 and 2/3. Synthetic lowered shooting
elbow emits E2b. Regression tests cover both travel signs, early/late arm shifts,
wrist-only changes, missing/NaN/short input, coverage policy, sources and
scale/translation invariance. Other clips only check unsupported-action
abstention. This does not establish accuracy or measured >=90% fidelity.

Textbook caveats: line 488 gives a right-handed example (“Tay trái…tay phải”);
handedness is not hardcoded. Line 502 permits reduced extension; 503 permits
backward lean. These qualifications must survive future sensors.

Validation run (2026-11-09): the two owned test files pass **48 tests**.
The requested unmodified whole-suite command was attempted and stopped during
collection on three access-denied directories (`.test_tmp_dribble_move_20261109_b`,
`label_test_run_01`, `passing_pytest_50f091ae18ee486c99fd769cc2d80ee6`). An explicit
`pytest ... tests` run reached **515 passed, 2 skipped, 8 failed, 18 errors**:
the failures were layup expectations in `test_verdict.py`, and the setup errors
were temporary-directory permissions in `test_label_tools.py`, outside f1.
After three additional focused regressions were added, a full retry excluding
the three denied directories and using an explicit workspace basetemp again
reached the layup/setup issues, then cleanup itself failed with access denied
on that basetemp. No permission changes or other owners' code edits were made.
The final focused rerun passed all 48. The whole suite is **not green**.


## Complete local threshold inventory (all guessed)

| Key | Value | Unit | Source |
|---|---:|---|---|
| `confidence` | 0.6 | score | heuristic - needs calibration |
| `coverage_threshold` | 0.5 | fraction | heuristic - needs calibration |
| `valid_fraction` | 0.8 | fraction | heuristic - needs calibration |
| `min_duration` | 0.6 | s | heuristic - needs calibration |
| `max_gap` | 0.1 | s | heuristic - needs calibration |
| `smooth_window` | 0.17 | s | heuristic - needs calibration |
| `smooth_order` | 2 | polynomial_degree | heuristic - needs calibration |
| `min_torso` | 1.0 | pixel | heuristic - needs calibration |
| `min_segment` | 0.18 | torso | heuristic - needs calibration |
| `arm_margin` | 0.03 | torso | heuristic - needs calibration |
| `release_plateau` | 0.05 | torso | heuristic - needs calibration |
| `event_window` | 0.8 | s | heuristic - needs calibration |
| `follow_window` | 0.13 | s | heuristic - needs calibration |
| `forehead_offset` | 0.12 | torso_above_nose | heuristic - needs calibration |
| `set_distance` | 0.65 | torso | heuristic - needs calibration |
| `elbow_below` | 0.35 | torso | heuristic - needs calibration |
| `frontal_width` | 0.45 | torso | heuristic - needs calibration |
| `profile_width` | 0.4 | torso | heuristic - needs calibration |
| `profile_nose_offset` | 0.18 | torso | heuristic - needs calibration |
| `direction_consistency` | 0.9 | fraction | heuristic - needs calibration |
| `leading_foot` | 0.12 | torso | heuristic - needs calibration |
| `release_angle` | 145.0 | degree | heuristic - needs calibration |
| `chest_offset` | 0.3 | torso_below_shoulders | heuristic - needs calibration |
| `prep_distance` | 0.55 | torso | heuristic - needs calibration |
| `prep_elbow_offset` | 0.4 | torso | heuristic - needs calibration |
| `stance_equal_ratio` | 1.0 | ankle_to_shoulder_width_ratio | heuristic - needs calibration |
| `stance_width_tolerance` | 0.65 | ratio_deviation | heuristic - needs calibration |
| `prep_knee_max` | 170.0 | degree | heuristic - needs calibration |
| `overhead_margin` | -0.2 | torso_above_nose | heuristic - needs calibration |
| `angle_excursion` | 15.0 | degree | heuristic - needs calibration |
| `extension_speed` | 25.0 | degree_per_s | heuristic - needs calibration |
| `max_angular_speed` | 900.0 | degree_per_s | heuristic - needs calibration |
| `translation_speed` | 0.15 | torso_per_s | heuristic - needs calibration |
| `early_extension` | 0.15 | s | heuristic - needs calibration |
| `chain_reversal` | 0.15 | s | heuristic - needs calibration |
| `chain_lag` | 0.4 | s | heuristic - needs calibration |
| `jump_height` | 0.18 | torso | heuristic - needs calibration |
| `apex_lag` | 0.17 | s | heuristic - needs calibration |
