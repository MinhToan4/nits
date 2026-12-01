"""Foot-event adapters shared by the existing rules (no independent verdict).

The owning module supplies citations and apply_verdict remains authoritative.
Ball-dependent checks stay B, even when contacts remove one prerequisite.
"""
import numpy as np

from src.events import C, THRESHOLDS, FOOT_IDS, SIDES, foot_events_in_window, release_proxy, smooth


LAYUPS = ('E4', 'E5', 'E6', 'E7', 'E8')
TIERS = {
    **{a: dict(takeoff_foot='P', landing='P', hang_time='P', knee_drive='P',
               step_count='B', gather_airborne='B',
               step_length='B', step_low='B') for a in LAYUPS},
    'E9': dict(takeoff_foot='P', thigh_lowering='B'),
    'E3': dict(takeoff_both='P', jump_apex='P'),
    'A8': dict(two_step_stop='P'), 'A9': dict(jump_stop='P'),
    'A10': dict(pivot_foot_drift='P'), 'A4': dict(foot_direction='P'),
    'G1': dict(heel_raise='P'), 'G2': dict(heel_raise='P', foot_alignment='P'),
    'G3': dict(step_sequence='P', feet_crossing='P', foot_lift='P'),
    'G4': dict(step_sequence='P', foot_lift='P'),
    'G5': dict(step_sequence='P', foot_lift='P'),
}
TIERS['E4']['thigh_lowering'] = 'B'
# New keys only; other keys retain their owning module's verified manifest.
CITATIONS = {'E3': dict(takeoff_both=[488], jump_apex=[488, 493]),
             'G3': dict(feet_crossing=[646, 647])}


def _enrich_feet(out, kp, conf, fps, extras, lines, core, tiers=None):
    """Update existing checks before the caller applies the shared policy.

    Extras may include feet/feet_conf, shooting_hand, gather_frame,
    release_frame (independent ball event), stop_frame, pivot_foot. Supplied
    context is never inferred from a wrist. Missing feet leave old measurements
    unchanged, with precise unknown reasons for contact-dependent checks.
    """
    action = out['action']
    core, tiers = dict(core), dict(tiers or {})
    if not lines:
        return core, tiers  # owning module does not support this action
    declared = TIERS.get(action, {})
    checks = out['quality']['checks']
    # Only add new event core criteria for the relevant action.
    for key, tier in declared.items():
        tiers[key] = tier
        if key in core or key in ('takeoff_both', 'feet_crossing'):
            core[key] = tier
        checks.setdefault(key, dict(status='unknown', reason='Required supported event unavailable'))
    enabled = extras is not None and extras.get('feet') is not None and extras.get('feet_conf') is not None
    if not enabled:
        for key in declared:
            if checks[key]['status'] == 'unknown':
                checks[key]['reason'] = ('Independent ball gather/release and feet keypoints not supplied'
                                         if tiers[key] == 'B' else 'feet keypoints not supplied')
        _cite(out, lines)
        return core, tiers
    p, conf = np.asarray(kp, float), np.asarray(conf, float)
    ev = foot_events_in_window(p, conf, extras['feet'], extras['feet_conf'], fps,
                              out['metrics'].get('action_window'))
    # Diagnostics are JSON-safe; contact masks stay internal.
    out['metrics']['foot_events'] = {k: v for k, v in ev.items() if k != 'contacts'}
    contacts = ev['contacts']
    f, fc = np.asarray(extras['feet'], float), np.asarray(extras['feet_conf'], float)
    good = np.isfinite(p).all(2) & np.isfinite(conf) & (conf >= C['confidence'])
    fg = np.isfinite(f).all(2) & np.isfinite(fc) & (fc >= C['confidence'])
    scale = ev.get('torso_px')

    def unknown(key, reason):
        checks[key] = dict(status='unknown', reason=reason)
        out['errors'][:] = [e for e in out['errors'] if e['evidence'].get('rule', e['evidence'].get('check')) != key]

    def record(key, value, threshold, bad, frame, detail, code=None):
        if not lines.get(key):
            unknown(key, 'No verified textbook criterion for this measurement')
            return
        unknown(key, '')  # remove superseded legacy evidence
        checks[key] = dict(status='fail' if bad else 'pass', value=float(value), frame=int(frame),
                           threshold=THRESHOLDS[threshold].copy(), detail=detail)
        if bad:
            out['errors'].append(dict(code=code or action+'_'+key, name_vi=detail,
                frame=int(frame), value=float(value), threshold=THRESHOLDS[threshold].copy(),
                evidence=dict(rule=key, detail=detail, event_proxy=True)))

    # A failed detector never leaves a legacy ankle-height "contact" check active.
    for key in declared:
        reason = ev['reason'] or 'Supported contact/phase/context required'
        if tiers[key] == 'B':
            reason = 'Independent ball gather/release required; ' + reason
        unknown(key, reason)
    if not scale or ev['reliability'] < C['valid_fraction']:
        _cite(out, lines)
        return core, tiers
    ps, fs = smooth(p, good, fps)/scale, smooth(f, fg, fps)/scale
    hip = ps[:, [11, 12]].mean(1)
    sw = np.linalg.norm(ps[:, 5]-ps[:, 6], axis=1)
    jump = ev['primary_jump']
    if jump and not jump.get('foot_specific',False):
        for key in ('takeoff_both','takeoff_foot','landing','hang_time'):
            if key in declared:
                unknown(key,jump['reason'])
    if action == 'E3' and jump:
        apex = jump['hip_apex_frame']
        record('jump_apex', (jump['end']-jump['start'])/fps, 'flight_duration', False, apex,
               'Hip/sole flight timing proxy with supported interior body apex; physical contacts and ball release unverified')
        if jump['takeoff_foot'] is not None:
            gap = abs(jump['departure_frames'][0]-jump['departure_frames'][1])/fps
            record('takeoff_both', gap, 'simultaneous', jump['takeoff_foot'] != 'both', jump['start'],
                   'Two-foot takeoff departure-time gap (not ground force)', 'E3b')
        # There is no E3 landing clause in 488-494. Landing remains diagnostics.
    if action in (*LAYUPS, 'E9') and jump:
        step_code = {'E4':'E4a','E5':'E5a','E6':'E6a','E7':'E7c','E8':'E8c','E9':'E9a'}[action]
        timing_code = {'E4':'E4b','E5':'E5_timing','E6':'E6b','E7':'E7a','E8':'E8a','E9':'E9a'}[action]
        proxy = release_proxy(p, conf, fps, apex_frame=jump['hip_apex_frame'], shooting_hand=extras.get('shooting_hand'))
        out['metrics']['release_proxy'] = proxy
        hand = extras.get('approach_side') if action == 'E6' else extras.get('shooting_hand', proxy['shooting_hand'])
        if action in LAYUPS and jump['takeoff_foot'] not in SIDES:
            unknown('knee_drive','Last support foot unresolved; cannot identify a unilateral swing-thigh ascent')
        if hand in SIDES and action in LAYUPS and jump['takeoff_foot'] in SIDES:
            a,b = jump['start'],jump['hip_apex_frame']+1
            h,k = (11,13) if hand=='left' else (12,14)
            thigh=ps[a:b,k]-ps[a:b,h]
            if good[a:b,[5,6,h,k]].all() and np.all(sw[a:b] < C['profile_width']) and np.min(np.linalg.norm(thigh,axis=1)) >= C['min_foot_length']:
                value=float(np.min(np.abs(thigh[:,1])))
                record('knee_drive',value,'knee_parallel',value>C['knee_parallel'],a+int(np.argmin(np.abs(thigh[:,1]))),
                       'Supported profile swing thigh reaches horizontal during contact-defined ascent',step_code)
        if hand in SIDES and jump['takeoff_foot'] is not None:
            bad = jump['takeoff_foot'] in (hand, 'both')
            record('takeoff_foot', int(bad), 'takeoff_mismatch', bad, jump['start'],
                   'Last support foot must oppose shooting hand (E6: supplied approach side)', step_code)
        landing = jump['landing_frames']
        if action in LAYUPS and len(landing)==2 and None not in landing and jump['landing_together'] is not None:
            gap = abs(landing[0]-landing[1])/fps
            record('landing', gap, 'simultaneous', not jump['landing_together'], min(landing),
                   'Left/right contact onset gap after shot flight', step_code)
            duration = (min(landing)-max(jump['departure_frames']))/fps if None not in jump['departure_frames'] else None
            if duration is not None:
                record('hang_time', duration, 'hang_time', duration < C['hang_time'], jump['start'],
                       'Contact-defined flight duration proxy for hang; not force or balance', timing_code)
        # Step count requires real gather and release, never proxy release.
        gather, release = extras.get('gather_frame'), extras.get('release_frame')
        if action in LAYUPS:
            for key in ('step_count','gather_airborne','step_length','step_low'):
                unknown(key, 'Independent ball gather/release required; feet alone cannot establish possession')
            bounded = False
            if _frame(gather,len(p)) and _frame(release,len(p)) and 0 < gather < release:
                bounded = np.isfinite(contacts[[gather,release]]).all() and all(
                    b-a <= fps*C['boundary_window'] for s in range(2)
                    for a,b in _runs(~np.isfinite(contacts[gather:release+1,s])))
            if bounded:
                onsets = sorted((x['frame']-gather-1,s) for s,side in enumerate(SIDES)
                                for x in ev['feet'][side]['heel_strike'] if gather < x['frame'] <= release)
                onsets = np.asarray(onsets,dtype=int).reshape(-1,2)
                count = len(onsets)
                record('step_count', count, 'layup_steps', count != C['layup_steps'], release,
                       'Post-gather foot contact count through independently observed release; not a travelling ruling', step_code)
                record('gather_airborne', contacts[gather].sum(), 'airborne_contacts', bool(contacts[gather].any()), gather,
                       'Both feet off ground at independently observed ball gather', step_code)
                if count == C['layup_steps'] and onsets[0,1] != onsets[1,1]:
                    t1, s1 = map(int, onsets[0]); t2, s2 = map(int, onsets[1]); t1 += gather+1; t2 += gather+1
                    if good[[gather,t1,t2]][:, [11,12,15,16]].all() and np.all(sw[[gather,t1,t2]] < C['profile_width']):
                        d1 = np.linalg.norm(ps[t1,15+s1]-ps[gather,15+1-s1])
                        d2 = np.linalg.norm(ps[t2,15+s2]-ps[t1,15+s1])
                        if d2 > C['min_foot_length']:
                            record('step_length', d1/d2, 'step_ratio', d1/d2 < C['step_ratio'], t2,
                                   'Profile projected first approach step longer than second', step_code)
                        low = hip[t1,1]-hip[t2,1]
                        record('step_low', low, 'step_low', low < -C['step_low'], t1,
                               'Profile hip at first approach step no higher than second', step_code)
        release=extras.get('release_frame')
        if action in ('E4','E9'):
            unknown('thigh_lowering','Independent ball release frame required; a body-apex/wrist proxy cannot judge release coordination')
        if (action in ('E4','E9') and hand in SIDES and _frame(release,len(p))
                and jump['start']<=release<jump['end']):
            a, b = jump['start'], jump['end']
            h, k = (11,13) if hand == 'left' else (12,14)
            if good[a:b, [5,6,h,k]].all() and np.all(sw[a:b] < C['profile_width']):
                thigh = ps[a:b,k]-ps[a:b,h]
                if np.min(np.linalg.norm(thigh, axis=1)) >= C['min_foot_length']:
                    y = thigh[:,1]; peak = int(np.argmin(y))
                    onset = np.flatnonzero(y[peak:]-y[peak] >= C['thigh_lowering'])
                    if len(onset):
                        frame = a+peak+int(onset[0]); lag = (release-frame)/fps
                        record('thigh_lowering', abs(lag), 'thigh_lag', abs(lag)>C['thigh_lag'], frame,
                               'Swing thigh lowering versus independently supplied ball release frame', timing_code)
    if action in ('A8','A9'):
        # Detect the final stationary support interval, not unrelated earlier walking contacts.
        speed = np.linalg.norm(np.gradient(hip, axis=0)*fps, axis=1)
        stable = []
        for s in range(2):
            intervals = [(a,b) for a,b in _runs(contacts[:,s] == 1) if b-a >= fps*C['boundary_window']]
            stable.append(intervals[-1] if intervals else None)
        if all(x is not None for x in stable):
            starts = [x[0] for x in stable]; stop = max(starts)
            approach = np.isfinite(speed[:stop]) & (speed[:stop] >= C['direction_speed'])
            if approach.any() and np.isfinite(speed[stop:]).all() and np.median(speed[stop:]) < C['direction_speed']:
                if action == 'A8':
                    gap = abs(starts[0]-starts[1])/fps
                    record('two_step_stop', gap, 'simultaneous', gap <= C['simultaneous'], stop,
                           'Two distinct successive final support contacts', 'A8a')
                else:
                    candidates = [j for j in ev['airborne'] if j['takeoff_foot'] is not None and None not in j['landing_frames'] and max(j['landing_frames']) <= stop and stop-max(j['landing_frames']) <= fps*C['boundary_window']]
                    if candidates:
                        j = candidates[-1]
                        record('jump_stop', int(j['takeoff_foot']=='both'), 'takeoff_mismatch', j['takeoff_foot']=='both', j['start'],
                               'One-foot takeoff followed by jump stop; simultaneous OR sequential landing allowed (150)', 'A9a')
    if action == 'A10':
        side = extras.get('pivot_foot')
        if side in SIDES:
            ids = FOOT_IDS[SIDES.index(side)][:2]
            if fg[:, ids].all() and np.isfinite(contacts[:, SIDES.index(side)]).all():
                toe = fs[:, ids].mean(1)
                drift = float(np.linalg.norm(toe-toe[0], axis=1).max())
                record('pivot_foot_drift', drift, 'pivot_drift', drift > C['pivot_drift'], int(np.argmax(np.linalg.norm(toe-toe[0],axis=1))),
                       'Supplied pivot forefoot displacement in fixed image plane; heel rotation allowed', 'A10a')
        else:
            unknown('pivot_foot_drift', 'Pivot foot identity required; cannot infer legal pivot from contacts alone')
    if action == 'A4':
        velocity = np.gradient(hip[:,0])*fps
        vectors = np.stack([fs[:, ids[:2]].mean(1)-fs[:,ids[2]] for ids in FOOT_IDS],axis=1)
        lengths = np.linalg.norm(vectors, axis=2)
        valid = fg.all(1) & good[:,[5,6,11,12]].all(1) & (np.abs(velocity)>=C['direction_speed']) & (lengths>=C['min_foot_length']).all(1)
        if valid.mean() >= C['valid_fraction']:
            cosine = vectors[:,:,0]*np.sign(velocity)[:,None]/np.maximum(lengths,np.finfo(float).eps)
            value = float(np.median(np.min(cosine[valid],axis=1)))
            record('foot_direction', value, 'direction_cosine', value<C['direction_cosine'], int(np.flatnonzero(valid)[0]),
                   'Projected heel-to-toe axes face direction of travel; depth headings unresolved', 'A4a')
    if action in ('G1','G2'):
        valid = fg.all(1) & (contacts == 1).all(1)
        if valid.mean() >= C['valid_fraction']:
            slope=ev['floor']['slope']
            elevations = np.stack([fs[:,ids[:2],1].mean(1)-fs[:,ids[2],1]
                                   -slope*(fs[:,ids[:2],0].mean(1)-fs[:,ids[2],0])
                                   for ids in FOOT_IDS],axis=1)
            value = float(np.median(elevations[valid].min(1)))
            record('heel_raise', value, 'heel_raise', value<C['heel_raise'], int(np.flatnonzero(valid)[0]),
                   'Supported heel above toe projection; pressure unknown')
            if action == 'G2':
                v = [fs[:,ids[:2]].mean(1)-fs[:,ids[2]] for ids in FOOT_IDS]
                length = [np.linalg.norm(x,axis=1) for x in v]
                valid &= (length[0]>=C['min_foot_length']) & (length[1]>=C['min_foot_length'])
                if valid.mean() >= C['valid_fraction']:
                    angles = np.degrees(np.arccos(np.clip(np.sum(v[0]*v[1],axis=1)/np.maximum(length[0]*length[1],np.finfo(float).eps),-1,1)))
                    value = float(np.median(angles[valid]))
                    record('foot_alignment',value,'foot_parallel',value>C['foot_parallel'],int(np.flatnonzero(valid)[0]),
                           'Projected foot axes parallel; cannot recover hidden depth angle')
    if action in ('G3','G4','G5'):
        frontal = good[:,[5,6,11,12]].all(1) & (np.abs(ps[:,6,0]-ps[:,5,0]) >= C['frontal_width'])
        if action == 'G3' and frontal.all() and good[:,[15,16]].all():
            body_order = np.sign(ps[:,6,0]-ps[:,5,0])
            if np.all(body_order == body_order[0]):
                separation = (ps[:,16,0]-ps[:,15,0])*body_order
                bad = separation < -C['cross_margin']
                sustained = [(a,b) for a,b in _runs(bad) if b-a >= fps*C['contact_duration']]
                frame = sustained[0][0] if sustained else int(np.argmin(separation))
                record('feet_crossing', float(separation[frame]), 'cross_margin', bool(sustained), frame,
                       'Feet retain anatomical lateral order through side slide (646-647)', 'G3a')
                strikes = sorted((x['frame'],s) for s,side in enumerate(SIDES) for x in ev['feet'][side]['heel_strike'])
                pairs = []
                for (t1,s1),(t2,s2) in zip(strikes[:-1],strikes[1:]):
                    velocity = hip[t2,0]-hip[t1,0]
                    if abs(velocity) < C['cross_margin'] or s1 == s2:
                        continue
                    lead = int(np.argmax(ps[t1,[15,16],0]*np.sign(velocity)))
                    pairs.append((t1,s1 != lead))
                if pairs:
                    frame, bad = next((pair for pair in pairs if pair[1]), pairs[0])
                    record('step_sequence', int(bad),'takeoff_mismatch',bad,frame,
                           'Leading foot contacts before trailing foot follows during sustained lateral travel', 'G3a')
        # G4/G5 need calibrated fore/aft bearing. Sliding can occur with no toe-off;
        # do not reinterpret absent lift as a missing step.
        if action in ('G4','G5'):
            vectors=np.stack([fs[:,ids[:2]].mean(1)-fs[:,ids[2]] for ids in FOOT_IDS],axis=1)
            lengths=np.linalg.norm(vectors,axis=2)
            valid=fg.all(1) & good[:,[5,6,11,12,15,16]].all(1) & (sw<C['profile_width']) & (lengths>=C['min_foot_length']).all(1)
            if valid.all():
                facing=np.sign(np.median(vectors[:,:,0]))
                projected=vectors[:,:,0]*facing/lengths
                if np.all(projected>=C['direction_cosine']):
                    strikes=sorted((x['frame'],s) for s,side in enumerate(SIDES) for x in ev['feet'][side]['heel_strike'])
                    pairs=[]
                    for (t1,s1),(t2,s2) in zip(strikes[:-1],strikes[1:]):
                        advance=(hip[t2,0]-hip[t1,0])*facing
                        if abs(advance)<C['cross_margin'] or s1==s2:
                            continue
                        front=int(np.argmax(ps[t1,[15,16],0]*facing))
                        expected=front if action=='G4' else 1-front
                        pairs.append((t1,s1!=expected or (advance<0 if action=='G4' else advance>0)))
                    if pairs:
                        frame,bad=next((pair for pair in pairs if pair[1]),pairs[0])
                        record('step_sequence',int(bad),'takeoff_mismatch',bad,frame,
                               'Profile foot-facing axis and contact order: front foot first forward, rear foot first backward',action+'a')
        clearance = []
        if ev['floor']:
            floor = ev['floor']
            heights = floor['intercept_px']/scale + floor['slope']*fs[:,:,0]-fs[:,:,1]
            for ids in FOOT_IDS:
                valid = fg[:,ids].all(1)
                if valid.mean() >= C['valid_fraction']:
                    values=np.min(heights[valid][:,ids],axis=1)
                    j=int(np.argmax(values))
                    clearance.append((float(values[j]),int(np.flatnonzero(valid)[j])))
            if len(clearance)==2:
                value,frame=max(clearance)
                record('foot_lift',value,'foot_clearance',value>C['foot_clearance'],frame,
                       'Sole clearance proxy from lowest visible heel/toe during slide', action+'a')
    _cite(out, lines)
    return core, tiers


def _runs(mask):
    from src.events import runs
    return runs(mask)


def _frame(value, n):
    return isinstance(value, (int,np.integer)) and not isinstance(value,(bool,np.bool_)) and 0 <= value < n


def _cite(out, lines):
    for key,item in out['quality']['checks'].items():
        item['textbook_lines'] = lines.get(key,[])
    for error in out['errors']:
        key = error['evidence'].get('rule',error['evidence'].get('check'))
        error['textbook_lines'] = lines.get(key,[])
        error['evidence']['textbook_lines'] = error['textbook_lines']


def enrich(out, kp, conf, fps, extras, lines, core, tiers=None):
    """Shared feet + ball extras route, preserving the owning verdict policy."""
    from .ball_checks import enrich_ball
    # The movement caller has already sliced xy/status/conf and segment IDs.
    # Older callers leave the evidence veto at full-clip length. Only this
    # explicit segment contract permits a matching crop; the generic track
    # validator continues to reject misalignment. Never discard the veto.
    bounds = out['metrics'].get('segment_frames')
    if extras is not None and extras.get('ball') is not None and bounds is not None:
        ball = extras['ball']
        evidence = ball.get('evidence')
        if evidence is not None and np.asarray(evidence).shape != (len(kp),):
            a, b = bounds
            evidence = np.asarray(evidence)
            if evidence.ndim == 1 and 0 <= a < b <= len(evidence) and b-a == len(kp):
                extras = {**extras, 'ball': {**ball, 'evidence': evidence[a:b]}}
    core, tiers = _enrich_feet(out, kp, conf, fps, extras, lines, core, tiers)
    core, tiers = enrich_ball(out, kp, conf, fps, extras, lines, core, tiers)
    _cite(out, lines)
    return core, tiers
