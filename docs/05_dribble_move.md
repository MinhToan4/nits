# Dribble and movement fidelity report (f4)

2026-11-09: `extras=None` carries Halpe26 feet. A8 final contacts, A9 one-foot flight with simultaneous OR sequential landing (150), A10 supplied-pivot forefoot drift with heel rotation allowed (159,161), and A4 toe heading (122) supersede contact-dependent legacy proxies when feet are supplied. No toe-heading rule was added to A1/A3 because their text does not prescribe it. Segment error/check frames retain clip offsets. See [14_events.md](14_events.md) for methods, all threshold guesses, both audit summaries and real failures.

Citation correction (f5): one-based LF bytes are used; standalone CRs are retained inside a line. Prior universal-newline citations were wrong. `TEXTBOOK_LINES` is the executable manifest; [11_citation_audit.md](11_citation_audit.md) records the changes.

API: `judge_dribble_move(kp2d, conf, fps, action, *, segment=None, tier="P",
pivot_foot=None, events=None)`; `judge` is an alias. Supported A0-A10 and D1-D3.
Inputs are COCO-17 pixels/confidence, positive fps, fixed upright camera, y down.
Smoothing is Savitzky-Golay on supported runs; only bounded short missing gaps
are interpolated. All distances use interval-median torso length. This is a
supplied-action rule engine, not a trained action classifier.

## Audit closure / physical source lines

| Audit item | Change and remaining limits |
|---|---|
| A0 missing | Added supplied walking/gait proxy and slightly flexed knee criterion (102); frontal knees/contact-defined walking versus running remain unknown. Error `A0_knee_flexion` is criterion-derived. |
| A1 missing posture | Added knee, forward torso and bent-arm criteria (106); projected wrist excursion is diagnostic. Actual relaxation/tension is H; gaze is R. No false claim that head pitch establishes looking at the floor. |
| A2 missing | Added projected speed variation, backward lean during slowing, first 4-5 short/fast contact-defined acceleration steps relative to the prior stride (110, 112, 114). Missing independent onset or contacts -> R unknown. `A2a` is step/rhythm criterion, `A2b` is mismatched torso lean. Smoothness/intent is not inferred from arbitrary acceleration magnitude. |
| A3 missing | Added forward profile torso criterion (118), retaining flexed knees and backward direction. Rear awareness remains R. |
| A4 | Toe/ball direction remains unknown (122-125), never inferred from ankle centers. |
| A5 missing | Opposite-foot push and court-relative turn declared R unknown (129); existing projected reversal/rhythm retained. |
| A6 missing | Reliable external contacts establish two-foot takeoff (139); pre-jump knee flexion and both wrists rising relative to shoulders implement part of arm swing. Toe/heel push and forward depth are R. Landing flexion uses the landing guidance in adjacent 141, as requested for both jump types; 139 itself describes takeoff only. |
| A7 missing | One-foot takeoff, pre-jump flexion, both arm raises, swing knee lift and post-contact flexion (141). Final approach stride compared with preceding stride when alternating contact onsets and a visible profile exist. Heel-to-toe transfer is R, not faked with ankle motion. |
| A8 missing | Heel orientation, sole drag and oblique court-relative torso posture explicitly R unknown (145). Existing event, bent-knee and balance proxies retained. |
| A9 contradiction / missing | Removed mandatory synchronous landing: current 150 allows both simultaneous **or sequential** contacts. Existing rise/fall and settling gate retained. Backward landing lean and foot-edge drag are R unknown without independent event/bearing/foot landmarks. |
| A10 missing | Back pivot coordination explicitly R unknown (158, 161-161): projected shoulder rotation cannot establish a step behind the heel. Forefoot pressure and weight distribution also unknown (159). |
| D1 elbow pivot missing | Added torso-relative elbow stability during wrist cycles (376), only with an independently supplied matching dribbling hand, profile and supported elbow. Cannot infer the ball hand from an unrelated wrist cycle. It is not a wrist-stiffness measurement. |
| D1 posture contradiction | Renamed implementation-specific `D1_posture` to criterion-derived `D1_knee_flexion` (375); only sufficiently visible profile legs can fail as too straight. Added forward torso inclination; ball-side inclination stays B. |
| D1 eye/ball/protection contradictions | Removed head-pitch failure as a substitute for actual gaze (390). Wrist high/low is explicitly a wrist diagnostic, never ball bounce height. Free-arm hanging proxy (391) does not claim actual opponent protection. Ball position/contact/control (377, 383, 386, 389) and finger force remain B/H. |
| D2 | Crossing is only an unconfirmed wrist-path candidate; ball transfer, behind-back/between-leg depth and hand contact remain B/H (398-399). |
| D3 missing | Added supplied speed-change action (394). Projected hip speed variation can be measured; required ball bounce-height/impact-angle relation remains B unknown. D3 cannot become DUNG solely from changing hip speed. |

Disagreement with the audit's A9 row: current 150 explicitly says
"**hai chân cùng một lúc hoặc lần lượt chạm đất**". Mandatory simultaneous
landing is therefore unjustified. The textbook's D1 descriptions are compatible
when lateral-front bounce beside the same-side foot (377) is distinguished from
a ball directly in front of the face/body (389); no blanket front-of-body penalty
is emitted without ball data. The D3 wording itself is ambiguous: 394 says the
angle is measured against vertical, then says a smaller angle gives faster
movement, but later describes near-vertical bounce as slow. No numerical angle
rule is invented to resolve that inconsistency.

## Event inputs and verdict

Optional `events` for A6/A7: `foot_contacts` `[T,2]` 0/1/NaN,
`foot_contacts_reliable=True`. Supply actual sensor/annotated contacts, never
ankle-height minima. A2 also uses original-frame `speed_change_frame` to test
the first acceleration steps; the retained segment must include a preceding
stride. D1 elbow pivot uses `dribbling_hand="left"|"right"` independently known.
`segment=(start,end)` is half-open; error frames preserve original clip indices.
A10's existing `tier="R", pivot_foot=...` allows supplied-pivot ankle drift,
which never establishes forefoot contact or travelling legality.

Malformed shape/fps/segment/contact input raises ValueError. Missing required
events, low confidence, short/NaN clips and foreshortening abstain. An absent
speed-change or jump event is not itself a technique failure.
`apply_verdict` is unchanged: any evaluated core failure -> SAI; otherwise the
shared quality, minimum P checks and coverage gates apply. DUNG means only no
evaluable core failure. Core denominators remain fixed on all early exits.
No policy overrides are used. Gaze/context is R, ball is B, hand mechanics H.

## Unknowns and evidence limits

- **B**: true dribble, ball side/front position, bounce height/angle, transfer,
  hand contact, ball loss and D3 speed/bounce relation.
- **H**: finger/palm orientation, wrist stiffness/force, relaxed arm/hand tension.
- **R**: missing independent ground contacts or speed-change onset; actual gaze,
  defender/ball/court bearing; forefoot/heel/foot-edge pressure and placement;
  gait flight, pivot legality/back-pivot request, turn push-off and deception.
- **P / view**: frontal or foreshortened knee plane, collapsed projected limbs,
  unsupported face/arms/hips/ankles, missing local jump/stop phase. Profile gates
  are heuristics, not camera calibration or 3D reconstruction.

Real s009 D1, automatic and `[18,65)`, produces no SAI but now abstains: one P
core check (wrist cycle), coverage_P 0.2; ball hand/gaze and leg plane unknown.
A1 s003 `[10,60)` abstains (0.25), s006 `[0,40)` passes its evaluated proxies
(0.75), s008 `[5,40)` abstains (0). These clips contain no negative labels.
A0/A2/A3/A4/A5/A6/A7/A8/A9/A10/D2/D3: **validated on synthetic only**.
Synthetic controls are formula tests, not biomechanically labelled video data.
There is no accuracy estimate or evidence for a >=90% fidelity claim.

## Validation (f5)

The full suite passes after citation and layup regression repairs. See [11_citation_audit.md](11_citation_audit.md) for the final run and module counts. No accuracy claim is made.

## Threshold inventory

The owned YAML is the only source of numeric cutoffs. Every heuristic row below
is a guessed operational tolerance requiring calibration; none is a textbook
measurement. Torso normalization assumes fixed upright imaging; no centimetre
conversion or real-world speed is claimed. The one-/two-foot counts and the
first 4-5 steps are literal textbook counts. Legacy `coverage_threshold` is
inactive: shared verdict thresholds control decisions. `head_down`,
`profile_offset` and related face values no longer estimate gaze (some remain
used for profile facing); `landing_sync` is legacy and no longer rejects
sequential A9 landings. `height_proxy` describes the wrist, never the ball.

| YAML key | Value | Unit | Source |
|---|---:|---|---|
| `confidence` | 0.6 | score | heuristic - needs calibration |
| `max_gap` | 0.1 | s | heuristic - needs calibration |
| `valid_fraction` | 0.8 | fraction | heuristic - needs calibration |
| `coverage_threshold` | 0.5 | fraction | heuristic - needs calibration |
| `min_duration` | 0.6 | s | heuristic - needs calibration |
| `min_torso` | 1.0 | pixel | heuristic - needs calibration |
| `min_segment` | 0.12 | torso | heuristic - needs calibration |
| `smooth_window` | 0.1 | s | heuristic - needs calibration |
| `wrist_prominence` | 0.12 | torso | heuristic - needs calibration |
| `cycle_spacing` | 0.15 | s | heuristic - needs calibration |
| `gather_height` | 0.55 | torso_above_hip | heuristic - needs calibration |
| `gather_duration` | 0.13 | s | heuristic - needs calibration |
| `moving_speed` | 0.45 | torso_per_s | heuristic - needs calibration |
| `stationary_speed` | 0.3 | torso_per_s | heuristic - needs calibration |
| `wrist_high` | -0.1 | torso_below_hip | heuristic - needs calibration |
| `hand_margin` | 0.08 | torso | heuristic - needs calibration |
| `upright_knee` | 165.0 | degree | heuristic - needs calibration |
| `head_down` | 0.15 | torso_nose_below_ear | heuristic - needs calibration |
| `profile_offset` | 0.12 | torso | heuristic - needs calibration |
| `profile_width` | 0.5 | torso | heuristic - needs calibration |
| `frontal_width` | 0.5 | torso | heuristic - needs calibration |
| `face_consistency` | 0.85 | fraction | heuristic - needs calibration |
| `raised_shoulder` | 0.18 | torso_ear_shoulder_distance | heuristic - needs calibration |
| `free_arm_reach` | 0.2 | torso | heuristic - needs calibration |
| `free_arm_extended` | 155.0 | degree | heuristic - needs calibration |
| `leg_excursion` | 0.18 | torso | heuristic - needs calibration |
| `event_window` | 0.3 | s | heuristic - needs calibration |
| `turn_speed` | 0.5 | torso_per_s | heuristic - needs calibration |
| `stop_window` | 0.3 | s | heuristic - needs calibration |
| `contact_speed` | 0.35 | torso_per_s | heuristic - needs calibration |
| `two_step_gap` | 0.08 | s | heuristic - needs calibration |
| `jump_height` | 0.15 | torso | heuristic - needs calibration |
| `landing_sync` | 0.1 | s | heuristic - needs calibration |
| `balance_margin` | 0.25 | torso | heuristic - needs calibration |
| `balance_sway` | 0.3 | torso | heuristic - needs calibration |
| `pivot_rotation` | 15.0 | degree_projected | heuristic - needs calibration |
| `pivot_step` | 0.25 | torso | heuristic - needs calibration |
| `pivot_bobbing` | 0.25 | torso | heuristic - needs calibration |
| `pivot_drift` | 0.15 | torso | heuristic - needs calibration |
| `smooth_order` | 2 | polynomial_degree | heuristic - needs calibration |
| `numeric_epsilon` | 1e-12 | squared_torso | heuristic - needs calibration |
| `elbow_excursion` | 0.45 | torso | heuristic - needs calibration |
| `lean_tolerance` | 0.08 | torso | heuristic - needs calibration |
| `speed_change` | 0.5 | torso_per_s | heuristic - needs calibration |
| `speed_high_quantile` | 0.85 | fraction | heuristic - needs calibration |
| `speed_low_quantile` | 0.15 | fraction | heuristic - needs calibration |
| `deceleration` | 0.3 | torso_per_s_squared | heuristic - needs calibration |
| `arm_swing` | 0.3 | torso | heuristic - needs calibration |
| `swing_leg` | 0.2 | torso | heuristic - needs calibration |
| `one_foot` | 1 | contacts | textbook: 'Nhảy bằng 1 chân' (line 140) |
| `two_feet` | 2 | contacts | textbook: 'Nhảy bằng 2 chân' (line 137) |
| `running_arm_angle` | 160.0 | degree | heuristic - needs calibration |
| `short_fast_ratio` | 1.15 | ratio | heuristic - needs calibration |
| `long_stride_ratio` | 1.05 | ratio | heuristic - needs calibration |
| `initial_step_min` | 4 | steps | textbook: '4 - 5 bước đầu tiên cần ngắn song thực hiện với tốc độ nhanh' (line 110) |
| `initial_step_max` | 5 | steps | textbook: '4 - 5 bước đầu tiên cần ngắn song thực hiện với tốc độ nhanh' (line 110) |
