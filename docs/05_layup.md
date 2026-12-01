# Layup and individual-drive regression repair (f5)

2026-11-09: the API also accepts `extras=None` with Halpe26 `feet`/`feet_conf`. Supplied feet supersede contact-dependent ankle proxies; an unreliable floor makes those checks unknown. Step count, airborne gather and step geometry are B because possession needs independent ball events. E4 thigh lowering is P via a labelled wrist proxy, giving E4 six fixed P core prerequisites. See [14_events.md](14_events.md) for methods, all threshold guesses, both audit summaries and real failures.

API: `judge_layup(kp2d, conf, fps, action, *, events=None)` (alias `judge`).
Supported: E4-E9/F1-F2; COCO-17 pixels, confidence, positive fps, fixed upright camera, image y downward, one caller-labelled action. Supported runs are Savitzky-Golay smoothed independently and normalized by median torso length; gaps are not bridged.

## Correct source convention

Citations count physical LF bytes in the UTF-8 source, retaining standalone CRs inside each LF line. Universal-newline reading changes the indices and caused the regression. E4 is 506-536, E5 537-551, E6 552-562, E7 563-571, E8 572-582, E9 583-592, and F 593-623. The former claim that audit 510 meant source 756 was incorrect. See [11_citation_audit.md](11_citation_audit.md) for every corrected line and final manifest counts.

All eight rule modules expose `TEXTBOOK_LINES`. Evaluated checks, errors and error evidence carry citations; unknown quality diagnostics may have no textbook clause and never fail. The permanent guard checks action ranges, nonblank/substantive text, emitted evaluated checks, error consistency and 25 manually verified topics. It explicitly rejects the reported bad E4 citations. A source LF line may contain both a heading and a substantive table clause separated by CR; only the latter justifies a check.

## Restored E4/E5/E6 core

Five fixed P criteria are available without ball release or annotated contacts. This does not promise five evaluations on every clip.

| Check | Textbook justification | Observation and limit |
|---|---|---|
| `knee_drive` | 511; E5 inherits via 541, E6 via 556 | Swing thigh vertical hip-knee difference during the ascent, with angle to image horizontal also reported. Requires known/candidate side, visible segment and profile projection. A candidate preceding a renewed hip descent is phase-ambiguous, not a failure. |
| `hang_time` | 522; 541 or 556 | Supported hip rises then falls about an interior peak. Pose mode measures vertical excursion, not contact-defined flight duration. |
| `arm_raise` | E4 512; E5 541/548; E6 556/561 | Supported elbow AND wrist reach shoulder level or higher near hip peak. Both arms for E6. It establishes high arm posture, not true ball release. |
| `landing` | 513, inherited via 541/556 | Similar ankle heights during early descent after supported hip recovery. This is rough bilateral landing posture, not simultaneous touchdown or loading. |
| `takeoff_foot` | 510-511, inherited via 541/556 | Last ankle to depart a supported image-height ground plateau before peak. Distinct departure ordering and continuous ankle tracks required; otherwise unknown. No foot contacts are fabricated. |

The numeric tolerances are heuristic. Image horizontal assumes upright camera/approximately planar motion; torso units are projected ratios, not centimetres. No physical unit conversion is invented. Existing independent gather/release/contact checks remain available; exact step count, release versus apex, release versus thigh lowering, and heel/forefoot pressure remain sensor-dependent. E6 uses explicit `approach_side`, never a dominant-hand guess from two-handed arm heights.

`apply_verdict` is unchanged, without overrides: any evaluated core failure gives SAI; DUNG additionally requires supported input, the shared minimum evaluable P checks and P coverage threshold. DUNG means no evaluated check failed, not full technique certainty. The P denominator stays five even with short/NaN or missing pose. E7/E8/E9/F1/F2 retain their conservative existing event prerequisites and may abstain.

## Actual real-clip measurements

Values below are torso normalized. P coverage is 3/5 = 0.6 in all three clips; no errors. Arm height is the larger of elbow/wrist below shoulder (negative means above). The apex neighbourhood permits a nearby supported frame, without calling it a release.

| Clip | Verdict | Hip rise / fall | High arm | Ankle height difference | Remaining P unknown |
|---|---|---|---|---|---|
| s003 | DUNG | 1.859358 / 2.153334 | -0.778650 | 0.026192 | thigh; takeoff leg |
| s006 | DUNG | 1.141592 / 1.145751 | -0.429816 | 0.018888 | thigh; takeoff leg |
| s008 | DUNG | 1.243576 / 1.855496 | -0.630657 | 0.032073 | thigh; takeoff leg |

s003/s008: no supported profile swing thigh in the ascent; ankle gaps prevent departure ordering. s006: the candidate thigh vertical difference is 0.289775 torso (24.401149 degrees), exceeding the unchanged 0.25 torso tolerance. However, between that candidate and the hip apex the hip descends again by 0.134097 torso, exceeding the existing 0.12 phase-displacement tolerance. It may be a preceding running bound rather than the shot swing. `knee_drive` is UNKNOWN, explicitly not PASS; the observed values are preserved in metrics. Its ankle departure ordering is also ambiguous. Neither tolerance was widened. This phase gate is itself heuristic and needs labelled calibration.

## Remaining UNKNOWN by tier

- P: missing/low-confidence landmarks; ambiguous shooting side; foreshortened thigh or non-profile view; interrupted ascent phase; ankle plateau/order ambiguity; incomplete rise/fall. Confidence does not prove geometric reliability.
- B: last-dribble strength, ball path, gather/catch security, guide-hand ball contact, true release and backboard hit.
- H: palm orientation, fingers, hand/wrist rotation, flick and applied force; COCO-17 has none of those landmarks.
- R: contact counts and foot surfaces/pressure, contact-defined flight and landing, independently timed ball events, court/basket/defender bearing, deception and drive context.

Audit reconciliation for this task: E4 horizontal thigh (511), apex/elbow lift (512), landing (513), E5 footwork inheritance/high arm (541/548), E6 inherited footwork/high arms (556/561) are restored as partial P observations. Ball/hand/contact clauses remain explicit unknowns. E2/E3, E1, G/I and H citations already used LF numbers and were reread/verified; redundant/heading fallbacks were removed or centralized. A/B/C/D and E4-F2 universal-newline indices were corrected. No fresh re-audit of all 289 criteria or >=90% fidelity/accuracy claim is made.

Textbook issues retained honestly: E4 line 512 describes the highest point while 513 describes release just before descending; this is a qualitative apex neighbourhood, not an exact frame. E6 explicitly inherits one-hand footwork despite using two hands, so approach side must be supplied. C2b repeats a catching error; correction clauses are about even hand force. G's second stance heading repeats front/back while body line 639 says parallel. D3 describes angle to vertical inconsistently with the final near-vertical/slow statement; no invented numerical fix is imposed.

## Tests and changed expectations

`test_verdict.py` now checks a fixed five-P denominator on missing input, three or more real-clip P evaluations, unknown true release/lean without events, and sustained lowered arms causing E4b. The obsolete exact two-proxy coverage ratio and unconditional wrist-inferred release/lean test were removed. Existing layup tests now expect useful pose evidence without ball events and canonical E5 citation 541. Added pose-only E4/E5/E6 controls flip thigh/takeoff faults to their action-specific `a` error; asymmetric landing produces E4a. Base input does not produce SAI; low coverage, short/NaN, and invariance are covered. A specific test preserves the s006 unknown versus pass distinction.

E4 validated with three local correct-form exemplars and synthetic perturbations. E5/E6/E7/E8/F1/F2: validated on synthetic only. E9 local clips have no reliable release/contact evidence and abstain. No error-labelled real dataset or accuracy estimate exists.

The full required suite passes; exact final counts are in [11_citation_audit.md](11_citation_audit.md). `pytest.ini` excludes only the named unreadable old temporary directories. Label-tool tests create ordinary workspace-local temporary directories and verify their exact parent before cleanup. No access control changes or deletion of old directories occurred.

## Every threshold still guessed

All heuristic rows below are guesses needing calibration, including prior tolerances reused for phase/view gates. New rows: `thigh_visible_fraction`, `landing_height`, `landing_pose_window`, `ankle_plateau_window`, `ankle_plateau_min`, `ankle_order_margin`. Existing `low_margin` is also used to reject an interrupted thigh/ascent association. Legacy `coverage_threshold` and `support_distance` remain inactive. Shared policy YAML is unchanged.

| YAML key | Value | Unit | Source |
|---|---:|---|---|
| `confidence` | 0.6 | score | heuristic - needs calibration |
| `coverage_threshold` | 0.6 | fraction | heuristic - needs calibration |
| `min_duration` | 0.6 | s | heuristic - needs calibration |
| `min_torso` | 1.0 | pixel | heuristic - needs calibration |
| `arm_margin` | 0.12 | torso | heuristic - needs calibration |
| `valid_fraction` | 0.8 | fraction | heuristic - needs calibration |
| `event_window` | 0.8 | s | heuristic - needs calibration |
| `hook_window` | 0.5 | s | heuristic - needs calibration |
| `jump_height` | 0.18 | torso | heuristic - needs calibration |
| `apex_lag` | 0.17 | s | heuristic - needs calibration |
| `min_flight` | 0.2 | s | heuristic - needs calibration |
| `max_lean` | 35.0 | degree | heuristic - needs calibration |
| `knee_parallel` | 0.25 | torso | heuristic - needs calibration |
| `step_ratio` | 1.1 | ratio | heuristic - needs calibration |
| `low_margin` | 0.12 | torso | heuristic - needs calibration |
| `landing_lag` | 0.1 | s | heuristic - needs calibration |
| `release_angle` | 145.0 | degree | heuristic - needs calibration |
| `ear_distance` | 0.65 | torso | heuristic - needs calibration |
| `support_distance` | 0.6 | torso | heuristic - needs calibration |
| `max_steps` | 2 | contacts | heuristic - needs calibration |
| `airborne_contacts` | 0 | contacts | textbook: 'bật lên trên không hai tay bắt bóng' (line 510) |
| `opposite_foot` | 1 | boolean | textbook: 'chân khác bên với tay ném rổ bước lên một bước' (line 586) |
| `pivot_lag` | 0 | s | textbook: 'Phải rời bóng trước khi chân trụ rời khỏi mặt đất' (line 622) |
| `smooth_window` | 0.17 | s | heuristic - needs calibration |
| `smooth_order` | 2 | polynomial_degree | heuristic - needs calibration |
| `min_thigh` | 0.35 | torso | heuristic - needs calibration |
| `profile_width` | 0.5 | torso | heuristic - needs calibration |
| `hook_knee` | 160.0 | degree | heuristic - needs calibration |
| `lower_window` | 0.3 | s | heuristic - needs calibration |
| `lower_displacement` | 0.04 | torso | heuristic - needs calibration |
| `lower_lag` | 0.17 | s | heuristic - needs calibration |
| `elbow_height` | 0.2 | torso_below_shoulder | heuristic - needs calibration |
| `thigh_visible_fraction` | 0.65 | projected_length_ratio | heuristic - needs calibration |
| `landing_height` | 0.12 | torso | heuristic - needs calibration |
| `landing_pose_window` | 0.17 | s | heuristic - needs calibration |
| `ankle_plateau_window` | 0.17 | s | heuristic - needs calibration |
| `ankle_plateau_min` | 0.1 | s | heuristic - needs calibration |
| `ankle_order_margin` | 0.1 | s | heuristic - needs calibration |
