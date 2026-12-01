"""Append the reproducible events2 report from saved local command outputs."""
from pathlib import Path
import json
import sys
import yaml

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def read(name):
    raw=(ROOT/'tools'/name).read_bytes()
    return raw.decode('utf16' if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig').replace('\r','').strip()


def main():
    cv=json.loads(read('events2_cv_results.json'))
    before=json.loads(read('events2_verdicts_before.json'))
    after=json.loads(read('events2_verdicts_after.json'))
    limits=yaml.safe_load((ROOT/'src/rules/events2_thresholds.yaml').read_text(encoding='utf8'))
    lines=['# Events2: internal event-timing validation',
           '\nThis report supersedes the floor-model timing limitations in the earlier events report. '
           'It does not establish technique accuracy or 90% textbook fidelity.',
           '\n## Timing results and validation protocol',
           '\nExactly ten labelled jump clips form ten leave-one-clip-out folds. Duplicate subject '
           'filenames are excluded. The non-jumping free throw is evaluated only by the referee, '
           'not used to tune the jump detector. Six new parameters are searched over 144 configurations '
           'from `src/rules/events2_cv_thresholds.yaml`. For each fold, only the other nine clips\' '
           'labels enter selection. The score is lexicographic: number of errors exceeding the '
           'user\'s 8-frame limit, abstentions, median absolute error, total absolute error. '
           'Configuration order deterministically breaks ties. A separate regression changes a '
           'held-out label and verifies that training selection is unchanged.',
           '\nThe final deployment configuration is selected on all ten training clips. All ten '
           'folds independently select that same configuration; consequently the two error tables '
           'coincide. This is internal validation of a method developed with unlabelled trajectories '
           'from this corpus, not an independent test or a claim about unseen cameras/actions. '
           'No clip ID, label lookup, or event annotation is used in detector inference.',
           '\n| Event | In-sample answers | Median absolute error | LOCO answers | Median absolute error | LOCO maximum | Gross errors |',
           '|---|---:|---:|---:|---:|---:|---:|']
    for key,title in [('T','Takeoff'),('L','Landing'),('Rp','Pose-only release proxy')]:
        a,b=cv['in_sample'][key],cv['loco'][key]
        lines.append(f"| {title} | {a['answers']}/{a['denominator']} | {a['median_abs']} frames | {b['answers']}/{b['denominator']} | {b['median_abs']} frames | {b['max_abs']} frames | {b['gross']} |")
    lines += ['\nSigned errors below are prediction minus label. `-` means abstention. '
              'R is the pose-only proxy, not a nearest-to-label candidate selected after evaluation.',
              '\n| Clip | In-sample T | L | R proxy | LOCO T | L | R proxy |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for row in cv['rows']:
        cells=[]
        for field in ('in_sample','loco'):
            for key in ('T','L','Rp'):
                v=row[field][key]
                cells.append('-' if v is None else f"{v-row['truth'][key]:+d}")
        lines.append('| '+row['clip']+' | '+' | '.join(cells)+' |')
    lines += ['\n## Method and evidence limits',
              '\nKeypoints are Savitzky-Golay smoothed within contiguous confident runs and divided '
              'by median projected shoulder-to-hip torso length. Missing points are never bridged. '
              'Find interior hip minima with rise and fall; choose the dominant excursion, and '
              'abstain on competing excursions. Nearest hip maxima bracket the jump so running '
              'steps from the previous cycle do not win the foot search. Use the lowest visible '
              'sole across both feet: upward/downward velocity extrema estimate takeoff/landing. '
              'A single shared time offset maps these extrema towards contact. Independently '
              'estimated hip velocity boundaries must agree within the selected tolerance. '
              'Raw common acceleration is tested before smoothing to reject strong camera shake.',
              '\nThis primary trajectory path needs no fitted floor. The existing floor estimator '
              'remains available for walking and separately supported contacts. For plateau velocity '
              'traces, it can also supply boundaries if its jump agrees with the selected body apex, '
              'both feet have supported transitions, and floor residual is no larger than the '
              '**existing** contact-height tolerance. None of those inherited thresholds was tuned '
              'or relaxed. This secondary path supplies the triangular synthetic fixtures and s005; '
              'it cannot reselect the s001 floor model\'s wrong jump.',
              '\nFor aggregate estimates, `foot_specific=False`, `takeoff_foot=None`, and '
              '`landing_together=None`. The existing departure/landing lists contain a **single '
              'aggregate boundary**, not two invented per-foot events. Contact masks are all NaN '
              'and foot interval lists are cleared when separate contacts are unsupported; the '
              'rejected floor is kept only as `legacy_floor_diagnostic`. All existing rule consumers '
              'are guarded against missing per-foot details. The referee convention remains '
              '`max(departure_frames)-1` for takeoff and `min(landing_frames)` for landing.',
              '\nPose release finds its own dominant hip apex when none is supplied. It requires '
              'a visible raised shoulder/elbow/wrist near the apex and observed arm motion relative '
              'to the torso; an arm held overhead is insufficient. Its estimate is the midpoint of '
              'the local wrist-height peak and body apex. Similar-height arms can support timing '
              'while hand identity remains unknown. This is a strong body-apex timing prior: it '
              'cannot establish ball departure, finger release, or reliable early/late-release '
              'faults. It was measured on correct-form clips only. `is_proxy=True` and '
              '`contact_verified=False` are explicit. Reliability means observed input support, '
              'not probability of a correct event. The search radius is not an uncertainty bound; '
              '`uncertainty_frames=None` deliberately avoids claiming one.',
              '\n`detect_shot_events` preserves the stricter `release` observation and adds '
              '`release_estimate`: prefer an observed ball departure; otherwise return a labelled '
              'pose proxy for shots with supplied joint confidences. Ball flight/rim measurements '
              'and B-tier technique checks still require the actual observed ball event. The '
              'ball detector thresholds, candidate policy, and observed release results are unchanged: '
              'only 1/11 unique ball releases, with candidates on 3/11 clips. The increased release '
              'answer rate is therefore **proxy timing**, not 9 observed ball releases.',
              '\nAssumptions: upright image vertical and no unobservable smooth camera motion; '
              'single dominant jump. Pixel scale/translation and tested mild jitter are handled. '
              'No single-person 2D method here establishes arbitrary camera orientation, camera '
              'pan versus actual body translation, true foot-floor contact, force or pressure.',
              '\n## Remaining abstentions and UNKNOWN tiers',
              '\n| Clip / item | Remaining reason | Tier / limitation |',
              '|---|---|---|',
              '| s008 takeoff/landing | Hip and sole velocity boundaries disagree beyond the selected tolerance | R: contact timing unresolved; release proxy still available |',
              '| Youth shot takeoff/landing/release | Too few confident torso samples for normalization | P input quality; no inferred timing |',
              '| Free throw release | Multiple comparable body excursions; standing release needs ball evidence, which lacks a unique departure | B/R |',
              '| Most per-foot takeoff identity and simultaneous landings | Aggregate extrema do not identify separate foot contacts | R |',
              '| Gather, possession-anchored steps, ball path/spin, true release | No independent supported ball observations/context | B |',
              '| Finger roll, wrist snap/contact, guide-hand separation | COCO-17 has no hand/finger keypoints | H |',
              '\n## Textbook traceability and affected audit items',
              '\nThe source was read directly using LF line numbering (embedded standalone CRs '
              'must not be counted as new lines). Verified clauses include:',
              '\n- E3 488: “Đạp mạnh 2 chân nhảy thẳng lên”; 493: “người nhảy lên đến điểm cao nhất”. '
              'Improved availability of the already cited `jump_apex` measurement. The floor '
              'model\'s longest interval no longer chooses the primary action.',
              '- E4 511: “dùng sức nâng đùi phải lên trên”. The swing-thigh check now requires '
              'a separately supported unilateral takeoff; aggregate timing cannot identify the '
              'swing leg. This prevents a new false failure on the two-leg layup s006 without '
              'changing the knee threshold.',
              '- E4 513: “hai chân rơi xuống đất cùng 1 lúc”. Bilateral landing remains unknown '
              'unless separate per-foot transitions establish it. Two identical copied aggregate '
              'times would not implement this clause.',
              '- E4 513: “Khi hạ đùi phải thì bóng ra tay”; E9 590: “khi tay ném rổ chân hạ xuống”. '
              'Coordination with true release requires independent ball timing. `thigh_lowering` '
              'now declares tier B and requires `extras[\'release_frame\']` inside the supported '
              'flight, instead of turning the body-apex timing prior into a technique failure. '
              'Synthetic correct/perturbed coordination tests supply an independent release and '
              'still pass/fail with the original error codes and thresholds. Static audit rows '
              '**83, 84 (E4), and 141 (E9)** are corrected to UNKNOWN_B without ball evidence.',
              '- E4 510: “bật lên trên không hai tay bắt bóng”. Aggregate timing does not establish '
              'possession/gather or a complete foot-contact sequence; these remain unknown.',
              '\nNo new technique predicate or textbook numeric threshold was introduced. All '
              'emitted rule checks/errors retain their owning manifest\'s `textbook_lines`; '
              '`apply_verdict` is unchanged. No other actions\' audit items are claimed fixed. '
              'I disagree with reading the original audit\'s E4 contact/step rows as exact physical '
              'implementations from 2D trajectories: the quoted contact clauses require evidence '
              'the aggregate detector does not provide. No new textual inconsistency was found. '
              'The forward-lunge caution in 494 and allowed backward-lean variant in 503 are '
              'different directions/variants; this work adds no lean or drift penalty.',
              '\n## Every new guessed threshold',
              '\nAll six are `heuristic - needs calibration`; none is a textbook number. '
              'Torso units use projected median torso length, with no assumed centimetres.',
              '\n| Parameter | Selected value | Unit | Search candidates |',
              '|---|---:|---|---|']
    grid=yaml.safe_load((ROOT/'src/rules/events2_cv_thresholds.yaml').read_text(encoding='utf8'))
    for key,v in limits.items():
        lines.append(f"| {key} | {v['value']} | {v['unit']} | {grid[key]['value']} |")
    lines += ['\nThe inherited fixed confidence, support fraction, polynomial degree, minimum torso '
              'size/duration, shake tests, arm-separation and secondary floor/contact tolerances '
              'are unchanged in `events_thresholds.yaml`; their full heuristic provenance is in '
              '`docs/14_events.md`. They are fixed legacy assumptions, not additional tuned '
              'parameters. The user\'s evaluation targets (8 clips, 3-frame median, 8-frame gross '
              'cutoff) are recorded separately in `tools/events2_validation_thresholds.yaml` '
              'and are not detector thresholds.',
              '\n## Real correct-form verdict comparison',
              '\nAll 23 local subject files were evaluated before and after with the same assigned '
              'action and feet extras, without supplying inferred ball context or shooting hand. '
              'PLOS duplicate filenames are not independent evidence. s004 tip-in and s005 dunk '
              'use E3 only as event-consumer smoke routes, not action validation. Exactly these '
              'verdicts change:',
              '\n| Subject | Action | Before | After | Why |',
              '|---|---|---|---|---|']
    for name,new in after.items():
        old=before[name]
        if old['verdict']!=new['verdict']:
            lines.append(f"| {name} | {new['action']} | {old['verdict']} | {new['verdict']} | Separate support foot is unresolved; the former `takeoff_foot` failure cannot use aggregate boundaries. |")
    lines += ['\nNo new SAI verdict occurs among these files. This largely reflects conservative '
              'unknowns, not demonstrated technique accuracy. Detailed check/error/coverage snapshots '
              'are saved in `tools/events2_verdicts_before.json` and `tools/events2_verdicts_after.json`. '
              'During development, enabling knee-drive without a known support foot falsely marked '
              's006 SAI; the evidence gate described above fixes that unsupported inference.',
              '\n## Synthetic and suite validation',
              '\nGenerated parabolic jumps have known takeoff, landing and release-proxy times. '
              'Tests cover independent point noise, mild common camera jitter, strong camera shake '
              '(abstain), occluded ascent feet (abstain), running steps before takeoff, a tiny hop '
              'versus a full jump, two competing jumps, crouch with no sole lift, an overhead arm '
              'with no relative motion, different fps/pixel scales, NaN/short clips, and no '
              'promotion of aggregate events into per-foot contacts. Existing synthetic fault '
              'perturbations still flip to their cited SAI error codes. These generated cases are '
              '**synthetic only** validation outside the ten real jump examples; no real incorrect '
              'technique events or unseen-camera accuracy are established.',
              '\nFocused command: `D:\\NITS\\.venv\\Scripts\\python -m pytest -q -p no:cacheprovider '
              'tests\\test_events.py tests\\test_events2.py tests\\test_shot_events.py`: **70 passed**.',
              '\nWhole-suite command: `D:\\NITS\\.venv\\Scripts\\python -m pytest -q -p no:cacheprovider`.',
              '\n```text\n'+read('events2_pytest.txt').splitlines()[-1]+'\n```',
              '\nThis includes the citation guard. No referee, event/ball labels, judge.py, '
              'thresholds.yaml, or verdict.py was edited.',
              '\n## Fidelity audit',
              '\nRequired command: `D:\\NITS\\.venv\\Scripts\\python tools\\tier_audit.py '
              'docs\\12_traceability_v2.csv docs\\12_traceability_v2_after_events2.csv`.',
              '\n```text\n'+read('events2_tier_audit.txt')+'\n```',
              '\nBefore: **195/576 = 33.9%**. After: **192/576 = 33.3%**. Three rows formerly '
              'claimed as pose proxies are correctly downgraded to UNKNOWN_B: E4/E9 thigh '
              'coordination with actual ball release. This removes an overstated capability; '
              'the audit does not measure the event-timing improvement. The >=90% fidelity bar '
              'is **not achieved**. The remaining static counts '
              '(126 UNKNOWN_B, 60 UNKNOWN_H, 200 UNKNOWN_R and one NOT_IN_TEXTBOOK row) '
              'are not claimed resolved by this task.',
              '\n## Required referee output before',
              '\n```text\n'+read('events2_baseline.txt')+'\n```',
              '\n## Required referee output after',
              '\n```text\n'+read('events2_after.txt')+'\n```']
    target=ROOT/'docs/16_events2.md'
    with target.open('a',encoding='utf8',newline='\n') as handle:
        if target.stat().st_size:
            handle.write('\n\n---\n\n')
        handle.write('\n'.join(lines)+'\n')


if __name__=='__main__':
    main()
