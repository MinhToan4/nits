"""Sliding adapters: lateral order needs pose; step order needs floor contacts.

Use the existing floor/contact detector and its unchanged YAML parameters.
The single-jump trajectory detector is deliberately outside this route.
"""
from pathlib import Path

import numpy as np
import yaml

from src.events import FOOT_IDS, SIDES, _floor_events, smooth, runs
from .event_checks import enrich


THRESHOLDS = yaml.safe_load(Path(__file__).with_name(
    'defense_events_thresholds.yaml').read_text(encoding='utf-8'))
C = {key: item['value'] for key, item in THRESHOLDS.items()}


def enrich_sliding(out, kp, conf, fps, extras, lines, core, tiers):
    # Register the same fixed core/tier manifest, without invoking jump timing.
    core, tiers = enrich(out, kp, conf, fps, None, lines, core, tiers)
    declared = ('step_sequence', 'feet_crossing', 'foot_lift') if out['action'] == 'G3' else (
        'step_sequence', 'foot_lift')
    if extras is None or extras.get('feet') is None or extras.get('feet_conf') is None:
        return core, tiers

    action = out['action']
    checks = out['quality']['checks']
    ev = _floor_events(kp, conf, extras['feet'], extras['feet_conf'], fps)
    out['metrics']['foot_events'] = {
        key: value for key, value in ev.items()
        if key not in ('contacts', 'primary_jump', 'airborne', 'hip_apex_frame', 'reason')}
    diagnostic = out['metrics']['foot_events']
    diagnostic['method'] = 'floor_contacts_for_slide'
    contact_reason = next((item['reason'] for item in ev['feet'].values() if item['reason']), None)
    diagnostic['reason'] = contact_reason

    def unknown(key, reason):
        checks[key] = dict(status='unknown', reason=reason)
        out['errors'][:] = [e for e in out['errors']
                           if e['evidence'].get('rule', e['evidence'].get('check')) != key]

    def record(key, value, threshold, bad, frame, detail):
        unknown(key, '')
        checks[key] = dict(status='fail' if bad else 'pass', value=float(value), frame=int(frame),
                           threshold=THRESHOLDS[threshold].copy(), detail=detail)
        if bad:
            out['errors'].append(dict(code=action+'a', name_vi=detail, frame=int(frame),
                value=float(value), threshold=THRESHOLDS[threshold].copy(),
                evidence=dict(rule=key, detail=detail, event_proxy=True)))

    for key in declared:
        unknown(key, contact_reason or 'Supported floor contacts and slide direction required')
    p, c = np.asarray(kp, float), np.asarray(conf, float)
    f, fc = np.asarray(extras['feet'], float), np.asarray(extras['feet_conf'], float)
    good = np.isfinite(p).all(2) & np.isfinite(c) & (c >= C['confidence'])
    fg = np.isfinite(f).all(2) & np.isfinite(fc) & (fc >= C['confidence'])
    scale = ev.get('torso_px')
    if not scale:
        return core, tiers
    ps = smooth(p, good, fps)/scale
    hip = ps[:, [11, 12]].mean(1)
    frontal = good[:, [5, 6, 11, 12]].all(1) & (
        np.abs(ps[:, 6, 0]-ps[:, 5, 0]) >= C['frontal_width'])

    # Anatomical lateral order is independent of floor fitting and airborne
    # intervals. Missing frames split failure runs; they need not invalidate
    # every observed frame of this instantaneous projected-order check.
    lateral = action == 'G3' and frontal.all() and good[:, [15, 16]].all()
    if action == 'G3':
        unknown('feet_crossing', 'Insufficient frontal shoulder/hip/ankle support or unstable anatomical order')
        valid = frontal & good[:, [15, 16]].all(1)
        body_order = np.sign(ps[:, 6, 0]-ps[:, 5, 0])
        intervals = [(a, b) for a, b in runs(valid) if b-a >= fps*C['min_duration']]
        stable_order = valid.any() and np.all(body_order[valid] == body_order[valid][0])
        lateral = bool(lateral and stable_order)
        if valid.mean() >= C['valid_fraction'] and intervals and stable_order:
            separation = (ps[:, 16, 0]-ps[:, 15, 0])*body_order
            sustained = [(a, b) for a, b in runs(valid & (separation < -C['cross_margin']))
                         if b-a >= fps*C['contact_duration']]
            frame = sustained[0][0] if sustained else int(np.flatnonzero(valid)[np.argmin(separation[valid])])
            record('feet_crossing', separation[frame], 'cross_margin', bool(sustained), frame,
                   'Feet retain anatomical lateral order through side slide (646-647); no jump/floor prerequisite')
            checks['feet_crossing']['valid_frac'] = float(valid.mean())

    # Contact-dependent checks keep the existing floor and reliability limits.
    if ev['reliability'] < C['valid_fraction'] or ev['floor'] is None:
        return core, tiers
    fs = smooth(f, fg, fps)/scale
    strikes = sorted((x['frame'], s) for s, side in enumerate(SIDES)
                     for x in ev['feet'][side]['heel_strike'])
    pairs = []
    if lateral:
        for (t1, s1), (t2, s2) in zip(strikes[:-1], strikes[1:]):
            velocity = hip[t2, 0]-hip[t1, 0]
            if abs(velocity) < C['cross_margin'] or s1 == s2:
                continue
            lead = int(np.argmax(ps[t1, [15, 16], 0]*np.sign(velocity)))
            pairs.append((t1, s1 != lead))
    if action in ('G4', 'G5'):
        sw = np.linalg.norm(ps[:, 5]-ps[:, 6], axis=1)
        vectors = np.stack([fs[:, ids[:2]].mean(1)-fs[:, ids[2]] for ids in FOOT_IDS], axis=1)
        lengths = np.linalg.norm(vectors, axis=2)
        valid = (fg.all(1) & good[:, [5, 6, 11, 12, 15, 16]].all(1)
                 & (sw < C['profile_width']) & (lengths >= C['min_foot_length']).all(1))
        if valid.all():
            facing = np.sign(np.median(vectors[:, :, 0]))
            if np.all(vectors[:, :, 0]*facing/lengths >= C['direction_cosine']):
                for (t1, s1), (t2, s2) in zip(strikes[:-1], strikes[1:]):
                    advance = (hip[t2, 0]-hip[t1, 0])*facing
                    if abs(advance) < C['cross_margin'] or s1 == s2:
                        continue
                    front = int(np.argmax(ps[t1, [15, 16], 0]*facing))
                    expected = front if action == 'G4' else 1-front
                    pairs.append((t1, s1 != expected or (advance < 0 if action == 'G4' else advance > 0)))
    if pairs:
        frame, bad = next((pair for pair in pairs if pair[1]), pairs[0])
        record('step_sequence', int(bad), 'takeoff_mismatch', bad, frame,
               'Supported slide contact order in observed direction; physical push-off unverified')

    floor = ev['floor']
    heights = floor['intercept_px']/scale + floor['slope']*fs[:, :, 0]-fs[:, :, 1]
    clearance = []
    for ids in FOOT_IDS:
        valid = fg[:, ids].all(1)
        if valid.mean() >= C['valid_fraction']:
            values = np.min(heights[valid][:, ids], axis=1)
            j = int(np.argmax(values))
            clearance.append((float(values[j]), int(np.flatnonzero(valid)[j])))
    if len(clearance) == len(SIDES):
        value, frame = max(clearance)
        record('foot_lift', value, 'foot_clearance', value > C['foot_clearance'], frame,
               'Sole clearance proxy from lowest visible heel/toe during slide')
    return core, tiers
