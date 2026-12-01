# Shared verdict policy

2026-11-09: tier P includes optional Halpe26 foot landmarks. Declared tiers stay fixed when feet are missing; runtime checks abstain with the missing-input reason. Shared verdict.py is unchanged. See [14_events.md](14_events.md) for exact conversions, new fixed prerequisites and real-data limits.

`src/rules/verdict.py::apply_verdict` is used by E2/E3, defense,
dribble/movement, passing/catching and layup/hook/drive. All existing entry
points remain available; each module also exports `SUPPORTED` and a named
`judge_<group>` entry point. Action selection is supplied by the caller.

## Decision and compatibility

Every check has a `tier` and `core` flag in `quality.checks`:

| Tier | Required evidence |
|---|---|
| P | COCO-17 pose, subject to confidence, projection and event-proxy gates |
| B | Ball observations, including independently observed ball gather |
| R | External contact/event timing, court, opponent or rule context |
| H | Hand/finger landmarks or orientation unavailable in COCO-17 |

Classify by the entire prerequisite: a knee measurement restricted to a
contact-defined takeoff is R, even though its final coordinates are pose.
Tiers and denominators do not change when optional evidence is supplied.
Unknown P checks remain in the P denominator; B/R/H never dilute it.

1. Any **evaluated core** failure, at any tier, gives `SAI` even if quality or
   coverage is insufficient.
2. Otherwise a failed quality gate, fewer than `min_evaluable_P` evaluated P
   core checks, or `coverage_P < coverage_P_threshold` gives `KHONG_DU_DU_LIEU`.
3. Otherwise the verdict is `DUNG`: no evaluated core check failed, with enough
   pose evidence; it does not certify complete textbook technique.

`coverage_P = evaluable_P / total_P`; `coverage_all` is evaluated core checks
across all tiers divided by all core checks. Empty denominators give zero.
**`coverage` now aliases `coverage_P` for backward compatibility.** This changes
its meaning for mixed-tier actions. `quality.core_total/core_evaluated` retain
their all-tier meaning; use `quality.total_P/evaluable_P` for the pose counts.
Legacy module YAML `coverage`/`coverage_threshold` keys remain readable but no
longer control decisions. The sole active policy is `verdict_thresholds.yaml`.

All original fields remain. `unchecked` contains `check`, legacy `rule`, `tier`
and a reason, including diagnostic unknowns outside the core. `quality.unknown`
retains the list of check names. `quality.quality_gate_passed` and
`quality_gate_reason` expose the module's prerequisites. `quality.policy_thresholds`
records the active policy and provenance. Explicit per-action overrides are
supported by `apply_verdict(..., overrides={key: YAML_entry})`; none are used now.

Quality gates retain supported duration/torso requirements. Shots additionally
require an unambiguous arm and supported interior release window; passing
requires a supported arm trajectory and interior reach/extension event;
dribble/movement retains its defining cycle/run/stop/turn event and A3/A4
direction gates. Layup requires the existing duration and torso scale plus the
existing 80% torso-support tolerance. These gates do not turn missing data into
a technique error. No technical detection threshold was relaxed.

## Tier assignments that affect coverage

| Module/action | P core checks | Other core checks |
|---|---|---|
| E2/E3 | Existing 6/7 pose proxies, including projected stance and apex proxies | None; ball release B, wrist/fingers H and forward context R remain diagnostic unknowns |
| Defense | Knee, width, balance, hands, foot_alignment; slides also bob/cross | Slides' step_sequence R; opponent context R is diagnostic |
| Dribble/movement | Existing pose proxies; A8/A9 also post_stop_sway | A10 pivot_foot_drift R |
| Passing | Preparation/reach, extension/give, wrist trajectory/recovery, finish, chain, step and variant pose proxies | ball_release/contact/bounce B; C1 wrist_use_hold H |
| E4/E7/E8 | apex_timing, lean (2) | step_count, gather_airborne, step_length, step_low, takeoff_foot, knee_drive, hang_time, landing R; catch_support B |
| E5 | apex_timing, lean, release_extension (3) | Same R/B dependencies as E4 |
| E6 | apex_timing, lean, release_extension (3) | Step/contact checks R; single-hand takeoff and catch support excluded |
| E9 | hook_arm (1) | takeoff_foot, knee_drive R |
| F1/F2 | None | drive_step and pivot_release R |

A8/A9 sway and A10 pivot drift previously generated verdict-changing errors
outside the declared core. They are now explicit core checks so those failures
retain their effect under the shared policy. This changes their denominators.
Foot alignment/direction remains P **unknown**: COCO-17 has no toes/heels; it is
not assigned H, which specifically denotes hands/fingers.

E9 can still abstain at 1/1 P because the minimum is two. F1/F2 have no pose-only
core checks and therefore abstain unless an evaluated core check fails. E5
apex/lean remain unknown when no matching taxonomy error code exists; a measured
value alone is not a pass. These limitations are not hidden by an override.

## Coach-facing evidence

`evidence_level` depends on **pose coverage only**: `thap` below 0.6,
`trung_binh` below 0.85, otherwise `cao`. It is neither accuracy nor confidence
and can be `cao` even while the minimum count forces abstention.
`evidence_note_vi` always explains this scope and names missing B/H/R evidence.
`message_vi` gives one Vietnamese sentence with the verdict, pose count and
unchecked evidence categories, for example:

> ĐÚNG theo 2/2 tiêu chí đo được bằng khung xương đã đánh giá, chưa bảo đảm toàn bộ kỹ thuật; chưa kiểm tra: bóng, bàn tay/ngón tay, bối cảnh hoặc thời điểm sự kiện.

## Thresholds and preprocessing choices

Every entry below has `value`, `unit`, and `source: heuristic - needs calibration`
in its YAML. None is a textbook measurement or fitted to the real clips.

| File/key | Value | Unit | Status |
|---|---:|---|---|
| verdict_thresholds.yaml / min_evaluable_P | 2 | checks | New shared minimum |
| verdict_thresholds.yaml / coverage_P_threshold | 0.5 | fraction | New shared P policy; replaces module-specific all-tier policies |
| verdict_thresholds.yaml / evidence_medium | 0.6 | fraction | New evidence label boundary |
| verdict_thresholds.yaml / evidence_high | 0.85 | fraction | New evidence label boundary |
| layup_thresholds.yaml / smooth_window | 0.17 | s | New Savitzky–Golay window |
| layup_thresholds.yaml / smooth_order | 2 | polynomial_degree | New Savitzky–Golay degree |
| dribble_move_thresholds.yaml / smooth_order | 2 | polynomial_degree | Replaces moving-average filter with Savitzky–Golay, using the unchanged window duration |
| layup_thresholds.yaml / max_steps | 2 | contacts | Existing number, provenance corrected to heuristic: textbook two steps do not define this generic touchdown-count legality proxy |

All technical error thresholds retain their values. All modules now smooth
supported joint runs with Savitzky–Golay without crossing remaining occlusions,
then use a constant supported torso scale (passing's constant scale division
commutes with the linear filter). Layup still never interpolates missing input.
Its synthetic guide-hand, lean, catch and drive-step fixtures now last several
frames instead of single-frame teleports so smoothing does not erase the test
event. The same fault codes must still be detected; this is software sensitivity
testing, not validation of biomechanics.

## Real local clips and limitations

These are correct-form exemplars, not a positive/negative accuracy dataset.
Pose-only `judge_layup(..., "E4")`, after smoothing:

| Clip | Verdict | P coverage | All-core coverage | Apex lag (s) | Trunk lean (degrees) | Errors |
|---|---|---|---|---:|---:|---|
| s003 | DUNG | 2/2 | 2/11 | -0.03337 | 13.57791 | None |
| s006 | DUNG | 2/2 | 2/11 | 0.06673 | 3.75162 | None |
| s008 | DUNG | 2/2 | 2/11 | 0.03337 | 9.21704 | None |

Only apex timing from the highest-wrist proxy and image-plane lean pass. Actual
ball release, gather, takeoff/landing contacts, step count, catch security and
finger action remain unknown. Thus `cao` here means all **two** declared P
proxies were evaluated, not high confidence in the entire layup.

s002 hook remains unknown at 0/1 P because the shooting arm is ambiguous;
s007 hook remains unknown at 1/1 P because it cannot meet the minimum of two.
Neither has an evaluated failure. E2 s001 and E3 s009 remain DUNG without errors;
kinetic-chain checks remain unknown due to projected short arm segments.
s009 dribble remains DUNG with 2/4 P. The s003/s006/s008 A1 run-up segments
remain unknown/DUNG/unknown, respectively: poor profile/shoulder support or a
long pose gap still prevent evaluation. Tip-ins/dunks remain unsupported.
No real exemplar in these checks newly produces SAI. Defense and passing have
no real clips here: **validated on synthetic only**. E5/E6/E7/E8/F1/F2 likewise
have synthetic validation only; no accuracy is claimed for any action.

Textbook inconsistencies remain explicit. E4's error discussion says both
“chưa đến điểm cao nhất” and “Bóng rời tay muộn” in the same item; the apex
proxy allows either early or late failure without claiming to resolve that
wording. Defense's duplicated stance title and conflicting width descriptions
remain documented in [05_defense.md](05_defense.md). The textbook's two-step
description is not a complete travelling rule; contact counting stays R and
its numeric operational allowance is now honestly labelled heuristic.

## Verification in this workspace

Focused command:

```powershell
D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider tests\test_rules_e2.py tests\test_rules_defense.py tests\test_rules_dribble_move.py tests\test_rules_passing.py tests\test_rules_layup.py tests\test_verdict.py
```

The policy tests cover tier-independent failure precedence, quality gates,
minimum counts, inclusive coverage/evidence boundaries, per-action overrides,
fixed early-exit denominators, all module schemas on short/NaN input, provenance
and the three real layups. A sustained trunk-lean perturbation of real s003
flips DUNG to SAI/E4b using the unchanged technical threshold. Existing
synthetic fault/code regressions remain. Result: **273 passed** across the five
rule suites and policy suite (39 policy tests).

The requested exact full-suite command was run. Collection stops with three
`WinError 5` permission errors in `.test_tmp_dribble_move_20261109_b`,
`label_test_run_01`, and `passing_pytest_50f091ae18ee486c99fd769cc2d80ee6`.
An explicit enumeration of every `tests/test*.py` file gets **316 passed,
2 skipped, 18 setup errors**. All 18 errors are label-tool temporary-fixture
creation failures at `C:/Users/toanm/AppData/Local/Temp/pytest-of-toanm`.
No permissions or unrelated files were changed. A clean full-suite pass
cannot be claimed in this environment.
