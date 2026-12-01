Task B: action windows and E2/E3/E4 gate audit (2026-12-01).

Implemented and tested the genuine gate defects. The unchanged referee still returns KHONG_DU_DU_LIEU on all 14 automatic public-clip trials, with zero SAI. Declaring the right hand on s001 still gives DUNG. No technique, confidence, coverage, or textbook threshold was loosened to obtain a verdict. DUNG describes evaluated proxies only.

The task note did not exactly match this checkout: before any edit, s006 already passed its torso gate and s008 had 94.34% raw torso support at confidence 0.6 and 100% at the event detector confidence 0.3. Both already evaluated arm_raise. Their remaining abstentions came from the feet adapter. The captured before.json is the baseline used here; legacy data/open/plos test fixtures are distinct from the real data/pose2 caches.

Changes made:

- Added src/action_window.py and src/rules/action_window_thresholds.yaml. Selection precedes the E2/E3/E4 gates: a dominant supported interior hip rise/fall anchors the action; E2 can use wrist elevation relative to the shoulders when no hip apex exists. Equal competing apices and missing/truncated evidence remain unknown. No gaps are bridged by segmentation. Metrics report half-open original-frame bounds, anchor, method, candidate prominences and reason.
- E2/E3 torso and shooting-arm support gates use the selected action interval. A complete action with unrelated missing run-up/recovery therefore remains evaluable. Input arrays, feet arrays and independent ball/context frames keep their original alignment. Supported full-clip context can still supply the constant median torso scale; if global support is insufficient, only the selected supported torso supplies that scale.
- The shared release gate now requires the shooting arm and torso near the candidate release. Guide-wrist support and earlier preparation support are checked by the rules that actually use them. Missing shooting-arm preparation leaves the set point/kinetic chain unknown while preserving an observed final extension. Missing or ambiguous shooting-arm identity still prevents automatic selection.
- E3 now tests body rise/fall through the selected action interval instead of the 0.13-second arm follow-through interval. A slow but complete descent is no longer incorrectly called a missing jump. True ball release/apex timing remains B and unknown without ball evidence.
- E4 accepts extras["shooting_hand"] consistently. Hand inference checks observed wrists at the selected peak rather than requiring wrist visibility throughout unrelated run-up/recovery. Each measured trajectory retains its own confidence/support requirements.
- Added src.events.foot_events_in_window: when whole-clip torso support fails, normalize/detect using the contiguous observed torso run containing the selected action anchor. Retain the full supported run for floor fitting, restore original event-frame IDs, and pad excluded contact masks with NaN. No contact is invented. Existing fully supported event paths remain unchanged.
- Quality reasons now identify actual torso fractions or ambiguous windows. Foot diagnostics expose hip/sole boundary frames and disagreement in seconds. Ball-dependent unknown reasons retain their ball prerequisite even when foot detection fails.

Per-clip mandatory self-check. K = KHONG_DU_DU_LIEU; D = DUNG. Counts are pass/fail/unknown over all quality checks, including noncore diagnostics; coverage_P and coverage_all use the fixed core denominators. The full named checks and reasons are in gates_B_before.json and gates_B_after.json. Both declared hands and automatic selection were tried for every E2/E3 clip.

| Clip | Hand | Before verdict | Before P / all | Before pass/fail/unknown | After verdict | After P / all | After pass/fail/unknown |
|---|---|---|---|---|---|---|---|
| D1/mart570_dribble_low_right.mp4 | auto | K | 0.0000 / 0.0000 | 0/0/7 | K | 0.0000 / 0.0000 | 0/0/7 |
| D1/mart570_dribble_low_left.mp4 | auto | K | 0.0000 / 0.0000 | 0/0/7 | K | 0.0000 / 0.0000 | 0/0/7 |
| D1/mart570_dribble_high.mp4 | auto | K | 0.0000 / 0.0000 | 0/0/7 | K | 0.0000 / 0.0000 | 0/0/7 |
| D1/mart570_dribble_crossover.mp4 | auto | K | 0.0000 / 0.0000 | 0/0/9 | K | 0.2000 / 0.1667 | 1/0/9 |
| D1/mart570_dribble_protect.mp4 | auto | K | 0.0000 / 0.0000 | 0/0/7 | K | 0.0000 / 0.0000 | 0/0/7 |
| D1/bball_youth_dribble_01.ogv | auto | K | 0.0000 / 0.0000 | 0/0/7 | K | 0.0000 / 0.0000 | 0/0/7 |
| E2/plos_pone_s001_set_shot.ogv | auto | K | 0.0000 / 0.0000 | 0/0/14 | K | 0.0000 / 0.0000 | 0/0/14 |
| E2/plos_pone_s001_set_shot.ogv | left | K | 0.0000 / 0.0000 | 0/0/14 | K | 0.1667 / 0.0769 | 1/0/13 |
| E2/plos_pone_s001_set_shot.ogv | right | D | 0.6667 / 0.3077 | 4/0/9 | D | 0.6667 / 0.3077 | 4/0/9 |
| E2/marianna_tolo_freethrow.ogv | auto | K | 0.0000 / 0.0000 | 0/0/14 | K | 0.0000 / 0.0000 | 0/0/14 |
| E2/marianna_tolo_freethrow.ogv | left | K | 0.0000 / 0.0000 | 0/0/14 | K | 0.0000 / 0.0000 | 0/0/14 |
| E2/marianna_tolo_freethrow.ogv | right | K | 0.0000 / 0.0000 | 0/0/14 | K | 0.0000 / 0.0000 | 0/0/14 |
| E2/bball_youth_shot_05.ogv | auto | K | 0.0000 / 0.0000 | 0/0/14 | K | 0.0000 / 0.0000 | 0/0/14 |
| E2/bball_youth_shot_05.ogv | left | K | 0.0000 / 0.0000 | 0/0/14 | K | 0.0000 / 0.0000 | 0/0/14 |
| E2/bball_youth_shot_05.ogv | right | K | 0.0000 / 0.0000 | 0/0/14 | K | 0.0000 / 0.0000 | 0/0/14 |
| E3/plos_pone_s009_jump_shot.ogv | auto | K | 0.0000 / 0.0000 | 0/0/17 | K | 0.0000 / 0.0000 | 0/0/17 |
| E3/plos_pone_s009_jump_shot.ogv | left | K | 0.0000 / 0.0000 | 0/0/17 | K | 0.0000 / 0.0000 | 0/0/17 |
| E3/plos_pone_s009_jump_shot.ogv | right | K | 0.0000 / 0.0000 | 0/0/17 | K | 0.0000 / 0.0000 | 0/0/17 |
| E4/plos_pone_s003_layup_1leg.ogv | auto | K | 0.0000 / 0.0000 | 0/0/20 | K | 0.0000 / 0.0000 | 0/0/19 |
| E4/plos_pone_s006_layup_2leg.ogv | auto | K | 0.2000 / 0.0667 | 1/0/18 | K | 0.2000 / 0.0667 | 1/0/18 |
| E4/plos_pone_s008_layup_run.ogv | auto | K | 0.2000 / 0.0667 | 1/0/18 | K | 0.2000 / 0.0667 | 1/0/18 |
| G3/bball_youth_defense_footwork_06.ogv | auto | K | 0.0000 / 0.0000 | 0/0/9 | K | 0.1250 / 0.1250 | 1/0/8 |

D1 and G3 are outside Task B ownership. Their changed check counts/coverage in the shared workspace are included for an honest snapshot; no defense/dribble files were edited in this task and these changes are not attributed to Task B.

Automatic windows in the owned real caches:

| Clip | Window [start,end) | Anchor | Method / fallback |
|---|---|---|---|
| E2/plos_pone_s001_set_shot.ogv | [44,93) | 68 | primary_hip_apex: Dominant supported interior rise/fall; timing proxy only |
| E2/marianna_tolo_freethrow.ogv | [0,134) | None | full_clip: Multiple similarly prominent action apices; automatic window ambiguous |
| E2/bball_youth_shot_05.ogv | [0,210) | None | full_clip: No supported interior action apex; original quality gates retained |
| E3/plos_pone_s009_jump_shot.ogv | [0,133) | None | full_clip: No supported interior action apex; original quality gates retained |
| E4/plos_pone_s003_layup_1leg.ogv | [0,116) | None | full_clip: No supported interior action apex; original quality gates retained |
| E4/plos_pone_s006_layup_2leg.ogv | [43,92) | 67 | primary_hip_apex: Dominant supported interior rise/fall; timing proxy only |
| E4/plos_pone_s008_layup_run.ogv | [55,104) | 79 | primary_hip_apex: Dominant supported interior rise/fall; timing proxy only |

Exact remaining conditions in the owned real clips:

- E2 s001 automatic: wrist minima are closer than the existing 0.03-torso arm-separation tolerance. A pose-only rule cannot choose the shooter. Right declared: four of six P core checks pass, coverage_P=0.6667 and coverage_all=4/13; DUNG. Kinetic chain remains unknown because projected shoulder-to-elbow length is 0.17072 torso at frame 58, below the unchanged 0.18 visibility tolerance. Basket-facing stance and ball/hand checks remain unknown.
- E2 s001 left declared: the old all-window release gate discarded everything for a low-confidence left wrist at preparation frame 44. The observed final extension now passes, giving coverage_P=1/6 and coverage_all=1/13. Preparation/set-point and chain evidence still contain the gap. The result remains K because one P check is below the unchanged minimum of two and below 0.5 coverage. The declared left hand is a sensitivity trial, not evidence that it was the real shooting hand.
- E2 Marianna Tolo: raw torso support is 101/134=0.7537, below 0.8. Two supported hip apices at frames 93 and 110 have prominences 0.24663 and 0.24438 torso; their difference is below the segmentation ambiguity margin 0.12. There is no defensible unique automatic action window. Both hands abstain. No confidence threshold was reduced to rescue it.
- E2 bball_youth_shot_05: raw torso support is 95/210=0.4524, below 0.8. At that confidence there is no supported interior action apex; wrist confidence/occlusion prevents selecting a supported alternative. Both hands abstain. Feet also cannot cross-check the candidate ascent because of occlusion.
- E3 s009: raw torso support alone looks sufficient (127/133=0.9549), but the left shoulder/elbow/wrist triple has zero supported frames at confidence 0.6; the right triple has 0.9774 support after bounded filling. Automatic identity is ambiguous; left declared is unobserved. Right declared selects a spurious wrist event at frame 3 with only eight available event frames (0.267 s), below the existing 0.6 s minimum duration. The event is now explicitly rejected as truncated before any technique failure. The cache contains no supported body rise/fall. Comparing numeric keypoints to data/pose2/overlays/clips_E3_plos_pone_s009_jump_shot.ogv.jpg reveals that the cache follows a painted wall figure, not the real player; for example its initial nose y=97 and hip y~233 are far above the actual player shown in the overlay. Pose extraction/identity correction is outside the owned files. The old data/open/plos/s009_pose.npz fixture is different and continues to pass its existing tests.
- E4 s003: only 40/116=0.3448 frames have supported torso; approximately 66% of frames are missing. There is no supported action apex. The existing 0.8 layup torso quality gate and 0.6 event torso gate both fail. Rise=0.0651 torso and fall=0 around the only usable local minimum cannot establish a jump. Abstaining is correct. A confident static posture is not a release event.
- E4 s006: torso gate passes (100%). arm_raise passes at frame 72. The foot detector supports only an aggregate flight proxy, frames [64,75), with hip apex 67 and unresolved last support foot/bilateral landing. As a result takeoff_foot, landing, hang_time and knee_drive remain unknown in the feet adapter, leaving only 1/5 P checks. Hip/sole cue disagreement is 0.1001 s, within 0.2 s, but that does not establish two independent foot-contact histories. The earlier thigh observation 0.28590 torso versus 0.25 is not a defensible failure without identifying the actual swing leg/phase; the adapter correctly leaves it unknown. A filename containing "2leg" is not evidence to assign an E4 takeoff error.
- E4 s008: torso gate passes. arm_raise passes at frame 81. Hip/sole takeoff cues are frames 72/74; landing cues are 90/84. Six frames at 29.97003 fps equal 0.2002 s, exceeding the existing 0.2 s tolerance. Foot-specific checks remain unknown, so coverage_P stays 1/5. This marginal disagreement is documented rather than rounding/loosening the threshold just to obtain a verdict. Independent ball gather/release is still absent for step count, thigh-lowering coordination, elbow at true release, ball path and release/apex timing.

Final SAI audit: no real public trial, including either declared hand, returns SAI. During development, removing the guide-wrist dependency exposed a false arm-raise failure on the s009 mural pose. Requiring the already-defined minimum observed event duration at the actual clip boundary removed that artefact; the cached-pose regression test locks this down. No shot error was inferred from the mural, uncertain support leg, ball proxy, or noisy knee projection.

All added numeric segmentation choices are heuristic and need calibration (the YAML records value, unit and source for every entry):

| Key | Value | Unit | Source |
|---|---|---|---|
| confidence | 0.6 | score | heuristic - needs calibration |
| min_torso | 1.0 | pixel | heuristic - needs calibration |
| min_duration | 0.6 | s | heuristic - needs calibration |
| smooth_window | 0.17 | s | heuristic - needs calibration |
| smooth_order | 2 | polynomial_degree | heuristic - needs calibration |
| search_radius | 0.8 | s_each_side | heuristic - needs calibration |
| min_excursion | 0.18 | torso | heuristic - needs calibration |
| ambiguity_margin | 0.12 | torso | heuristic - needs calibration |
| pre_window | 0.8 | s | heuristic - needs calibration |
| post_window | 0.8 | s | heuristic - needs calibration |

These operational choices reuse the existing confidence/SG/duration conventions and 0.8 s event context; 0.18 torso excursion and 0.12 torso dominance margin define the new segmenter. They are not textbook numbers and are not calibrated accuracy claims. No existing thresholds YAML was changed. The 0.6 s event duration was already defined for the shot judge; its application to severely truncated edge candidates is a gate fix.

Textbook review: source LF lines 453/455/477 cover preparation and kinetic chain; 488/493/496 specify body apex and true release; 511/512 tie the swing thigh, shooting arm and ball to the layup phases; 522 describes no aerial pause. No new textual inconsistency was found. Existing nuance remains: line 496 describes late release, while line 503 permits backward fadeaway and line 502 permits a short shooting-arm range close to the basket. Consequently wrist/body proxies cannot certify release, force, 3D balance or forbid those permitted variants. No textbook clause or textbook-sourced threshold was changed.

Validation:

- Added 17 tests in tests/test_action_window.py: window invariance and nonmutation; E2/E3 missing unrelated clip edges; guide-wrist and shooting-preparation gap isolation plus correct low-elbow sensitivity; slow E3 descent; standing wrist-based selection; multiple-action ambiguity; local feet normalization and restored original frames; supplied E4 hand; short/NaN/zero-confidence/occluded-apex abstention; real cached s009 and s008 regressions; threshold provenance.
- Existing E2/E3, layup, event and ball tests were kept intact. The final whole-workspace run passed: 795 passed, 2 skipped in 20.67 s, recorded in gates_B_pytest.txt. Other tasks added tests concurrently, so the total exceeds the task note's 752.
- Mandatory referee command: D:\NITS\.venv\Scripts\python tools\eval_false_sai.py. Recorded in gates_B_referee.txt: 14 KHONG_DU_DU_LIEU, zero errors. tools/eval_false_sai.py was not edited.
- Reproduce the table data: D:\NITS\.venv\Scripts\python tools\gates_b_audit.py agent_prompts\gates_B_after.json. This uses cached pose only and no ball/network/model inference.

Files edited: src/rules/judge.py (E2/E3), src/rules/layup.py, src/rules/event_checks.py, src/events.py. Files added: src/action_window.py, src/rules/action_window_thresholds.yaml, tests/test_action_window.py, tools/gates_b_audit.py, and the audit/report artifacts in agent_prompts. verdict.py, registry.py, judge_video.py, tools/eval_*.py, defense/dribble files, source textbook and existing thresholds were not edited.

Limits: real public outcomes remain mostly unknown because the current caches lack correct subject tracks or independently reliable foot/ball/hand evidence. Synthetic tests prove the gate fixes and error sensitivity, not classification accuracy or complete technique correctness. Improving those inputs requires pose/subject correction and ball/foot observations, not a lower rule threshold.
