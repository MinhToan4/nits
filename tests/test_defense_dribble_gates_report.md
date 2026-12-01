Task A gate audit, 2026-12-01. Local pose-cache sanity checks, not classification accuracy.

All 14 referee clips still return KHONG_DU_DU_LIEU. Two previously blocked observations are now evaluable: D1 crossover wrist cycles (coverage_P 0 -> 0.200; coverage_all 0 -> 0.167), and G3 anatomical foot order (both coverages 0 -> 0.125). No real clip returns SAI. Reliability and verdict-coverage thresholds were retained.

Changes are limited to src/rules/defense.py, src/rules/dribble_move.py, new src/rules/defense_events.py, new src/rules/defense_events_thresholds.yaml, and new tests/test_defense_dribble_gates* files. Protected modules and referee scripts were not edited by this task. Other task work can change the shared workspace; these JSON snapshots record the exact outputs used below.

The exact gates and their disposition:

- G3 main pose gate: defense.py computes good = finite coordinates/confidence AND conf >= LIMIT['confidence'] (0.6), requires all four shoulder/hip joints per frame, then `if not supported(torso_mask)` returns early. `supported` requires mean >= valid_fraction (0.8). Actual cached G3 support is 94/200 = 0.470. Shared event processing uses a DIFFERENT existing confidence threshold, 0.3, at which torso support is 200/200. The prompt's 100% is therefore consistent with the event detector but does not satisfy the main pose gate. This reliability gate is retained and is now exposed as quality.torso_valid_frac. min_torso was already 1 pixel; the approximately 32-pixel torso is not the cause. A regression scales the synthetic torso to 32 pixels without changing its verdict.
- G3 step_sequence/feet_crossing: the old route in event_checks._enrich_feet called foot_events, which selected a primary single jump, and returned before the sliding branch when `not scale or ev['reliability'] < C['valid_fraction']`. foot_events overwrote the overall reason with the jump-trajectory reason (here: multiple similarly prominent hip excursions). This is the wrong event dependency. The new owned sliding adapter calls the unchanged floor/contact extractor directly, with no jump selection. step_sequence and foot_lift retain their floor/contact reliability requirements. G3's floor residual is 0.201852 torso versus the existing floor_noise limit 0.15, so these remain unknown for a precise floor-fit reason.
- G3 feet_crossing also previously required `frontal.all() and good[:, [15,16]].all()`. Exactly one cached ankle frame is unsupported at the event cutoff, invalidating the entire temporal order check. The order measurement now uses supported observations, retains the existing event valid_fraction of 0.6 and stable anatomical shoulder order, requires a supported run of existing minimum duration 0.3 s, and never bridges missing frames when detecting a sustained crossing. Its support on this clip is 199/200 = 0.995 and it passes. No floor fit is necessary to compare projected ankle order. This remains a 2D proxy.
- D1 normalization gate: dribble_move.py first performs the existing bounded short-gap interpolation, then `if torso_ok.mean() < LIMIT['valid_fraction']` returns early. The 0.6 confidence and 0.8 support limits are reliability safeguards and are retained. Five of six D1 caches actually fail this test, as quantified below. Former generic 'Required supported action/event proxy unavailable' messages hid this cause; all blocked checks and quality_gate_reason now carry the actual prerequisite reason and support fraction. Irrelevant foot/jump diagnostics are no longer invoked for D1/D2.
- D1 crossover passes the torso gate but the old wrist loop used `supported([wrist,11,12], complete=True)`. Any residual long gap or unsupported endpoint discarded every otherwise valid cycle. Now the original 0.8 overall support requirement is retained, and peaks/troughs must coexist in the same supported run lasting at least the existing 0.6 s minimum. Remaining gaps split runs. The retained pre-gather segment is [0,132), the accepted left-wrist run is [1,90), and the cycle frames are 15,42,62,74 in original clip coordinates. No extrema are combined across a gap.
- The free_arm aggregate also used complete=True even though it computes a fraction. It now retains 0.8 support, measures only supported frames, and reports their fraction. Bilateral wrist cycles cannot identify the ball hand: without independently supplied dribbling_hand, free_arm is unknown. This prevents interpreting the crossover's other cycling wrist as a known free arm. Independent hand context, when present, selects the matching cycle candidate. Elbow pivot still needs an independently identified hand and suitable profile view.

The support fractions behind the unchanged D1 torso gate:

| Clip | Confident torso before interpolation | After existing short-gap interpolation | Required |
|---|---:|---:|---:|
| D1/mart570_dribble_low_right.mp4 | 0.615 | 0.667 | 0.800 |
| D1/mart570_dribble_low_left.mp4 | 0.382 | 0.382 | 0.800 |
| D1/mart570_dribble_high.mp4 | 0.166 | 0.214 | 0.800 |
| D1/mart570_dribble_crossover.mp4 | 0.883 | 0.910 | 0.800 |
| D1/mart570_dribble_protect.mp4 | 0.418 | 0.464 | 0.800 |
| D1/bball_youth_dribble_01.ogv | 0.319 | 0.415 | 0.800 |

Mandatory per-clip before/after self-check. K = KHONG_DU_DU_LIEU. P/F mean pass/fail check names, not evidence tiers. Unknown-set IDs are expanded immediately below; they include ancillary checks, so no emitted check is omitted. No fail checks occur in either snapshot. Both snapshots use the unmodified referee's no-ball setting and automatic hand selection.

| Clip | Verdict before -> after | coverage_P before -> after | coverage_all before -> after | Checks before | Checks after |
|---|---|---:|---:|---|---|
| D1/mart570_dribble_low_right.mp4 | K -> K | 0.000 -> 0.000 | 0.000 -> 0.000 | P: -; F: -; unknown: U1 | P: -; F: -; unknown: U1 |
| D1/mart570_dribble_low_left.mp4 | K -> K | 0.000 -> 0.000 | 0.000 -> 0.000 | P: -; F: -; unknown: U1 | P: -; F: -; unknown: U1 |
| D1/mart570_dribble_high.mp4 | K -> K | 0.000 -> 0.000 | 0.000 -> 0.000 | P: -; F: -; unknown: U1 | P: -; F: -; unknown: U1 |
| D1/mart570_dribble_crossover.mp4 | K -> K | 0.000 -> 0.200 | 0.000 -> 0.167 | P: -; F: -; unknown: U2 | P: dribble_path; F: -; unknown: U3 |
| D1/mart570_dribble_protect.mp4 | K -> K | 0.000 -> 0.000 | 0.000 -> 0.000 | P: -; F: -; unknown: U1 | P: -; F: -; unknown: U1 |
| D1/bball_youth_dribble_01.ogv | K -> K | 0.000 -> 0.000 | 0.000 -> 0.000 | P: -; F: -; unknown: U1 | P: -; F: -; unknown: U1 |
| E2/plos_pone_s001_set_shot.ogv | K -> K | 0.000 -> 0.000 | 0.000 -> 0.000 | P: -; F: -; unknown: U4 | P: -; F: -; unknown: U4 |
| E2/marianna_tolo_freethrow.ogv | K -> K | 0.000 -> 0.000 | 0.000 -> 0.000 | P: -; F: -; unknown: U5 | P: -; F: -; unknown: U6 |
| E2/bball_youth_shot_05.ogv | K -> K | 0.000 -> 0.000 | 0.000 -> 0.000 | P: -; F: -; unknown: U5 | P: -; F: -; unknown: U5 |
| E3/plos_pone_s009_jump_shot.ogv | K -> K | 0.000 -> 0.000 | 0.000 -> 0.000 | P: -; F: -; unknown: U7 | P: -; F: -; unknown: U7 |
| E4/plos_pone_s003_layup_1leg.ogv | K -> K | 0.000 -> 0.000 | 0.000 -> 0.000 | P: -; F: -; unknown: U8 | P: -; F: -; unknown: U9 |
| E4/plos_pone_s006_layup_2leg.ogv | K -> K | 0.200 -> 0.200 | 0.067 -> 0.067 | P: arm_raise; F: -; unknown: U10 | P: arm_raise; F: -; unknown: U10 |
| E4/plos_pone_s008_layup_run.ogv | K -> K | 0.200 -> 0.200 | 0.067 -> 0.067 | P: arm_raise; F: -; unknown: U11 | P: arm_raise; F: -; unknown: U11 |
| G3/bball_youth_defense_footwork_06.ogv | K -> K | 0.000 -> 0.125 | 0.000 -> 0.125 | P: -; F: -; unknown: U12 | P: feet_crossing; F: -; unknown: U13 |

Unknown sets (exact emitted check names):

- U1: torso, dribble_path, knee_flexion, head_pitch, free_arm, elbow_pivot, trunk_lean.
- U2: ball_position, wrist_stiffness, ball_control, dribble_path, knee_flexion, head_pitch, free_arm, elbow_pivot, trunk_lean.
- U3: ball_position, wrist_stiffness, ball_control, free_arm, elbow_pivot, trunk_lean, ball_side_lean, knee_flexion, head_pitch.
- U4: elbow_height, prep_elbows, stance_width, release_extension, stance, kinetic_chain, early_forearm, ball_set, wrist_flexion_ball, ball_release, weight_transfer, gaze, ball_lift, shooting_arm.
- U5: elbow_height, prep_elbows, stance_width, release_extension, stance, kinetic_chain, early_forearm, ball_set, wrist_flexion_ball, ball_release, weight_transfer, gaze, ball_lift, torso.
- U6: elbow_height, prep_elbows, stance_width, release_extension, stance, kinetic_chain, early_forearm, ball_set, wrist_flexion_ball, ball_release, weight_transfer, gaze, ball_lift, shot_window.
- U7: prep_knees, stance_width, arm_raise, kinetic_chain, apex_timing, drift, ball_set, wrist_flexion_ball, ball_release, foot_push, guide_hand, preparation_speed, balance, takeoff_both, ball_lift, shooting_arm, jump_apex.
- U8: shooting_hand, last_dribble, ball_path, catch_security, finger_roll, step_count, catch_support, hang_time, arm_raise, gather_airborne, step_length, step_low, takeoff_foot, knee_drive, apex_timing, lean, landing, thigh_lowering, elbow_raise, foot_surface.
- U9: last_dribble, ball_path, catch_security, finger_roll, step_count, catch_support, hang_time, arm_raise, gather_airborne, step_length, step_low, takeoff_foot, knee_drive, apex_timing, lean, landing, thigh_lowering, elbow_raise, foot_surface.
- U10: last_dribble, ball_path, catch_security, finger_roll, step_count, catch_support, hang_time, knee_drive, landing, takeoff_foot, gather_airborne, step_length, step_low, apex_timing, lean, thigh_lowering, elbow_raise, foot_surface.
- U11: last_dribble, ball_path, catch_security, finger_roll, step_count, catch_support, hang_time, knee_drive, takeoff_foot, landing, gather_airborne, step_length, step_low, apex_timing, lean, thigh_lowering, elbow_raise, foot_surface.
- U12: step_sequence, feet_crossing, foot_lift, knee, width, balance, hands, foot_alignment, bob.
- U13: step_sequence, foot_lift, knee, width, balance, hands, foot_alignment, bob.

All SAI cases were checked: there are zero real clips returning SAI before or after, so there are no newly failing real-clip frames to classify as real errors versus 2D/low-resolution artefacts. This is an explicit zero-case audit, not a claim that all demonstrations are correct. Controlled synthetic perturbations still produce D1e for a hanging free arm and G3a for sustained crossed ankle order; missing observations cannot create or extend those failures.

What remains unknown: the five D1 caches with inadequate torso support keep every core criterion unknown. Crossover exposes a wrist-motion proxy only: knee flexion is unresolved in the frontal/oblique projection, trunk inclination lacks continuous supported face/torso orientation, bilateral wrist cycles do not identify a free arm, elbow pivot has no independent ball-hand identity, and face landmarks do not establish gaze. Ball position/control and hand/finger stiffness remain unknown without their inputs. G3 retains the main pose gate above, plus unknown floor-dependent sequence/clearance. Its one passing crossing proxy cannot satisfy the unchanged coverage/minimum-check policy. No lower confidence/coverage cutoff was chosen to force a verdict.

Threshold provenance: no existing YAML value, textbook threshold, or global verdict policy was changed. The new defense_events_thresholds.yaml copies these existing sliding-adapter values unchanged from events_thresholds.yaml so the owned adapter has an explicit parameter file: confidence 0.3 score; valid_fraction 0.6; min_duration 0.3 s; frontal_width/profile_width 0.55 torso; cross_margin 0.12 torso; contact_duration 0.06 s; min_foot_length 0.12 torso; direction_cosine 0.5; foot_clearance 0.25 torso; takeoff_mismatch 0. Every entry is labelled 'heuristic - needs calibration'. These are inherited heuristics, not newly fitted or textbook numerical claims. Shared floor extraction and smoothing keep their existing YAML parameters. Dribble reuses its existing confidence 0.6, support 0.8, max_gap 0.1 s, minimum duration 0.6 s, prominence 0.12 torso, cycle spacing 0.15 s, free_arm_reach 0.2 torso and free_arm_extended 155 degrees unchanged. No new threshold was guessed for these fixes.

Textbook review: raw-LF lines 644-647 describe sequential defensive sliding, not a single jump; lines 658 and 661 describe low/steady body and the moving-side lowered arm. No numerical crossing margin, noise tolerance, or minimum observed fraction is supplied by the textbook. D1 line 391 requires the non-ball hand to protect against an opponent; cycling wrists alone cannot identify that hand or tactical protection. There is apparent contextual tension between line 377's 'phia truoc, ben canh chan' placement and line 389's instruction against directly in-front placement while moving; no pose-only ball-position judgement was introduced. No textbook numerical inconsistency was used to change a threshold. Source file has CRCRLF/mixed CR characters; citations were checked using raw bytes split on LF, matching the existing tests, to avoid universal-newline line-number shifts.

Validation:

- Baseline full suite before edits: 752 passed, 2 skipped.
- Owned regression suites: 193 passed (26 new gate cases plus 167 existing defense/dribble cases).
- Current full suite: 793 passed, 2 skipped in 24.17 s; this shared-workspace count includes tests added by parallel work outside Task A.
- Mandatory referee command: D:\NITS\.venv\Scripts\python tools\eval_false_sai.py -> 14 KHONG_DU_DU_LIEU, zero errors.
- New cases cover supported wrist runs, unsupported endpoints, short-gap interpolation, no cross-gap cycles, retained low-support abstention, masked free-arm aggregation, bilateral-hand ambiguity, independent-hand selection, precise early-exit reasons, no sliding jump dependency, crossing with unreliable floor or one missing ankle, no cross-gap sustained failure, view/support abstention, 32-pixel scale invariance, NaN/short inputs, JSON safety and unchanged inputs. Seven public caches have no-SAI sanity coverage. G4/G5 and other defense actions still have synthetic validation only; the real-clip defense sanity here is G3 only.

Machine-readable evidence: test_defense_dribble_gates_before.json and test_defense_dribble_gates_after.json retain all 14 full results, exact reasons, values, check tiers, coverage denominators and error lists. These local demonstration clips are not a coach-labelled accuracy dataset.
