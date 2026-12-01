# Passing and catching fidelity revision (f3)

2026-11-09: passing entry points accept `extras=None` and expose foot-event diagnostics when supplied. C1 (228) and E1 (435-436) prescribe push/weight transfer, not a mandatory forward step. Force/loading therefore remain unknown even with measured contacts; no step-in error is invented. See [14_events.md](14_events.md) for methods, all threshold guesses, both audit summaries and real failures.

Citation correction (f5): one-based LF bytes are used; standalone CRs are retained inside a line. Prior universal-newline citations were wrong. `TEXTBOOK_LINES` is the executable manifest; [11_citation_audit.md](11_citation_audit.md) records the changes.

`src/rules/passing.py`: `judge_passing(kp2d, conf, fps, action)` and `SUPPORTED` cover B1/B2/C1/C3/C5/C6/C7. Added actions are in [05_passing_more.md](05_passing_more.md).

Validated on synthetic only. There are no local labelled real passing/catching clips; the PLOS exemplars are shooting/dribbling actions and are not passing positives. No accuracy or >=90% empirical fidelity claim is made. All audited passing/catching criteria now have either a supported proxy or an explicit sensor-dependent unknown; this is traceability coverage, not measured technique fidelity.

## Audit fixes and disagreements

- C5b contradiction removed: deleted the 20-degree projected twist penalty. Physical line 288 requires ?nhanh ch?ng xoay ng??i v? h??ng chuy?n?; line 294 says ?xoay vai th?nh h?nh c?nh cung?; line 297 says ?T?p xoay vai v? chuy?n b?ng ?i.? Line 295 instead says ?th?n v?n v? ?? v? kh?ng chuy?n b?ng ???c?. The phrase describes an awkward/stiff twist with functional failure, not all axial rotation or a numeric angular limit. The text supplies no operational distinction or numeric threshold. C5b is R unknown, needing 3D, target direction, release and functional context. We agree with the audit contradiction, but do not adopt the audit's unsupported 30?50 degree biomechanical assertion.
- B1a corrected: hand/funnel/thumb shape is H unknown, never a wrist-reach-distance error. B1b and B2a/B2b are distinct B unknowns for the actual ball failures at lines 186, 200, 202. Generic wrist retreat cannot diagnose ball retention.
- B1/B2 omissions now explicit: preparation, incoming-ball direction, hand relaxation, contact-dependent yielding and chest recovery; B2 slight axial support turn and subsequent secure two-hand hold. Contact-aligned reach/give/pull are B unknown, not forced from arbitrary radius peaks.
- C3: added tucked-elbow proxy; forehead/ball distance remains B unknown. Removed above-nose wrist height and finish-at-shoulder constraints: line 268 says ball about 5 cm from forehead, not wrists above nose. Forward lean and coordination now have explicit phase/direction reasons; C3a range is B and C3b coordination is R. No bare error code `C3` is emitted. Normal prep says upright (268), while the correction adds backward-then-forward motion (275); no blanket backward-lean penalty is imposed.
- C1: removed mandatory forward step, arbitrary finish-height band, and speed-peak force chain. Line 228 says rear foot pushes, arms extend and body transfers toward pass; no required step or shoulder-level finish is stated. Grip, finger pressure, wrist rotation and force transfer are H/R unknown. Relative wrist travel is not wrist snap or force.
- C5: ball starts at chest then rises to shoulder (287?288), not initially at shoulder height. Stance width varies with distance (287); no mandatory step. Preparation/rotation/weight transfer are explicit unknowns.
- C6: ball starts at chest (302); removed low-wrist preparation/finish constraints. Backward swing, allowed slight trunk turn, opposite foot forward, support-hand security and stiff twisting now have honest B/H/R requirements (303, 309?315).
- C7: ball starts at chest (320); removed low-wrist constraints. Horizontal court-plane swing and axial rotation require calibration/depth; force order needs wrist/ball phase; accuracy needs receiver; concealment needs defender context. C7a?d remain separate unknowns, not an invented generic knee-trunk-elbow timing order.


## Measurement and verdict contract

Inputs are COCO-17 pixel positions `[T,17,2]`, confidence `[T,17]`, positive fps, image y downward, one complete caller-labelled action, one player, fixed upright camera. No action recognition is performed. The first hold interval is assumed to show preparation. This assumption must be satisfied by clip segmentation; the API cannot verify it from pose alone.

Coordinates are divided by median shoulder-midpoint to hip-midpoint length. Savitzky-Golay smoothing is applied independently to contiguous supported runs, never across NaNs or low confidence. Missing torso, short clips and degenerate scale abstain. Missing individual limbs leave their checks unknown. Inputs are copied. All outputs are finite JSON, including empty and NaN clips. Malformed shapes or invalid fps raise ValueError.

Evaluable P checks are deliberately few: approximate projected shoulder-width stance (frontal shoulder-width gate), preparation knee flexion (profile view, visible long stable leg segments; frontal/oblique flexion is unknown), C3 tucked elbows (frontal view), and arm extension near an interior maximum of projected arm reach (long stable arm segments and distinct motion). Both hands must extend in two-hand passes. A one-hand pass uses the uniquely larger radial-excursion arm; similar excursions abstain. This is an operational arm-selection assumption, not proof of ball possession. The support arm can fool it. There are no hand-shape or ball-force inferences.

Projection guards reject compressed segments and changing apparent limb lengths. They cannot prove that a static limb is in the image plane, detect every out-of-plane bend, or establish camera calibration. These measurements remain projected proxies conditional on an upright camera and visible approximately planar limbs. They are not biomechanical ground truth. Motion mainly in depth, ambiguous active arm, boundary motion, static trajectories and unsupported intervals make the dynamic check unknown. Do not interpret confidence scores as proof against foreshortening.

The shared `apply_verdict` in `src/rules/verdict.py` is used without overrides or edits. Any evaluable core failure gives SAI; otherwise DUNG requires its quality gate, at least two evaluated P checks and P coverage >=0.5. Those policy constants come from the unchanged shared policy YAML. DUNG means no evaluated proxy failed, never full technique certainty. B/H/R unknowns remain in `unchecked` and lower `coverage_all`. Every check, error, error evidence and unchecked entry carries `textbook_lines`. Lists use actual one-based physical lines in `docs/source_text/giao_trinh_bong_ro.txt`, not stale audit numbering.

## Complete criteria registry and remaining unknowns by tier

P rows are implemented projected checks. B needs ball observations, H needs hands/fingers/forces, R needs calibrated spatial context, foot-contact events, release or defender/receiver context. A later ball detector alone will not resolve every H/R requirement.

| Action / check | Tier | Physical textbook lines | Implementation / remaining limitation |
|---|---|---|---|
| B1 / `stance_width` | P | 177 | Pose proxy, subject to confidence, projection and event guards described above |
| B1 / `knees_flexed` | P | 177 | Pose proxy, subject to confidence, projection and event guards described above |
| B1 / `stance_depth` | R | 177 | Fore-aft foot placement needs calibrated target direction/depth |
| B1 / `hand_shape` (B1a) | H | 178, 184 | COCO-17 has wrists but no hand orientation, fingers, grip or force observations |
| B1 / `reach_toward_ball` | B | 178, 189 | needs ball detector (phase 2) |
| B1 / `give_and_pull` | B | 179, 189 | Need ball-contact timing to identify yielding and subsequent chest recovery |
| B1 / `ball_retention` (B1b) | B | 186 | needs ball detector (phase 2) |
| B1 / `face_ball` | B | 177 | needs ball detector (phase 2) |
| B2 / `stance_width` | P | 194 | Pose proxy, subject to confidence, projection and event guards described above |
| B2 / `knees_flexed` | P | 194 | Pose proxy, subject to confidence, projection and event guards described above |
| B2 / `stance_depth` | R | 194 | Fore-aft foot placement needs calibrated target direction/depth |
| B2 / `reach_toward_ball` | B | 195, 202 | needs ball detector (phase 2) |
| B2 / `hand_relaxed` | H | 195 | COCO-17 has wrists but no hand orientation, fingers, grip or force observations |
| B2 / `give_and_pull` | B | 195, 203, 204 | Need ball-contact timing and hand landmarks for yielding and pull to chest |
| B2 / `support_rotation` | R | 195 | Small axial turn toward catching hand needs 3D and identified ball hand |
| B2 / `two_hand_secure` | B | 196 | Need ball and finger contacts to verify two-hand security |
| B2 / `ball_drop_on_catch` (B2a) | B | 200 | needs ball detector (phase 2) |
| B2 / `ball_drop_on_pull` (B2b) | B | 202 | needs ball detector (phase 2) |
| B2 / `face_ball` | B | 194 | needs ball detector (phase 2) |
| C1 / `stance_width` | P | 226 | Pose proxy, subject to confidence, projection and event guards described above |
| C1 / `knees_flexed` | P | 226 | Pose proxy, subject to confidence, projection and event guards described above |
| C1 / `stance_depth` | R | 226 | Fore-aft foot placement needs calibrated target direction/depth |
| C1 / `arm_extension` | P | 228 | Pose proxy, subject to confidence, projection and event guards described above |
| C1 / `preparation_ball` | B | 227 | Ball must be at upper abdomen; wrist proximity alone does not establish this |
| C1 / `wrist_use_hold` (C1a) | H | 227, 228, 230 | COCO-17 has wrists but no hand orientation, fingers, grip or force observations |
| C1 / `coordination` (C1b) | R | 228, 233, 233, 234 | Pose speed peaks do not measure transfer of force or ball-release timing |
| C1 / `rear_foot_push` | R | 228 | Foot contact and push-off force are unavailable; a forward step is not required |
| C1 / `forward_transfer` | R | 228 | Target direction, body weight and release timing are unavailable |
| C1 / `gaze_target` | R | 226 | COCO face points do not measure gaze; intended target unavailable |
| C1 / `relaxed_preparation` | R | 227 | Muscular relaxation cannot be established from static arm position |
| C1 / `arm_arc` | B | 228 | Ball trajectory and release needed to locate the small preparatory arc |
| C6 / `knees_flexed` | P | 302 | Pose proxy, subject to confidence, projection and event guards described above |
| C6 / `stance_depth` | R | 302 | Fore-aft foot placement needs calibrated target direction/depth |
| C6 / `arm_extension` | P | 303, 313 | Pose proxy, subject to confidence, projection and event guards described above |
| C6 / `low_weight` | R | 302 | Body centre of gravity and supported weight cannot be inferred from image hip height |
| C6 / `preparation_ball` | B | 302 | Ball starts at chest, not below shoulder |
| C6 / `backswing` | B | 303 | Need ball hand and depth to distinguish backward travel along trunk |
| C6 / `wrist_support` (C6a) | H | 309, 312, 313 | COCO-17 has wrists but no hand orientation, fingers, grip or force observations |
| C6 / `awkward_twist` (C6b) | R | 303, 312, 315 | Some trunk turning is allowed; stiffness cannot be inferred from rotation magnitude |
| C6 / `opposite_foot_forward` | R | 314 | Need ball-holding hand and calibrated fore-aft foot depth |
| C7 / `stance_width` | P | 320 | Pose proxy, subject to confidence, projection and event guards described above |
| C7 / `knees_flexed` | P | 320 | Pose proxy, subject to confidence, projection and event guards described above |
| C7 / `stance_depth` | R | 320 | Fore-aft foot placement needs calibrated target direction/depth |
| C7 / `arm_extension` | P | 321, 331 | Pose proxy, subject to confidence, projection and event guards described above |
| C7 / `low_weight` | R | 320 | Body centre of gravity and supported weight cannot be inferred from image hip height |
| C7 / `wrist_finger_release` | H | 321 | COCO-17 has wrists but no hand orientation, fingers, grip or force observations |
| C7 / `preparation_ball` | B | 320 | Ball starts at chest; low wrist preparation is not prescribed |
| C7 / `horizontal_swing` | R | 321 | Parallel to court surface requires camera/ground calibration, not constant image y |
| C7 / `backswing_rotation` (C7a) | R | 321, 331 | Need ball hand, axial rotation and target direction |
| C7 / `force_order` (C7b) | H | 331, 331, 332 | Wrist snap timing requires hand landmarks and ball release |
| C7 / `accuracy` (C7c) | B | 332, 332 | Need ball and intended receiver |
| C7 / `concealment` (C7d) | R | 322, 332, 332 | Need defender viewpoint, fake and intended target |
| C3 / `elbows_tucked` | P | 268 | Pose proxy, subject to confidence, projection and event guards described above |
| C3 / `arm_extension` | P | 269 | Pose proxy, subject to confidence, projection and event guards described above |
| C3 / `overhead_ball` | B | 268 | Need ball centre and calibrated centimetres: ball is about 5 cm from forehead, not above nose |
| C3 / `upright_preparation` | R | 268 | Uncalibrated camera roll/tilt prevents absolute upright judgment |
| C3 / `forward_lean` | R | 269, 275 | Need known target direction and release phase; wrist travel does not establish either |
| C3 / `wrist_fingers` | H | 269, 274 | COCO-17 has wrists but no hand orientation, fingers, grip or force observations |
| C3 / `distance` (C3a) | B | 272 | Ball range and receiver position unavailable |
| C3 / `coordination` (C3b) | R | 274, 275 | Need release timing and movement context; no arbitrary knee-trunk peak order |
| C3 / `stance_depth` | R | 268 | Parallel or fore-aft stance allowed; target plane unavailable |
| C5 / `arm_extension` | P | 288 | Pose proxy, subject to confidence, projection and event guards described above |
| C5 / `preparation_ball` | B | 287, 288 | Ball starts at chest then rises to shoulder; wrists cannot identify ball position |
| C5 / `rotation_toward_target` | R | 288, 294, 297 | Axial rotation toward target is REQUIRED; need 3D and target direction |
| C5 / `awkward_twist` (C5b) | R | 295, 295, 296, 297 | Text says stiff/awkward twisting prevents the pass; axial angle alone cannot establish dysfunction |
| C5 / `coordination` (C5a) | R | 288, 293, 293 | Need release/force observations; pose speed peaks do not establish force transfer |
| C5 / `wrist_fingers` | H | 288 | COCO-17 has wrists but no hand orientation, fingers, grip or force observations |
| C5 / `forward_transfer` | R | 288 | Need target direction, release phase and weight transfer |
| C5 / `winding_motion` | R | 288 | Backward lean then elbow from back to front needs target depth and release phase |
| C5 / `stance` | R | 287 | Width explicitly varies with distance; no fixed width or mandatory step |


## Every guessed threshold

Every entry in `passing_thresholds.yaml` has `value`, `unit`, and `source: heuristic - needs calibration`. The textbook supplies qualitative criteria, not these numerical tolerances. These are all guessed operational tolerances; none is attributed to the textbook. Torso normalization uses measured median torso pixels and assumes the image-plane torso length is a usable reference, not an anatomical centimetre conversion. No conversion of the textbook's 5 cm to torso units is attempted without body scale. The wider-stance entry is shared-engine configuration used only for C4 in the added module; no unused maximum-width penalty is applied.

| Guessed threshold | Value | Unit |
|---|---:|---|
| `confidence` | 0.6 | score |
| `min_frames` | 5 | frames |
| `min_duration` | 0.8 | s |
| `min_torso` | 1.0 | pixel |
| `min_segment` | 0.3 | torso |
| `segment_ratio` | 1.5 | ratio |
| `smooth_min_frames` | 3 | frames |
| `smooth_polyorder` | 2 | polynomial_degree |
| `smooth_window` | 0.13 | s |
| `hold_window` | 0.15 | s |
| `motion` | 0.15 | torso |
| `arm_margin` | 0.12 | torso |
| `extension` | 145.0 | degree |
| `frontal_width` | 0.45 | torso |
| `stance_min` | 0.75 | shoulder_width |
| `stance_max` | 1.25 | shoulder_width |
| `wide_stance_min` | 1.3 | shoulder_width |
| `knee_max` | 165.0 | degree |
| `elbow_tuck_max` | 0.35 | torso |
| `profile_width` | 0.4 | torso |

## Validation

Synthetic tests cover correct inputs without SAI, actual perturbation failures for too-straight knees, bent passing arms, C3 elbows spread away from armpits, exact failure codes and source lines; sensor-only catching errors stay unknown. They also cover NaN/empty/short/low-confidence inputs, partial occlusion, low coverage, finite JSON, input immutability, mirrored/scaled/translated coordinates and shared failure precedence. C5 rotation is never directly penalised. No real passing validation or accuracy estimate exists.


Final run (2026-11-09):

- `D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider tests/test_rules_passing.py`: **65 passed**.
- `D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider tests/test_rules_passing_more.py`: **31 passed**.
- Required exact whole-suite command `D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider`: **collection stopped with 3 PermissionError errors** at `.test_tmp_dribble_move_20261109_b`, `label_test_run_01`, and `passing_pytest_50f091ae18ee486c99fd769cc2d80ee6`. No test-pass claim for that command.
- Diagnostic follow-up `D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider tests --ignore=tests/_pose_test_temp --tb=short`: **513 passed, 2 skipped, 8 failed, 18 errors**. All eight failures are in `tests/test_verdict.py`'s layup assertions (four E4 short/NaN total-P assertions, three real E4 DUNG assertions, one E4 perturbation baseline). The eighteen setup errors are label-tool tmp_path fixtures denied access to `C:\Users\toanm\AppData\Local\Temp\pytest-of-toanm`. No outside-ownership fix, permission change or application-control bypass was attempted. These concurrent-workspace results are not a clean full-suite result.


Final projection review added a regression for straight-looking frontal legs: knee flexion is unknown in frontal/oblique views, because sagittal bending may disappear in projection. Knee perturbation tests use the profile guard; stance-width tests use the frontal guard. These guards intentionally have a gap (profile <0.40 torso; frontal >=0.45 torso) where both are unknown. B1/B2 currently have at most one P check available in a given supported view and therefore cannot reach DUNG under the unchanged minimum-two-check policy. This conservative limitation is intentional.

Final targeted rerun after the projection guard and source-registry review: **96 passed** across the two owned test files (65 + 31). The diagnostic broader-suite counts above describe the earlier run, before the extra projection regression.
