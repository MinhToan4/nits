# Added passing actions (f3)

Citation correction (f5): one-based LF bytes are used; standalone CRs are retained inside a line. Prior universal-newline citations were wrong. `TEXTBOOK_LINES` is the executable manifest; [11_citation_audit.md](11_citation_audit.md) records the changes.

`src/rules/passing_more.py` exports `judge_passing_more(kp2d, conf, fps, action)`, alias `judge`, and `SUPPORTED` for C2/C4/C8/C9. It uses the shared private pose engine in the owned `passing.py` with its own `passing_more_thresholds.yaml`. Import this module directly; dispatch in other agents' files was not edited.

Validated on synthetic only. No real clip for these actions exists in the supplied set. No accuracy or >=90% empirical fidelity claim is made. C9 is intentionally always KHONG_DU_DU_LIEU with this input: all of its defining criteria need other observations. C8 has only one evaluable P criterion (stance width), so a passing stance also remains KHONG_DU_DU_LIEU under the shared minimum-two-P-check policy; a failing evaluable stance still produces SAI.

## Audit implementation and source inconsistencies

- C2 MISSING now represented: shoulder-width preparation, flexed knees and arm extension are projected proxies; upper-abdomen ball location, arc/release, downward palms, even force/finger pressure, transfer, concealment and bounce placement have explicit B/H/R unknowns (physical lines 244?245, 251, 257?261).
- C2b copy-paste repaired semantically, not by editing source/taxonomy: physical line 256 ?Khi k?o b?ng v? th??ng b? r?i m?t b?ng ?nh h??ng ??n ??ng t?c ti?p theo.? is identical to catching line 202. The correction at 260 says ?hai tay d?ng l?c ??u, xoay c? tay, mi?t c?c ng?n tay ??u v?o b?ng?; line 261 adds fingers plus extension and leg/hip/trunk force. C2b is therefore `even_force_wrist_fingers`, H unknown with lines [256,260,261]. Wrist symmetry is NOT a measurement of equal force; no catching error is emitted for C2.
- C2 bounce text first says 1/3 between catcher and passer, then explicitly clarifies ?2/3 kho?ng c?ch t?i ng??i chuy?n, 1/3 kho?ng c?ch t?i ng??i b?t? (245). Interpret as two thirds from passer. It also allows bounce beside a distant defender's foot; no universal fixed ratio is applied without context.
- C4 MISSING now represented: stance is wider than shoulders (280), distinct from C2's shoulder-width range, and knees flexed; arm extension is a proxy (281/282). Waist ball position, thigh-path swing, backspin and relaxed finger grip are B/H unknown. Audit calls the forward step mandatory, but line 282 says ?Th??ng th?c hi?n chuy?n b?ng b?ng m?t b??c l?n tr??c? (usually). We disagree with making it mandatory and keep it R unknown. Line 278's 4?6 m is use context, not an arbitrary technique failure threshold. No invented metric-to-torso conversion is made.
- C8 MISSING now represented: near shoulder-width stance is P; low centre of gravity, fore-aft stance, chest ball preparation, lateral ball transfer, wrist flick, bounce about 2/3 from passer and left-step/right-pass fake each have explicit unknowns (339?340, 342?347). Unlike C2/C4, line 339 does not explicitly say knees flexed; no knee-angle failure is invented for C8. C8a coordination is R, C8b wrist/finger force order is H, C8c concealment is R.
- C9 MISSING now represented in full: underhand, behind-back and over-shoulder variants each have an unknown entry citing 350, 351, 352 respectively. Common concealment (348) is R; short strong hand/finger finish (349) is H. Wrist path alone does not show strong hand action. Over-shoulder passes may use either same-side or opposite shoulder (352); neither is penalised. No full arm-extension requirement is imposed on C9's short-motion variants.

Audit-to-source anchor mapping: C2 audit 174?189 -> physical 240?261; C4 202?206 -> 276?282; C8 229?235 -> 335?347; C9 235?240 -> 347?352. Exact per-check physical references are below.

## Measurement and verdict contract

Inputs are COCO-17 pixel positions `[T,17,2]`, confidence `[T,17]`, positive fps, image y downward, one complete caller-labelled action, one player, fixed upright camera. No action recognition is performed. The first hold interval is assumed to show preparation. This assumption must be satisfied by clip segmentation; the API cannot verify it from pose alone.

Coordinates are divided by median shoulder-midpoint to hip-midpoint length. Savitzky-Golay smoothing is applied independently to contiguous supported runs, never across NaNs or low confidence. Missing torso, short clips and degenerate scale abstain. Missing individual limbs leave their checks unknown. Inputs are copied. All outputs are finite JSON, including empty and NaN clips. Malformed shapes or invalid fps raise ValueError.

Evaluable P checks are deliberately few: approximate projected shoulder-width stance (frontal shoulder-width gate), preparation knee flexion (profile view, visible long stable leg segments; frontal/oblique flexion is unknown), C3 tucked elbows (frontal view), and arm extension near an interior maximum of projected arm reach (long stable arm segments and distinct motion). Both hands must extend in two-hand passes. A one-hand pass uses the uniquely larger radial-excursion arm; similar excursions abstain. This is an operational arm-selection assumption, not proof of ball possession. The support arm can fool it. There are no hand-shape or ball-force inferences.

Projection guards reject compressed segments and changing apparent limb lengths. They cannot prove that a static limb is in the image plane, detect every out-of-plane bend, or establish camera calibration. These measurements remain projected proxies conditional on an upright camera and visible approximately planar limbs. They are not biomechanical ground truth. Motion mainly in depth, ambiguous active arm, boundary motion, static trajectories and unsupported intervals make the dynamic check unknown. Do not interpret confidence scores as proof against foreshortening.

The shared `apply_verdict` in `src/rules/verdict.py` is used without overrides or edits. Any evaluable core failure gives SAI; otherwise DUNG requires its quality gate, at least two evaluated P checks and P coverage >=0.5. Those policy constants come from the unchanged shared policy YAML. DUNG means no evaluated proxy failed, never full technique certainty. B/H/R unknowns remain in `unchecked` and lower `coverage_all`. Every check, error, error evidence and unchecked entry carries `textbook_lines`. Lists use actual one-based physical lines in `docs/source_text/giao_trinh_bong_ro.txt`, not stale audit numbering.

## Complete registry and remaining unknowns by tier

| Action / check | Tier | Physical textbook lines | Implementation / remaining limitation |
|---|---|---|---|
| C2 / `stance_width` | P | 244 | Pose proxy, subject to confidence, projection and event guards described above |
| C2 / `knees_flexed` | P | 244 | Pose proxy, subject to confidence, projection and event guards described above |
| C2 / `stance_depth` | R | 244 | Fore-aft foot placement requires calibrated depth/target direction |
| C2 / `low_weight` | R | 244 | Low body centre of gravity is not directly measured by hip height in an uncalibrated image |
| C2 / `preparation_ball` | B | 244 | Need ball centre: upper abdomen C2, waist C4, chest C8 |
| C2 / `arm_extension` | P | 245 | Pose proxy, subject to confidence, projection and event guards described above |
| C2 / `wrist_down` | H | 245 | COCO-17 has wrists but no hand orientation, fingers, grip or force observations |
| C2 / `arc_and_release` | B | 245 | Need ball trajectory and release; wrist translation cannot establish ball path |
| C2 / `bounce_location` | B | 245, 257 | Need ball-floor bounce, passer/receiver and defender positions; 2/3 from passer (1/3 from receiver), with defender-dependent alternative |
| C2 / `weight_transfer` | R | 245 | Need target direction and body weight; no mandatory forward step |
| C2 / `concealment` (C2a) | R | 251, 258, 259 | Need defender viewpoint, fake and intended target |
| C2 / `even_force_wrist_fingers` (C2b) | H | 256, 260, 261 | Copy-pasted catch error is interpreted using correction: even two-hand force, wrist rotation and even finger pressure; pose cannot measure these |
| C4 / `stance_width` | P | 280 | Pose proxy, subject to confidence, projection and event guards described above |
| C4 / `knees_flexed` | P | 280 | Pose proxy, subject to confidence, projection and event guards described above |
| C4 / `stance_depth` | R | 280 | Fore-aft foot placement requires calibrated depth/target direction |
| C4 / `low_weight` | R | 280 | Low body centre of gravity is not directly measured by hip height in an uncalibrated image |
| C4 / `preparation_ball` | B | 280 | Need ball centre: upper abdomen C2, waist C4, chest C8 |
| C4 / `arm_extension` | P | 281, 282 | Pose proxy, subject to confidence, projection and event guards described above |
| C4 / `swing_along_thigh` | B | 281, 282 | Need ball hand/path and target direction to observe swing from rear thigh |
| C4 / `step_forward` | R | 282 | Text says usually one step (not mandatory); need foot-contact events and target direction |
| C4 / `backspin_height` | B | 282 | Ball spin and flight height need tracked ball and hand interaction |
| C4 / `grip` | H | 280 | COCO-17 has wrists but no hand orientation, fingers, grip or force observations |
| C4 / `use_distance` | R | 278 | 4-6 m describes use context, not a technique failure; metric court scale and receiver unavailable |
| C8 / `stance_width` | P | 339 | Pose proxy, subject to confidence, projection and event guards described above |
| C8 / `knees_flexed` | R | 339 | Low centre of gravity is prescribed, not specifically a knee angle; need supported body-weight model |
| C8 / `stance_depth` | R | 339 | Fore-aft foot placement requires calibrated depth/target direction |
| C8 / `low_weight` | R | 339 | Low body centre of gravity is not directly measured by hip height in an uncalibrated image |
| C8 / `preparation_ball` | B | 339 | Need ball centre: upper abdomen C2, waist C4, chest C8 |
| C8 / `wrist_snap` (C8b) | H | 340, 344 | COCO-17 has wrists but no hand orientation, fingers, grip or force observations |
| C8 / `lateral_transfer` | B | 340 | Need ball hand and court direction to identify transfer and lateral ball path |
| C8 / `bounce_location` | B | 344 | Need ball-floor bounce and passer/receiver locations: about 2/3 from passer |
| C8 / `coordination` (C8a) | R | 342, 343 | Need action phases and ball release; no invented full-body timing order |
| C8 / `concealment_fake` (C8c) | R | 340, 344, 345, 346, 347 | Left-step/right-pass fake needs foot contacts, target and defender context |
| C9 / `concealment` | R | 348 | Need defender viewpoint and intended direction; single-player pose cannot establish secrecy |
| C9 / `short_strong_hand_finish` | H | 349 | Short hand/finger motion and strong finish need hand landmarks and force; wrist displacement is not hand amplitude |
| C9 / `underhand_variant` | B | 350 | Need ball-bearing hand and receiver: cross in front of non-ball arm |
| C9 / `behind_back_variant` | R | 351 | Bent arm behind torso plus axial turn is depth-ambiguous in COCO-17; hand flick also unobserved |
| C9 / `over_shoulder_variant` | B | 352 | Need ball hand, receiver and release phase; either same-side or opposite shoulder allowed |


## Every guessed threshold

All entries in `passing_more_thresholds.yaml` use `source: heuristic - needs calibration`. They are operational guesses, not textbook numbers. C2 shoulder-width ratio is [0.75,1.25]; C4 wider-than-shoulder ratio must reach 1.30, with no invented upper limit. This deliberately keeps the meanings different. Actual centimetres, metres, ball bounce ratio and number of steps are not converted into pose-only failure thresholds when the needed observations or scale are absent. Shared policy constants are inherited unchanged from `verdict_thresholds.yaml`.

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

Synthetic tests cover each base without SAI; too-straight C2/C4 knees and C4 shoulder-width stance flip to the matching SAI proxy errors; too-wide C8 stance flips to its traceable stance error. C9 has no valid pose-only SAI perturbation, so tests instead require all three variants and common criteria to remain unknown. It would be dishonest to manufacture a skeleton-only C9 error. NaN/empty/short/confidence/foreshortening cases abstain, outputs are finite JSON, C2b remains H, and every check cites nonblank actual textbook lines.


Final run (2026-11-09):

- `D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider tests/test_rules_passing.py`: **65 passed**.
- `D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider tests/test_rules_passing_more.py`: **31 passed**.
- Required exact whole-suite command `D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider`: **collection stopped with 3 PermissionError errors** at `.test_tmp_dribble_move_20261109_b`, `label_test_run_01`, and `passing_pytest_50f091ae18ee486c99fd769cc2d80ee6`. No test-pass claim for that command.
- Diagnostic follow-up `D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider tests --ignore=tests/_pose_test_temp --tb=short`: **513 passed, 2 skipped, 8 failed, 18 errors**. All eight failures are in `tests/test_verdict.py`'s layup assertions (four E4 short/NaN total-P assertions, three real E4 DUNG assertions, one E4 perturbation baseline). The eighteen setup errors are label-tool tmp_path fixtures denied access to `C:\Users\toanm\AppData\Local\Temp\pytest-of-toanm`. No outside-ownership fix, permission change or application-control bypass was attempted. These concurrent-workspace results are not a clean full-suite result.


Final projection review added a regression for straight-looking frontal legs: knee flexion is unknown in frontal/oblique views, because sagittal bending may disappear in projection. Knee perturbation tests use the profile guard; stance-width tests use the frontal guard. These guards intentionally have a gap (profile <0.40 torso; frontal >=0.45 torso) where both are unknown. B1/B2 currently have at most one P check available in a given supported view and therefore cannot reach DUNG under the unchanged minimum-two-check policy. This conservative limitation is intentional.

Final targeted rerun after the projection guard and source-registry review: **96 passed** across the two owned test files (65 + 31). The diagnostic broader-suite counts above describe the earlier run, before the extra projection regression.
