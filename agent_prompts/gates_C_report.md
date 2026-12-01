Task C, 2026-12-01. Fixed the crossover crash and enabled additional conditional ball/event proxies. The supplied manifest clips still do not gain ball/event core coverage: this is an input/context limitation, not a solved real-clip classification problem. There are zero new SAI results. No confidence, technique, coverage or textbook threshold was loosened. No inference, ONNX execution, training, downloads or video detection ran.

Read first: job_gates_C.md, _preamble.md, gates_B_report.md, docs/16_ball_tracking.md and docs/14_events.md. Checked the LF-numbered textbook clauses 375-390, 453-455, 487-496 and 510-513 directly. Used numeric pose/track caches, existing synthetic fixtures and the unchanged referees. The event referee and existing regression tests also read the separate cached data/pose2/subjects files; these differ materially from several manifest .pose2.npz files.

Changed src/rules/ball_checks.py and the ball-alignment boundary in src/rules/event_checks.py. Added tools/ball_gates_audit.py, tests/test_ball_gates.py and this report/audit artifacts. Did not change judge.py, layup.py, defense/dribble modules, verdict.py, registry.py, tools/eval_*.py, any thresholds YAML, ball-track files or data/event_labels.json. src/shot_events.py and src/ball_track.py required no edit.

The crossover failure was a caller bug, not a stale track. Pose, xy and evidence all have 145 frames, at 29.97 fps. dribble_move.py truncates the action to [0,132) at the inferred gather, and crops xy/status/conf and track segment IDs. It leaves evidence at 145 frames. The strict evidence validator correctly rejects that 132-versus-145 mismatch. The shared adapter now crops only that remaining evidence array under the caller's explicit segment_frames contract, using a copied extras dictionary. It retains bridged/lost vetoes, original arrays and original frame origin. Generic misalignment and evidence too short for the declared segment still raise. The reproducing judge_video call now returns KHONG_DU_DU_LIEU with coverage_P=0.2, coverage_all=1/6, no errors. Tests cover an explicit nonzero segment origin and preserve an all-bridged veto.

New measurable behavior:

- E2/E3 ball_lift can use an automatically established complete held path, without manually labelling path_interval. It uses the whole terminal same-hand proximity run preceding a unique measured departure, sustained stationary chest/waist preparation at its beginning, existing duration, torso stability, actual detections throughout and wrist association. A run starting after missing evidence, already moving or already above the preparation band is truncated/unsegmented and stays unknown. No endpoints are searched for favorable heights. Caller-labelled paths retain their original failure sensitivity. The full ball_set grip/forehead-distance predicate remains unknown.
- E4 apex_timing now uses a measured departure uncertainty interval and an independently supported foot/hip flight/body apex. It retains tier R and the existing symmetric layup tolerance. The entire uncertainty range must lie on one side of the pass/fail boundary; straddling is unknown. The existing E3 late-only timing remains unchanged.
- E4 elbow_raise now uses the declared shooting arm over the whole measured departure uncertainty interval, with visible torso/upper arm, stable torso scale and a nondegenerate projected upper arm. It retains tier R and the existing elbow-height threshold. All candidate frames must agree about pass/fail. A unique departure alone does not identify a shooting hand: it may be the guide hand.
- E4 thigh_lowering can now compare a visible lowering onset with the full measured departure interval, when an independent foot-specific flight identifies the opposite support foot and the declared shooting swing leg. Profile, supported thigh/torso and stable scale remain mandatory. It retains tier B and the existing thigh timing tolerance. Boundary-straddling timing stays unknown. No gather/contact frame is invented.
- D1 diagnostics now report complete measured image-y cycles and their projected apex offsets from hip/knee, instead of treating the maximum of arbitrary detected samples as a bounce apex. Runs cannot cross lost/bridged samples or track resets. These are diagnostics, not confirmed floor contact, intended high/low subtype or a front-of-body depth measurement. D1 ball_position remains unknown; no new core check or denominator was added.
- quality.ball_prerequisites exposes camera, actor identity, torso scale, unique measured departure, labelled path and rim-box availability separately. metrics.ball_path_selection explains actual automatic phase rejection. Supplied-ball H/R unknown reasons now identify the missing physical quantity instead of merely inheriting an early shooting-hand gate.

Every newly scored ball/event check requires independently verified camera_upright and subject_ball_verified context. Detector score cannot establish either. A hoop-opening box is NOT required for lift, departure, elbow height, thigh coordination or body-apex timing. It is needed only for rim crossing/outcome/entry-angle diagnostics. No existing B/R check was promoted to P; core maps/denominators remain fixed.

Complete B/R core disposition (H included because the problem also mentioned hands):

| Action | Core check(s), tier | Exact remaining prerequisite / implemented observation |
|---|---|---|
| E2 | ball_lift, B | Measured chest-to-head height path; verified camera/actor, complete phase, supported scale/head/wrist; automatic complete path now enabled |
| E2 | ball_set, B | Composite grip, hand support, forehead distance and placement; centre/proximity cannot certify it, no cm calibration |
| E2 | ball_release, B | Composite secure hold, spin and finger release; sustained wrist departure only measures separation |
| E2 | stance, R | Basket/court bearing and defensible view; no ball centre or uncalibrated rim box establishes that bearing |
| E2 | weight_transfer, R | Actual loading/front-foot weight transfer/force unmeasured |
| E2 | wrist_flexion_ball, gaze, H | Finger/palm/wrist orientation and eye gaze/target fixation absent from COCO-17 |
| E3 | ball_lift, ball_set, ball_release, B | Waist-to-head starting band differs from E2; same phase/identity and composite grip/spin limitations |
| E3 | apex_timing, B | Existing measured departure interval vs independently supported body apex; late only, never abs(lag); root manifest s009 lacks supported shooter ball/pose association |
| E3 | guide_hand, B | Guide-hand contact and its loss relative to extension cannot be established from centre proximity alone |
| E3 | kinetic_chain, foot_push, R | Simultaneous ground push/arm force not measurable from projected joint timing or foot departure |
| E3 | drift, R | Calibrated court/body bearing required to separate prohibited forward lunge from lateral travel and permitted backward fadeaway |
| E3 | preparation_speed, R | Preparation onset, fake/defender/readiness context; textbook supplies no universal numeric speed cutoff |
| E3 | balance, R | Physical airborne balance/weight distribution needs depth/force evidence |
| E3 | wrist_flexion_ball, H | Palm/finger motion and spin unobserved |
| E4 | ball_path, B | Independently labelled waist-to-shoulder preparatory path plus actual detections/association; terminal hold includes later extension, so cannot automatically stand for that phase |
| E4 | catch_support, B | Independently established gather and physical bilateral ball support; wrist proximity is insufficient |
| E4 | step_count, gather_airborne, step_length, step_low, B | True gather/release AND supported per-foot contacts; geometry checks additionally need profile/support. Tracks do not establish secure gather. Foot detector also lacks independent foot histories in s006/s008 |
| E4 | thigh_lowering, B | Now conditional measured release coordination; requires opposite support foot, declared hand, visible profile swing thigh and lowering onset |
| E4 | apex_timing, R | Now conditional measured release/body-apex interval timing; no ball apex substitution |
| E4 | elbow_raise, R | Now conditional declared-arm elbow height throughout measured release interval; not finger release/force |
| E4 | lean, R | Release plus independently calibrated approach direction and supported profile torso; ball centre cannot supply approach bearing |
| D1 | head_pitch, R | Ball cannot repair unsupported action/torso or distinguish actual eye gaze from head orientation; other five D1 core checks are P |

D1's B checks (ball_position, ball_control, ball_side_lean) and H wrist_stiffness are noncore in this checkout. Some are absent from early-return results because their owning module has not reached the corresponding phase. ball_position needs court/body bearing and physical bounce context; ball_control needs retention/contact; ball_side_lean needs reliable view/side association; wrist_stiffness needs hand motion/tension evidence. E4 last_dribble, catch_security and finger_roll are likewise noncore: force, secure possession and finger/spin motion remain unmeasured. No noncore diagnostic was counted toward coverage.

The manifest audit invokes the public cached judge_video entry point with each existing .track.npz. It tries automatic, left and right hands for every E2/E3/E4 clip. The JSON files retain every pass/fail/unknown NAME, frame, reason, core flag and tier, as well as complete referee stdout:

- [Before](gates_C_before.json)
- [After](gates_C_after.json)
- Reproduce: `.venv\Scripts\python tools/ball_gates_audit.py agent_prompts/gates_C_after.json`

The after JSON also includes explicitly marked counterfactual context probes with camera/identity flags asserted to diagnose the *next* gate. Those flags are not independent verification and are not evidence that the real clips meet the context requirement. All 27 probes have zero SAI (26 insufficient, one DUNG); no hypothetical flag assertion is used to claim classification success.

After assuming those context flags for diagnostic purposes, root manifest caches still have these ball limitations (right-hand trials):

| Clip | Actual detected fraction at event score | Further exact blocker |
|---|---:|---|
| E2 s001 | 0.388 | Right held runs [40,55), [61,65); departure frame 66, interval [64,66]. Terminal path starts after missing evidence, so full chest-to-head preparation cannot be certified. Automatic hands produce competing departures |
| E2 Marianna Tolo | 0.784 | No sustained detected ball proximity to a visible wrist; high track coverage alone does not establish actor/hand association. Torso/action ambiguity remains as in Task B |
| E2 youth | 0.414 | No right held interval; any other-hand proximity lacks a unique sustained same-track upward departure. Pose/actor/action support remains poor |
| E3 s009 | 0.925 | No right held interval or departure against the root pose; Task B identified its pose as the wall figure. The separately corrected subjects cache used by eval_events is a different input |
| E4 s003 | 0.905 | No right held interval/departure against the root pose; torso support fails. No labelled waist-to-shoulder phase |
| E4 s006 | 0.510 | Held [30,33), [37,45), [50,67), but no sustained contiguous same-track upward departure. No labelled path; aggregate flight does not identify opposite support foot |
| E4 s008 | 0.538 | Held [53,63), but no sustained contiguous same-track upward departure. No labelled path; independent foot cue disagreement remains |

D1 image-y cycles are now visible as diagnostics: low_right has 2 complete cycles (event detected fraction 0.8667), crossover has 1 in its retained segment (0.7500); low_left/high/protect/youth have zero complete supported cycles. Fractions for those four are 0.4455/0.5931/0.3182/0.2657. These counts do not certify foreground identity, real floor impacts or technical correctness, especially in multi-player footage.

No new threshold value was added or edited. All numerical tolerances used by the new decisions are already YAML entries marked `heuristic - needs calibration`; none is claimed to be a textbook number. New operational interpretations also need calibration:

| Reused entries | Value(s) | New use / limitation |
|---|---|---|
| ball_rules preparation_seconds, path_seconds | 0.10 s, 0.30 s | Sustained initial preparation/endpoints and minimum complete held path |
| shot_events distance_jitter | 0.025 torso/frame | Stationary-preparation range at most jitter times max(1, endpoint sample count minus one); conservative phase gate, not a textbook limit |
| ball_rules chest_low/high, waist_low/high | 0/0.55, 0.75/1.25 torso | Recognise supported preparation band for automatic segmentation; a missing start band is unknown, not proof of bad preparation |
| ball_rules max_torso_ratio | 1.50 max/min | Stable scale for path, release arm and swing-thigh measurements |
| ball_rules head_margin, path_min_rise | 0.15, 0.40 torso | Existing lift height/rise criteria unchanged |
| ball_rules body_apex_uncertainty | 0.05 s each side | Existing uncertainty added conservatively to layup release/body-apex lag |
| layup apex_lag, elbow_height | 0.17 s, 0.20 torso below shoulder | Existing E4 timing/elbow criteria, evaluated over the full measured departure interval |
| events min_foot_length | 0.12 torso | Existing minimum visible segment tolerance reused for projected upper-arm/thigh degeneracy; this reuse is heuristic, not anatomical calibration |
| events profile_width, thigh_lowering, thigh_lag | 0.55 torso, 0.08 torso, 0.15 s | Existing profile gate, visible lowering excursion and thigh/release coordination tolerance |
| shot_events apex_window, apex_prominence | 0.10 s, 0.15 torso | Minimum observed flanks/prominence for diagnostic D1 cycles; not proof of floor contact |

Unchanged event prerequisites include event_conf=0.25, held_distance=0.45 torso, held_seconds=0.10 s, release_distance=0.70 torso, release_window=0.10 s, transition_window=0.20 s, release_growth=0.15 torso and shot_ascent=0.10 torso. Ball subject geometry still uses its existing pose_conf=0.30, min_torso=5 px and supported-run Savitzky-Golay settings. There is no new numeric textbook threshold or fabricated centimetre conversion.

Textbook nuances retained: E3a (496) penalises late release, not early release by absolute lag. Backward fadeaway is permitted (503). E4 511 describes a preparatory waist-to-shoulder phase followed by extension/release at 512-513; substituting a terminal extended-arm hold would be a phase artefact. D1 377 permits a bounce forward AND beside the same-side foot, whereas 389 discourages central front handling. Image-x alone does not resolve that court-depth distinction. Physical hand contact, loading and finger release are not synonyms for proximity or projected height.

Validation: final whole-suite command `.venv\Scripts\python -m pytest -q -p no:cacheprovider` passed **815 passed, 2 skipped in 19.36 s** (baseline task state 795+2; 20 new tests). Tests cover correct and perturbed late release/low elbow, thigh coordination and boundary uncertainty, absent camera/identity/feet/ball/elbow, undeclared hand, complete automatic E2/E3 lifts, missing/bridged/reset/moving preparation, strict generic alignment, segment veto/nonmutation and original frame origin, real crossover regression, and D1 cycle diagnostics. Existing ball and event tests remain intact. Synthetic sensitivity proves conditional behavior, not real classification accuracy.

The unchanged false-SAI referee returns 14/14 KHONG_DU_DU_LIEU and zero errors with automatic hand and no ball. The ball audit has 28 trials: 27 insufficient, one DUNG (E2 s001, right), zero SAI. Of the 27 baseline trials that returned results, every verdict, coverage_P, coverage_all and pass/fail/unknown count is unchanged. The remaining baseline trial was the now-fixed crossover exception. There is no new real SAI to explain away; every fail added by this change was deliberately induced in a synthetic sensitivity test.

The unchanged event referee summary is identical before/after:

| Event measurement | Answers | Median absolute error, frames | Within +/-2 | Within +/-5 | Median bias |
|---|---:|---:|---:|---:|---:|
| Takeoff | 8/10 | 0.5 | 8 | 8 | -0.5 |
| Landing | 8/10 | 2.0 | 6 | 8 | -2.0 |
| Nearest ball release candidate | 4/11 | 1.0 | 3 | 4 | +0.5 |
| Unique ball release | 2/11 | 1.5 | 1 | 2 | -1.5 |
| Pose release proxy | 9/11 | 1.0 | 7 | 9 | 0.0 |

The task note's 1/11 unique figure is stale for this checkout: it already answered 2/11 before changes. No release detector thresholds/logic or label were changed. Preserving that baseline does not constitute an event-accuracy improvement.

Tier audit before/after is exactly **192/576 = 33.3% fidelity**. Corrected statuses: PROXY 192, UNKNOWN_B 126, UNKNOWN_H 60, UNKNOWN_R 200, NOT_IN_TEXTBOOK 1. Downgrades: 15 undeclared keys, 46 B, 82 R, 1 H. E group remains 47/192; D remains 6/25. Static tier fidelity counts pose-observable rows and cannot increase merely because conditional B/R evidence becomes usable. The requested high-fidelity/real-clip coverage objective remains unmet; this report makes no accuracy claim.

Per-clip before/after table follows. K=KHONG_DU_DU_LIEU, D=DUNG; P/all are core coverages; counts are pass/fail/unknown over all quality checks. Exact named sets and reasons are in the linked JSON files.

| Clip | Hand | Before verdict; P/all; pass/fail/unknown | After verdict; P/all; pass/fail/unknown |
|---|---|---|---|
| D1/mart570_dribble_low_right.mp4 | auto | K; 0.0000/0.0000; 0/0/8 | K; 0.0000/0.0000; 0/0/8 |
| D1/mart570_dribble_low_left.mp4 | auto | K; 0.0000/0.0000; 0/0/8 | K; 0.0000/0.0000; 0/0/8 |
| D1/mart570_dribble_high.mp4 | auto | K; 0.0000/0.0000; 0/0/8 | K; 0.0000/0.0000; 0/0/8 |
| D1/mart570_dribble_crossover.mp4 | auto | ERROR: evidence alignment | K; 0.2000/0.1667; 1/0/9 |
| D1/mart570_dribble_protect.mp4 | auto | K; 0.0000/0.0000; 0/0/8 | K; 0.0000/0.0000; 0/0/8 |
| D1/bball_youth_dribble_01.ogv | auto | K; 0.0000/0.0000; 0/0/8 | K; 0.0000/0.0000; 0/0/8 |
| E2/plos_pone_s001_set_shot.ogv | auto | K; 0.0000/0.0000; 0/0/14 | K; 0.0000/0.0000; 0/0/14 |
| E2/plos_pone_s001_set_shot.ogv | left | K; 0.1667/0.0769; 1/0/13 | K; 0.1667/0.0769; 1/0/13 |
| E2/plos_pone_s001_set_shot.ogv | right | D; 0.6667/0.3077; 4/0/9 | D; 0.6667/0.3077; 4/0/9 |
| E2/marianna_tolo_freethrow.ogv | auto | K; 0.0000/0.0000; 0/0/14 | K; 0.0000/0.0000; 0/0/14 |
| E2/marianna_tolo_freethrow.ogv | left | K; 0.0000/0.0000; 0/0/14 | K; 0.0000/0.0000; 0/0/14 |
| E2/marianna_tolo_freethrow.ogv | right | K; 0.0000/0.0000; 0/0/14 | K; 0.0000/0.0000; 0/0/14 |
| E2/bball_youth_shot_05.ogv | auto | K; 0.0000/0.0000; 0/0/14 | K; 0.0000/0.0000; 0/0/14 |
| E2/bball_youth_shot_05.ogv | left | K; 0.0000/0.0000; 0/0/14 | K; 0.0000/0.0000; 0/0/14 |
| E2/bball_youth_shot_05.ogv | right | K; 0.0000/0.0000; 0/0/14 | K; 0.0000/0.0000; 0/0/14 |
| E3/plos_pone_s009_jump_shot.ogv | auto | K; 0.0000/0.0000; 0/0/17 | K; 0.0000/0.0000; 0/0/17 |
| E3/plos_pone_s009_jump_shot.ogv | left | K; 0.0000/0.0000; 0/0/17 | K; 0.0000/0.0000; 0/0/17 |
| E3/plos_pone_s009_jump_shot.ogv | right | K; 0.0000/0.0000; 0/0/17 | K; 0.0000/0.0000; 0/0/17 |
| E4/plos_pone_s003_layup_1leg.ogv | auto | K; 0.0000/0.0000; 0/0/19 | K; 0.0000/0.0000; 0/0/19 |
| E4/plos_pone_s003_layup_1leg.ogv | left | K; 0.0000/0.0000; 0/0/19 | K; 0.0000/0.0000; 0/0/19 |
| E4/plos_pone_s003_layup_1leg.ogv | right | K; 0.0000/0.0000; 0/0/19 | K; 0.0000/0.0000; 0/0/19 |
| E4/plos_pone_s006_layup_2leg.ogv | auto | K; 0.2000/0.0667; 1/0/18 | K; 0.2000/0.0667; 1/0/18 |
| E4/plos_pone_s006_layup_2leg.ogv | left | K; 0.2000/0.0667; 1/0/18 | K; 0.2000/0.0667; 1/0/18 |
| E4/plos_pone_s006_layup_2leg.ogv | right | K; 0.2000/0.0667; 1/0/18 | K; 0.2000/0.0667; 1/0/18 |
| E4/plos_pone_s008_layup_run.ogv | auto | K; 0.2000/0.0667; 1/0/18 | K; 0.2000/0.0667; 1/0/18 |
| E4/plos_pone_s008_layup_run.ogv | left | K; 0.2000/0.0667; 1/0/18 | K; 0.2000/0.0667; 1/0/18 |
| E4/plos_pone_s008_layup_run.ogv | right | K; 0.2000/0.0667; 1/0/18 | K; 0.2000/0.0667; 1/0/18 |
| G3/bball_youth_defense_footwork_06.ogv | auto | K; 0.1250/0.1250; 1/0/8 | K; 0.1250/0.1250; 1/0/8 |
