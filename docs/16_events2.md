# Events2: internal event-timing validation

This report supersedes the floor-model timing limitations in the earlier events report. It does not establish technique accuracy or 90% textbook fidelity.

## Timing results and validation protocol

Exactly ten labelled jump clips form ten leave-one-clip-out folds. Duplicate subject filenames are excluded. The non-jumping free throw is evaluated only by the referee, not used to tune the jump detector. Six new parameters are searched over 144 configurations from `src/rules/events2_cv_thresholds.yaml`. For each fold, only the other nine clips' labels enter selection. The score is lexicographic: number of errors exceeding the user's 8-frame limit, abstentions, median absolute error, total absolute error. Configuration order deterministically breaks ties. A separate regression changes a held-out label and verifies that training selection is unchanged.

The final deployment configuration is selected on all ten training clips. All ten folds independently select that same configuration; consequently the two error tables coincide. This is internal validation of a method developed with unlabelled trajectories from this corpus, not an independent test or a claim about unseen cameras/actions. No clip ID, label lookup, or event annotation is used in detector inference.

| Event | In-sample answers | Median absolute error | LOCO answers | Median absolute error | LOCO maximum | Gross errors |
|---|---:|---:|---:|---:|---:|---:|
| Takeoff | 8/10 | 0.5 frames | 8/10 | 0.5 frames | 2 frames | 0 |
| Landing | 8/10 | 2.0 frames | 8/10 | 2.0 frames | 4 frames | 0 |
| Pose-only release proxy | 9/10 | 1.0 frames | 9/10 | 1.0 frames | 4 frames | 0 |

Signed errors below are prediction minus label. `-` means abstention. R is the pose-only proxy, not a nearest-to-label candidate selected after evaluation.

| Clip | In-sample T | L | R proxy | LOCO T | L | R proxy |
|---|---:|---:|---:|---:|---:|---:|
| plos_s001 | +0 | +0 | +4 | +0 | +0 | +4 |
| plos_s002 | +0 | -2 | +1 | +0 | -2 | +1 |
| plos_s003 | -1 | -1 | -3 | -1 | -1 | -3 |
| plos_s004 | -1 | -4 | -2 | -1 | -4 | -2 |
| plos_s005 | -2 | +0 | -2 | -2 | +0 | -2 |
| plos_s006 | +0 | -2 | +0 | +0 | -2 | +0 |
| plos_s007 | -1 | -3 | -1 | -1 | -3 | -1 |
| plos_s008 | - | - | +0 | - | - | +0 |
| plos_s009 | +0 | -2 | +0 | +0 | -2 | +0 |
| clips_E2_bball_youth_shot_05 | - | - | - | - | - | - |

## Method and evidence limits

Keypoints are Savitzky-Golay smoothed within contiguous confident runs and divided by median projected shoulder-to-hip torso length. Missing points are never bridged. Find interior hip minima with rise and fall; choose the dominant excursion, and abstain on competing excursions. Nearest hip maxima bracket the jump so running steps from the previous cycle do not win the foot search. Use the lowest visible sole across both feet: upward/downward velocity extrema estimate takeoff/landing. A single shared time offset maps these extrema towards contact. Independently estimated hip velocity boundaries must agree within the selected tolerance. Raw common acceleration is tested before smoothing to reject strong camera shake.

This primary trajectory path needs no fitted floor. The existing floor estimator remains available for walking and separately supported contacts. For plateau velocity traces, it can also supply boundaries if its jump agrees with the selected body apex, both feet have supported transitions, and floor residual is no larger than the **existing** contact-height tolerance. None of those inherited thresholds was tuned or relaxed. This secondary path supplies the triangular synthetic fixtures and s005; it cannot reselect the s001 floor model's wrong jump.

For aggregate estimates, `foot_specific=False`, `takeoff_foot=None`, and `landing_together=None`. The existing departure/landing lists contain a **single aggregate boundary**, not two invented per-foot events. Contact masks are all NaN and foot interval lists are cleared when separate contacts are unsupported; the rejected floor is kept only as `legacy_floor_diagnostic`. All existing rule consumers are guarded against missing per-foot details. The referee convention remains `max(departure_frames)-1` for takeoff and `min(landing_frames)` for landing.

Pose release finds its own dominant hip apex when none is supplied. It requires a visible raised shoulder/elbow/wrist near the apex and observed arm motion relative to the torso; an arm held overhead is insufficient. Its estimate is the midpoint of the local wrist-height peak and body apex. Similar-height arms can support timing while hand identity remains unknown. This is a strong body-apex timing prior: it cannot establish ball departure, finger release, or reliable early/late-release faults. It was measured on correct-form clips only. `is_proxy=True` and `contact_verified=False` are explicit. Reliability means observed input support, not probability of a correct event. The search radius is not an uncertainty bound; `uncertainty_frames=None` deliberately avoids claiming one.

`detect_shot_events` preserves the stricter `release` observation and adds `release_estimate`: prefer an observed ball departure; otherwise return a labelled pose proxy for shots with supplied joint confidences. Ball flight/rim measurements and B-tier technique checks still require the actual observed ball event. The ball detector thresholds, candidate policy, and observed release results are unchanged: only 1/11 unique ball releases, with candidates on 3/11 clips. The increased release answer rate is therefore **proxy timing**, not 9 observed ball releases.

Assumptions: upright image vertical and no unobservable smooth camera motion; single dominant jump. Pixel scale/translation and tested mild jitter are handled. No single-person 2D method here establishes arbitrary camera orientation, camera pan versus actual body translation, true foot-floor contact, force or pressure.

## Remaining abstentions and UNKNOWN tiers

| Clip / item | Remaining reason | Tier / limitation |
|---|---|---|
| s008 takeoff/landing | Hip and sole velocity boundaries disagree beyond the selected tolerance | R: contact timing unresolved; release proxy still available |
| Youth shot takeoff/landing/release | Too few confident torso samples for normalization | P input quality; no inferred timing |
| Free throw release | Multiple comparable body excursions; standing release needs ball evidence, which lacks a unique departure | B/R |
| Most per-foot takeoff identity and simultaneous landings | Aggregate extrema do not identify separate foot contacts | R |
| Gather, possession-anchored steps, ball path/spin, true release | No independent supported ball observations/context | B |
| Finger roll, wrist snap/contact, guide-hand separation | COCO-17 has no hand/finger keypoints | H |

## Textbook traceability and affected audit items

The source was read directly using LF line numbering (embedded standalone CRs must not be counted as new lines). Verified clauses include:

- E3 488: “Đạp mạnh 2 chân nhảy thẳng lên”; 493: “người nhảy lên đến điểm cao nhất”. Improved availability of the already cited `jump_apex` measurement. The floor model's longest interval no longer chooses the primary action.
- E4 511: “dùng sức nâng đùi phải lên trên”. The swing-thigh check now requires a separately supported unilateral takeoff; aggregate timing cannot identify the swing leg. This prevents a new false failure on the two-leg layup s006 without changing the knee threshold.
- E4 513: “hai chân rơi xuống đất cùng 1 lúc”. Bilateral landing remains unknown unless separate per-foot transitions establish it. Two identical copied aggregate times would not implement this clause.
- E4 513: “Khi hạ đùi phải thì bóng ra tay”; E9 590: “khi tay ném rổ chân hạ xuống”. Coordination with true release requires independent ball timing. `thigh_lowering` now declares tier B and requires `extras['release_frame']` inside the supported flight, instead of turning the body-apex timing prior into a technique failure. Synthetic correct/perturbed coordination tests supply an independent release and still pass/fail with the original error codes and thresholds. Static audit rows **83, 84 (E4), and 141 (E9)** are corrected to UNKNOWN_B without ball evidence.
- E4 510: “bật lên trên không hai tay bắt bóng”. Aggregate timing does not establish possession/gather or a complete foot-contact sequence; these remain unknown.

No new technique predicate or textbook numeric threshold was introduced. All emitted rule checks/errors retain their owning manifest's `textbook_lines`; `apply_verdict` is unchanged. No other actions' audit items are claimed fixed. I disagree with reading the original audit's E4 contact/step rows as exact physical implementations from 2D trajectories: the quoted contact clauses require evidence the aggregate detector does not provide. No new textual inconsistency was found. The forward-lunge caution in 494 and allowed backward-lean variant in 503 are different directions/variants; this work adds no lean or drift penalty.

## Every new guessed threshold

All six are `heuristic - needs calibration`; none is a textbook number. Torso units use projected median torso length, with no assumed centimetres.

| Parameter | Selected value | Unit | Search candidates |
|---|---:|---|---|
| smooth_seconds | 0.23 | s | [0.1, 0.17, 0.23] |
| search_seconds | 0.6 | s each side of apex | [0.6, 0.8] |
| min_excursion | 0.12 | torso lengths | [0.12, 0.2] |
| cue_tolerance | 0.2 | s | [0.1, 0.2] |
| boundary_offset | 0.033 | s | [0.0, 0.033, 0.067] |
| release_window | 0.1 | s each side of apex | [0.1, 0.17] |

The inherited fixed confidence, support fraction, polynomial degree, minimum torso size/duration, shake tests, arm-separation and secondary floor/contact tolerances are unchanged in `events_thresholds.yaml`; their full heuristic provenance is in `docs/14_events.md`. They are fixed legacy assumptions, not additional tuned parameters. The user's evaluation targets (8 clips, 3-frame median, 8-frame gross cutoff) are recorded separately in `tools/events2_validation_thresholds.yaml` and are not detector thresholds.

## Real correct-form verdict comparison

All 23 local subject files were evaluated before and after with the same assigned action and feet extras, without supplying inferred ball context or shooting hand. PLOS duplicate filenames are not independent evidence. s004 tip-in and s005 dunk use E3 only as event-consumer smoke routes, not action validation. Exactly these verdicts change:

| Subject | Action | Before | After | Why |
|---|---|---|---|---|
| plos_s002.ogv.npz | E9 | SAI | KHONG_DU_DU_LIEU | Separate support foot is unresolved; the former `takeoff_foot` failure cannot use aggregate boundaries. |

No new SAI verdict occurs among these files. This largely reflects conservative unknowns, not demonstrated technique accuracy. Detailed check/error/coverage snapshots are saved in `tools/events2_verdicts_before.json` and `tools/events2_verdicts_after.json`. During development, enabling knee-drive without a known support foot falsely marked s006 SAI; the evidence gate described above fixes that unsupported inference.

## Synthetic and suite validation

Generated parabolic jumps have known takeoff, landing and release-proxy times. Tests cover independent point noise, mild common camera jitter, strong camera shake (abstain), occluded ascent feet (abstain), running steps before takeoff, a tiny hop versus a full jump, two competing jumps, crouch with no sole lift, an overhead arm with no relative motion, different fps/pixel scales, NaN/short clips, and no promotion of aggregate events into per-foot contacts. Existing synthetic fault perturbations still flip to their cited SAI error codes. These generated cases are **synthetic only** validation outside the ten real jump examples; no real incorrect technique events or unseen-camera accuracy are established.

Focused command: `D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider tests\test_events.py tests\test_events2.py tests\test_shot_events.py`: **70 passed**.

Whole-suite command: `D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider`.

```text
751 passed, 2 skipped in 18.71s
```

This includes the citation guard. No referee, event/ball labels, judge.py, thresholds.yaml, or verdict.py was edited.

## Fidelity audit

Required command: `D:\NITS\.venv\Scripts\python tools\tier_audit.py docs\12_traceability_v2.csv docs\12_traceability_v2_after_events2.csv`.

```text
downgrades: {'key not declared for action -> UNKNOWN_R': 15, 'tier B -> UNKNOWN_B': 46, 'tier R -> UNKNOWN_R': 82, 'tier H -> UNKNOWN_H': 1}
corrected status: {'PROXY': 192, 'UNKNOWN_B': 126, 'UNKNOWN_H': 60, 'UNKNOWN_R': 200, 'NOT_IN_TEXTBOOK': 1}
observable=576 faithful-after-tier-correction=192 FIDELITY=33.3%
by group: {'A': '41/73', 'B': '4/27', 'C': '20/111', 'D': '6/25', 'E': '47/192', 'F': '0/27', 'G': '39/52', 'H': '8/32', 'I': '27/37'}
```

Before: **195/576 = 33.9%**. After: **192/576 = 33.3%**. Three rows formerly claimed as pose proxies are correctly downgraded to UNKNOWN_B: E4/E9 thigh coordination with actual ball release. This removes an overstated capability; the audit does not measure the event-timing improvement. The >=90% fidelity bar is **not achieved**. The remaining static counts (126 UNKNOWN_B, 60 UNKNOWN_H, 200 UNKNOWN_R and one NOT_IN_TEXTBOOK row) are not claimed resolved by this task.

## Required referee output before

```text
clip                               | label R,T,L        | takeoff err | landing err | release: nearest ball cand | unique | pose proxy
plos_s001                          | 64,63,76               |         -27 |         +20 |                         +1 |    -   |   -  
plos_s002                          | 82,77,92               |          -3 |          +0 |                         +1 |    -   |   -  
plos_s003                          | 87,79,95               |         -   |         -   |                        -   |    -   |   -  
plos_s004                          | 54,44,61               |         -   |         -   |                        -   |    -   |   -  
plos_s005                          | 54,45,64               |          -2 |          +0 |                        -   |    -   |   -  
plos_s006                          | 68,63,77               |         -   |         -   |                        -   |    -   |   -  
plos_s007                          | 72,66,82               |         -   |         -   |                         +0 |     +0 |   -  
plos_s008                          | 80,73,90               |         -   |         -   |                        -   |    -   |   -  
plos_s009                          | 94,88,103              |         -   |         -   |                        -   |    -   |   -  
clips_E2_bball_youth_shot_05       | 110,94,113             |         -   |         -   |                        -   |    -   |   -  
clips_E2_marianna_tolo_freethrow   | 52,None,None           |         -   |         -   |                        -   |    -   |   -  

SUMMARY (errors in frames, pred - label; 30 fps so 3 frames = 0.1 s)
  takeoff (jump clips only)            answers  3/10  median |err|  3.0  within +-2:  1  within +-5:  2  bias -3.0
  landing (jump clips only)            answers  3/10  median |err|  0.0  within +-2:  2  within +-5:  2  bias +0.0
  release: nearest ball candidate      answers  3/11  median |err|  1.0  within +-2:  3  within +-5:  3  bias +1.0
  release: unique ball-based answer    answers  1/11  median |err|  0.0  within +-2:  1  within +-5:  1  bias +0.0
  release: pose-only proxy             answers  0/11
```

## Required referee output after

```text
clip                               | label R,T,L        | takeoff err | landing err | release: nearest ball cand | unique | pose proxy
plos_s001                          | 64,63,76               |          +0 |          +0 |                         +1 |    -   |    +4
plos_s002                          | 82,77,92               |          +0 |          -2 |                         +1 |    -   |    +1
plos_s003                          | 87,79,95               |          -1 |          -1 |                        -   |    -   |    -3
plos_s004                          | 54,44,61               |          -1 |          -4 |                        -   |    -   |    -2
plos_s005                          | 54,45,64               |          -2 |          +0 |                        -   |    -   |    -2
plos_s006                          | 68,63,77               |          +0 |          -2 |                        -   |    -   |    +0
plos_s007                          | 72,66,82               |          -1 |          -3 |                         +0 |     +0 |    -1
plos_s008                          | 80,73,90               |         -   |         -   |                        -   |    -   |    +0
plos_s009                          | 94,88,103              |          +0 |          -2 |                        -   |    -   |    +0
clips_E2_bball_youth_shot_05       | 110,94,113             |         -   |         -   |                        -   |    -   |   -  
clips_E2_marianna_tolo_freethrow   | 52,None,None           |         -   |         -   |                        -   |    -   |   -  

SUMMARY (errors in frames, pred - label; 30 fps so 3 frames = 0.1 s)
  takeoff (jump clips only)            answers  8/10  median |err|  0.5  within +-2:  8  within +-5:  8  bias -0.5
  landing (jump clips only)            answers  8/10  median |err|  2.0  within +-2:  6  within +-5:  8  bias -2.0
  release: nearest ball candidate      answers  3/11  median |err|  1.0  within +-2:  3  within +-5:  3  bias +1.0
  release: unique ball-based answer    answers  1/11  median |err|  0.0  within +-2:  1  within +-5:  1  bias +0.0
  release: pose-only proxy             answers  9/11  median |err|  1.0  within +-2:  7  within +-5:  9  bias +0.0
```
