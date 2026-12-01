"""Conservative image-plane jump timing and explicitly labelled release proxies.

The primary jump uses torso-normalised hip/sole trajectories, without a floor
fit. A legacy floor mask is retained for separately supported foot contacts and
walking. Intervals are half-open; contacts are 1 / 0 / NaN (unknown). Reliability
measures input support, never calibrated probability or physical contact.
"""
from pathlib import Path

import numpy as np
from scipy.signal import savgol_filter, find_peaks
import yaml


THRESHOLDS = yaml.safe_load((Path(__file__).parent / 'rules/events_thresholds.yaml').read_text(encoding='utf-8'))
C = {k: v['value'] for k, v in THRESHOLDS.items()}
TRAJECTORY_THRESHOLDS = yaml.safe_load((Path(__file__).parent / 'rules/events2_thresholds.yaml').read_text(encoding='utf-8'))
J = {k: v['value'] for k, v in TRAJECTORY_THRESHOLDS.items()}
SIDES = ('left', 'right')
FOOT_IDS = ((0, 2, 4), (1, 3, 5))


def runs(mask):
    edges = np.diff(np.r_[False, mask, False].astype(int))
    return [(int(a), int(b)) for a, b in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1))]


def smooth(p, good, fps):
    out = np.asarray(p, float).copy()
    out[~good] = np.nan
    window = max(C['smooth_order'] + 2, round(fps * C['smooth_seconds']))
    window += 1 - window % 2
    for j in range(p.shape[1]):
        for a, b in runs(good[:, j]):
            w = min(window, b-a if (b-a) % 2 else b-a-1)
            if w > C['smooth_order']:
                out[a:b, j] = savgol_filter(out[a:b, j], w, C['smooth_order'], axis=0)
    return out


def _supported(p, c):
    return np.isfinite(p).all(axis=-1) & np.isfinite(c) & (c >= C['confidence'])


def _floor_events(kp17, conf17, feet, feet_conf, fps):
    """Return events plus explicit reasons when a measurement is unavailable.

    `feet`: LBigToe,RBigToe,LSmallToe,RSmallToe,LHeel,RHeel.
    A toe and heel must both be visible to certify OFF ground. Contact may
    use either a heel or toe. Floor is a robust lower-envelope line y=a*x+b.
    Camera checks detect abrupt common motion; smooth pan is unidentifiable
    from one person's skeleton and remains a documented assumption.
    """
    p, c = np.asarray(kp17, float), np.asarray(conf17, float)
    f, fc = np.asarray(feet, float), np.asarray(feet_conf, float)
    if p.ndim != 3 or p.shape[1:] != (17, 2) or c.shape != p.shape[:2]:
        raise ValueError('Expected kp17 [T,17,2], conf17 [T,17]')
    if f.shape != (len(p), 6, 2) or fc.shape != (len(p), 6):
        raise ValueError('Expected feet [T,6,2], feet_conf [T,6]')
    if not np.isscalar(fps) or not np.isfinite(fps) or fps <= 0:
        raise ValueError('fps must be finite and positive')
    n = len(p)
    contacts = np.full((n, 2), np.nan)
    out = dict(contacts=contacts, feet={}, airborne=[], hip_apex_frame=None,
               primary_jump=None, reliability=0.0, reason=None, floor=None,
               assumptions=['Fixed camera and locally planar floor; smooth camera pan cannot be excluded from a single skeleton'])
    for side in SIDES:
        out['feet'][side] = dict(contact_intervals=[], toe_off=[], heel_strike=[],
                                  reliability=0.0, reason=None)

    def abstain(reason):
        out['reason'] = reason
        for foot in out['feet'].values():
            foot['reason'] = reason
        return out

    if n < max(C['smooth_order'] + 2, fps*C['min_duration']):
        return abstain('Clip too short to establish floor and contact transitions')
    good, fg = _supported(p, c), _supported(f, fc)
    torso_good = good[:, [5, 6, 11, 12]].all(axis=1)
    if torso_good.mean() < C['valid_fraction']:
        return abstain('Insufficient confident torso for pixel-to-torso normalization')
    scale = float(np.median(np.linalg.norm(p[torso_good][:, [5, 6]].mean(1) - p[torso_good][:, [11, 12]].mean(1), axis=1)))
    if scale < C['min_torso']:
        return abstain('Degenerate torso scale')
    out['torso_px'] = scale
    # Raw common acceleration: do not smooth away shake before testing it.
    acc = np.diff(p, n=2, axis=0) / scale
    valid_acc = good[:-2] & good[1:-1] & good[2:]
    common = np.full((n-2, 2), np.nan)
    agreement = np.zeros(n-2)
    for t in range(n-2):
        if valid_acc[t].mean() >= C['valid_fraction']:
            a = acc[t, valid_acc[t]]
            common[t] = np.median(a, axis=0)
            agreement[t] = np.mean(np.linalg.norm(a-common[t], axis=1) < C['shake_acceleration'])
    shake = (np.linalg.norm(common, axis=1) > C['shake_acceleration']) & (agreement >= C['shake_agreement'])
    if shake.mean() >= C['shake_fraction']:
        return abstain('Strong common pose acceleration: camera shake or tracking motion cannot be separated from body motion')
    if any(fg[:, ids].any(axis=1).mean() < C['valid_fraction'] for ids in FOOT_IDS):
        return abstain('Low feet confidence: floor/contact evidence insufficient for one or both feet')
    ps, fs = smooth(p, good, fps), smooth(f, fg, fps)
    # Upper y envelope per x bin limits airborne samples' influence on floor.
    points = fs[fg] / scale
    bins = np.linspace(points[:, 0].min(), points[:, 0].max(), C['floor_bins']+1)
    envelope = []
    for i in range(C['floor_bins']):
        sel = points[(points[:, 0] >= bins[i]) & (points[:, 0] <= bins[i+1])]
        if len(sel):
            q = np.quantile(sel[:, 1], C['floor_quantile'])
            envelope.extend(sel[sel[:, 1] >= q].tolist())
    envelope = np.asarray(envelope)
    slope = 0.0
    if np.ptp(envelope[:, 0]) > C['min_foot_length']:
        slope = float(np.polyfit(envelope[:, 0], envelope[:, 1], 1)[0])
    if abs(slope) > C['floor_slope']:
        return abstain('Floor-line slope implausible: depth, tilt, occlusion or airborne-only clip')
    intercept = float(np.quantile(points[:, 1]-slope*points[:, 0], C['floor_quantile']))
    residual = envelope[:, 1] - slope*envelope[:, 0] - intercept
    noise = float(np.quantile(np.abs(residual), C['floor_quantile']))
    out['floor'] = dict(slope=slope, intercept_px=intercept*scale, residual_torso=noise)
    if noise > C['floor_noise']:
        return abstain('Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit')
    clearance = intercept + slope*fs[..., 0]/scale - fs[..., 1]/scale
    speed = np.full_like(clearance, np.nan)
    for j in range(6):
        for a, b in runs(fg[:, j]):
            if b-a > 1:
                speed[a:b, j] = np.abs(np.gradient(clearance[a:b, j])*fps)
    for s, (side, ids) in enumerate(zip(SIDES, FOOT_IDS)):
        on = np.any(fg[:, ids] & (np.abs(clearance[:, ids]) <= C['contact_height']) & (speed[:, ids] <= C['contact_speed']), axis=1)
        toes = fg[:, ids[:2]].any(axis=1)
        heel = fg[:, ids[2]]
        off = toes & heel & np.all(~fg[:, ids] | (clearance[:, ids] >= C['air_height']), axis=1)
        contacts[on, s], contacts[off, s] = 1, 0
        for a, b in runs(on):
            if b-a < fps*C['contact_duration']:
                contacts[a:b, s] = np.nan
        foot = out['feet'][side]
        foot['reliability'] = float(np.isfinite(contacts[:, s]).mean())
        foot['reason'] = None if foot['reliability'] >= C['valid_fraction'] else 'Insufficient stable visible foot samples'
        for a, b in runs(contacts[:, s] == 1):
            foot['contact_intervals'].append(dict(start=int(a), end=int(b), reliability=float(fc[a:b, ids].max(axis=1).mean())))
            # Naming describes transition; heel strike may actually be forefoot.
            if a > 0 and np.any(contacts[max(0, a-round(fps*C['boundary_window'])):a, s] == 0):
                foot['heel_strike'].append(dict(frame=int(a), reliability=foot['reliability'], kind='contact_onset_heel_or_toe'))
            if b < n and np.any(contacts[b:min(n, b+round(fps*C['boundary_window'])), s] == 0):
                foot['toe_off'].append(dict(frame=int(b), reliability=foot['reliability'], kind='contact_end_heel_or_toe'))
    boundary = round(fps*C['boundary_window'])
    hip = ps[:, [11, 12], 1].mean(axis=1)
    for a, b in runs((contacts == 0).all(axis=1)):
        if b-a < fps*C['flight_duration']:
            continue
        departures, landings = [], []
        for s in range(2):
            before = np.flatnonzero(contacts[:a, s] == 1)
            after = np.flatnonzero(contacts[b:, s] == 1)
            departure = int(before[-1])+1 if len(before) else None
            if departure is not None and any(v-u > boundary for u,v in runs(~np.isfinite(contacts[departure:a,s]))):
                departure = None
            departures.append(departure)
            landing = b+int(after[0]) if len(after) else None
            if landing is not None and any(v-u > boundary for u,v in runs(~np.isfinite(contacts[b:landing,s]))):
                landing = None
            landings.append(landing)
        reason = None
        foot = None
        if None in departures or a-max(x for x in departures if x is not None) > boundary:
            reason = 'Takeoff truncated/occluded: no preceding contact for both feet'
        else:
            gap = abs(departures[0]-departures[1])/fps
            foot = 'both' if gap <= C['simultaneous'] else SIDES[int(departures[1] > departures[0])]
        apex = None
        if np.isfinite(hip[a:b]).all():
            candidate = a+int(np.argmin(hip[a:b]))
            if a < candidate < b-1 and min(hip[a], hip[b-1])-hip[candidate] >= C['apex_excursion']*scale:
                apex = candidate
        reliability = min(x['reliability'] for x in out['feet'].values())
        event = dict(start=int(a), end=int(b), reliability=reliability, reason=reason,
                     departure_frames=departures, takeoff_foot=foot, hip_apex_frame=apex,
                     landing_frames=landings, landing_together=None if None in landings else abs(landings[0]-landings[1])/fps <= C['simultaneous'])
        out['airborne'].append(event)
    candidates = [e for e in out['airborne'] if e['hip_apex_frame'] is not None]
    if candidates:
        out['primary_jump'] = max(candidates, key=lambda e: e['end']-e['start'])
        out['hip_apex_frame'] = out['primary_jump']['hip_apex_frame']
    out['reliability'] = min(x['reliability'] for x in out['feet'].values())
    if not out['airborne']:
        out['reason'] = 'No supported bilateral airborne interval; absence is not proof of no jump'
    return out


def _trajectory_pose(p, c, fps, params):
    """Gap-preserving SG smoothing with the six-parameter experiment's window."""
    good = _supported(p, c)
    out = p.copy()
    out[~good] = np.nan
    window = max(C['smooth_order']+2, round(fps*params['smooth_seconds']))
    window += 1-window % 2
    for j in range(p.shape[1]):
        for a, b in runs(good[:, j]):
            w = min(window, b-a if (b-a) % 2 else b-a-1)
            if w > C['smooth_order']:
                out[a:b, j] = savgol_filter(out[a:b, j], w, C['smooth_order'], axis=0)
    return out, good


def _hip_candidates(p, good, fps, params, scale):
    """Interior hip minima with supported rise and fall on both time sides.

    Segment choice uses prominence, never the longest floor-derived interval.
    Multiple similarly supported jumps are ambiguous; callers must segment.
    """
    hip = p[:, [11,12], 1].mean(1)/scale
    supported = good[:, [5,6,11,12]].all(1)
    radius = round(fps*params['search_seconds'])
    candidates = []
    for a,b in runs(supported):
        peaks, props = find_peaks(-hip[a:b], prominence=params['min_excursion'])
        for idx in peaks+a:
            lo, hi = int(max(a,idx-radius)), int(min(b,idx+radius+1))
            # A running step belongs to the previous hip cycle. Bracket this
            # excursion with its nearest pre/post hip maxima before foot search.
            before,_=find_peaks(hip[lo:idx+1])
            after,_=find_peaks(hip[idx:hi])
            if len(before):
                lo += int(before[-1])
            if len(after):
                hi = idx+int(after[0])+1
            if not lo < idx < hi-1:
                continue
            rise = float(np.max(hip[lo:idx])-hip[idx])
            fall = float(np.max(hip[idx+1:hi])-hip[idx])
            if min(rise,fall) < params['min_excursion']:
                continue
            candidates.append((min(rise,fall),int(idx),lo,hi))
    candidates.sort(reverse=True)
    return hip, candidates


def _camera_reason(p, good, scale):
    if len(p)<3:
        return None
    acc = np.diff(p,n=2,axis=0)/scale
    valid = good[:-2]&good[1:-1]&good[2:]
    shake = []
    for values, mask in zip(acc,valid):
        if mask.mean() < C['valid_fraction']:
            shake.append(False)
            continue
        values=values[mask]
        common=np.median(values,axis=0)
        shake.append(np.linalg.norm(common)>C['shake_acceleration'] and
                     np.mean(np.linalg.norm(values-common,axis=1)<C['shake_acceleration'])>=C['shake_agreement'])
    if np.mean(shake)>=C['shake_fraction']:
        return 'Strong common pose acceleration: camera shake or tracking motion cannot be separated from body motion'
    return None


def _jump_trajectory(kp17, conf17, feet, feet_conf, fps, *, params=None):
    """Floor-free jump boundary estimates. No interpolation across occlusion.

    Foot velocity extrema are contact-time PROXIES, cross-checked against hip
    rise/fall. They cannot prove sole contact, pressure or a legal step count.
    """
    params = J if params is None else params
    p,c=np.asarray(kp17,float),np.asarray(conf17,float)
    f,fc=np.asarray(feet,float),np.asarray(feet_conf,float)
    if p.ndim!=3 or p.shape[1:]!=(17,2) or c.shape!=p.shape[:2]:
        raise ValueError('Expected kp17 [T,17,2], conf17 [T,17]')
    if f.shape!=(len(p),6,2) or fc.shape!=(len(p),6):
        raise ValueError('Expected feet [T,6,2], feet_conf [T,6]')
    if not np.isscalar(fps) or not np.isfinite(fps) or fps<=0:
        raise ValueError('fps must be finite and positive')
    out=dict(jump=None,reason=None,torso_px=None)
    def abstain(reason):
        out['reason']=reason
        return out
    if len(p)<max(C['smooth_order']+2,fps*C['min_duration']):
        return abstain('Clip too short for supported rise, apex and descent')
    ps,good=_trajectory_pose(p,c,fps,params)
    torso=good[:,[5,6,11,12]].all(1)
    if torso.mean()<C['valid_fraction']:
        return abstain('Insufficient confident torso for pixel-to-torso normalization')
    scale=float(np.median(np.linalg.norm(p[torso][:,[5,6]].mean(1)-p[torso][:,[11,12]].mean(1),axis=1)))
    if scale<C['min_torso']:
        return abstain('Degenerate torso scale')
    out['torso_px']=scale
    why=_camera_reason(p,good,scale)
    if why:
        return abstain(why)
    hip,candidates=_hip_candidates(ps,good,fps,params,scale)
    if not candidates:
        return abstain('No interior hip apex with supported rise and descent; truncated or non-jumping motion')
    _,apex,lo,hi=candidates[0]
    # A competing jump as prominent as the selected one is not a unique event.
    if len(candidates)>1 and candidates[0][0]-candidates[1][0]<params['min_excursion']:
        return abstain('Multiple similarly prominent hip excursions; supply a single-jump segment')
    out['hip_apex_frame']=apex
    fs,fg=_trajectory_pose(f,fc,fps,params)
    sole=[]
    for ids in FOOT_IDS:
        # At least one actual toe/heel measurement per foot, no gap bridging.
        ys=np.where(fg[:,ids],fs[:,ids,1]/scale,-np.inf)
        y=np.max(ys,axis=1)
        y[~np.isfinite(y)]=np.nan
        sole.append(y)
    sole=np.column_stack(sole)
    bilateral=np.isfinite(sole).all(1)
    if not bilateral[lo:apex+1].all():
        return abstain('Foot occlusion before apex: bilateral ascent boundaries cannot be cross-checked')
    lowest=np.max(sole,axis=1)
    # Lowest foot follows the last support leg through running approach steps.
    # Descent may use one visible sole, but per-foot landing then stays unknown.
    visible=np.isfinite(sole).any(1)
    lowest[visible]=np.max(np.where(np.isfinite(sole[visible]),sole[visible],-np.inf),axis=1)
    hv=np.gradient(hip[lo:hi])
    fv=np.gradient(lowest[lo:hi])
    center=apex-lo
    if not np.isfinite(fv).all():
        return abstain('Foot occlusion across descent: no contiguous sole velocity support')
    tfoot=lo+int(np.argmin(fv[:center]))
    lfoot=apex+int(np.argmax(fv[center:]))
    thip=lo+int(np.argmin(hv[:center]))
    lhip=apex+int(np.argmax(hv[center:]))
    tolerance=fps*params['cue_tolerance']
    out['boundary_cues'] = dict(sole_takeoff_peak=tfoot, hip_takeoff_peak=thip,
                                sole_landing_peak=lfoot, hip_landing_peak=lhip)
    out['boundary_max_disagreement_s'] = max(abs(tfoot-thip), abs(lfoot-lhip))/fps
    out['boundary_tolerance_s'] = params['cue_tolerance']
    if max(abs(tfoot-thip),abs(lfoot-lhip))>tolerance:
        return abstain('Hip/sole velocity boundary disagreement exceeds temporal tolerance')
    if min(np.max(lowest[lo:apex])-np.min(lowest[lo:apex+1]),
           np.max(lowest[apex:hi])-np.min(lowest[apex:hi]))<params['min_excursion']:
        return abstain('Hip rise lacks matching lowest-sole lift and return; crouch, depth motion or feet fit unresolved')
    offset=round(fps*params['boundary_offset'])
    takeoff=tfoot-offset
    landing=lfoot+offset
    if not lo<takeoff<apex<landing<hi-1:
        return abstain('Boundary lies at search edge or lacks ordered rise/flight/descent support')
    out['jump']=dict(start=takeoff+1,end=landing,hip_apex_frame=apex,
        departure_frames=[None,None],landing_frames=[None,None],takeoff_foot=None,
        landing_together=None,reliability=float(min(torso[lo:hi].mean(),bilateral[lo:hi].mean())),
        reason='Aggregate contact-time proxy; last support foot and bilateral landing unresolved',method='hip_sole_velocity',is_proxy=True,
        takeoff_frame=takeoff,landing_frame=landing,
        cues=dict(sole_takeoff_peak=tfoot,hip_takeoff_peak=thip,
                  sole_landing_peak=lfoot,hip_landing_peak=lhip),
        contact_verified=False)
    # Aggregate boundaries are useful even when per-foot support is uncertain.
    # Preserve evaluator convention max(departures)-1 = last supported frame.
    out['jump']['departure_frames']=[takeoff+1]
    out['jump']['landing_frames']=[landing]
    return out


def foot_events(kp17, conf17, feet, feet_conf, fps, *, _params=None):
    """Compatible interface: floor-free primary jump; legacy floor for walking.

    A trajectory boundary is labelled a proxy, and does not certify which foot
    was last down or whether two feet landed together. The floor mask, when
    available, may supply those independent details inside the selected jump.
    """
    params=J if _params is None else _params
    trajectory=_jump_trajectory(kp17,conf17,feet,feet_conf,fps,params=params)
    out=_floor_events(kp17,conf17,feet,feet_conf,fps)
    for key in ('boundary_cues', 'boundary_max_disagreement_s', 'boundary_tolerance_s'):
        if key in trajectory:
            out[key] = trajectory[key]
    old=out['primary_jump']
    jump=trajectory['jump']
    floor_supported=(old and old['reason'] is None and old['hip_apex_frame'] is not None
                     and out['floor'] and out['floor']['residual_torso']<=C['contact_height']
                     and None not in old['departure_frames'] and None not in old['landing_frames'])
    plateau_reason=trajectory['reason'] in (
        'Hip/sole velocity boundary disagreement exceeds temporal tolerance',
        'Boundary lies at search edge or lacks ordered rise/flight/descent support')
    if (jump is None and floor_supported and plateau_reason and trajectory.get('hip_apex_frame') is not None
            and abs(old['hip_apex_frame']-trajectory['hip_apex_frame'])<=fps*params['cue_tolerance']):
        jump=dict(old,method='floor_contacts_confirmed_by_hip',is_proxy=True,
                  contact_verified=False,foot_specific=True,
                  takeoff_frame=max(old['departure_frames'])-1,landing_frame=min(old['landing_frames']))
        trajectory['reason']=None
    out['primary_jump']=jump
    out['hip_apex_frame']=jump['hip_apex_frame'] if jump else None
    out['airborne']=[jump] if jump else []
    out['reason']=trajectory['reason']
    out['assumptions']=['Upright image vertical; no unobservable smooth camera motion. Single dominant jump.',
                        'Hip/sole velocity extrema estimate contact time; physical contact unverified.']
    if jump:
        out['torso_px']=trajectory['torso_px']
        out['reliability']=jump['reliability']
        # Legacy contacts can refine per-foot details only when they agree with
        # the independently selected segment, never select the jump themselves.
        if (floor_supported
                and abs(old['hip_apex_frame']-jump['hip_apex_frame'])<=fps*params['cue_tolerance']
                ):
            dep,lan=old['departure_frames'],old['landing_frames']
            if None not in dep and None not in lan:
                # Flat velocity plateaus have no unique extremum (triangular
                # synthetic jumps are one example). A floor with uncertainty
                # below the existing contact tolerance supplies actual separate
                # foot transitions, anchored to the independently found apex.
                jump.update(departure_frames=dep,landing_frames=lan,
                            takeoff_foot=old['takeoff_foot'],landing_together=old['landing_together'],
                            start=old['start'],end=old['end'],reason=None,
                            takeoff_frame=max(dep)-1,landing_frame=min(lan),
                            method='floor_contacts_confirmed_by_hip',foot_specific=True)
        jump.setdefault('foot_specific',False)
        if not jump['foot_specific']:
            # Aggregate timing is not a pair of physical foot-contact events.
            # Do not expose a failed floor fit's mask to possession/step rules.
            out['contacts'][:]=np.nan
            out['legacy_floor_diagnostic']=out['floor']
            out['floor']=None
            for item in out['feet'].values():
                item.update(contact_intervals=[],toe_off=[],heel_strike=[],
                            reliability=0.,reason=jump['reason'])
    return out


def foot_events_in_window(kp17, conf17, feet, feet_conf, fps, window=None):
    """Keep supported context for floor fitting; rescue a globally occluded clip.

    A selected action window can supply torso normalization when unrelated
    missing run-up/recovery frames would fail the whole-clip support gate.
    No observations are synthesized. Returned frames/masks use original IDs.
    """
    p, c = np.asarray(kp17, float), np.asarray(conf17, float)
    if window is None or window.get('anchor_frame') is None:
        return foot_events(p, c, feet, feet_conf, fps)
    torso = _supported(p, c)[:, [5, 6, 11, 12]].all(1)
    if torso.mean() >= C['valid_fraction']:
        return foot_events(p, c, feet, feet_conf, fps)
    # Floor support can precede/follow the action itself. Retain its complete
    # contiguous observed torso run, stopping at genuine occlusion boundaries.
    lo, hi = window['anchor_frame'], window['anchor_frame'] + 1
    while lo > 0 and torso[lo-1]:
        lo -= 1
    while hi < len(p) and torso[hi]:
        hi += 1
    ev = foot_events(p[lo:hi], c[lo:hi], np.asarray(feet)[lo:hi],
                     np.asarray(feet_conf)[lo:hi], fps)

    def restore(value, key=''):
        if isinstance(value, dict):
            return {k: restore(v, k) for k, v in value.items()}
        if isinstance(value, list):
            return [restore(v, 'frame' if key in ('departure_frames', 'landing_frames') else key) for v in value]
        if (key in ('start', 'end', 'frame', 'hip_apex_frame', 'takeoff_frame', 'landing_frame',
                    'sole_takeoff_peak', 'hip_takeoff_peak', 'sole_landing_peak', 'hip_landing_peak')
                and isinstance(value, (int, np.integer))):
            return int(value + lo)
        return value

    ev = restore(ev)
    contacts = np.full((len(p), 2), np.nan)
    contacts[lo:hi] = ev['contacts']
    ev['contacts'] = contacts
    ev['normalization_window'] = dict(start_frame=lo, end_frame=hi)
    return ev


def release_proxy(kp17, conf17, fps, *, apex_frame=None, shooting_hand=None, _params=None):
    """Body-apex/raised-wrist timing PROXY, never observed ball release.

    With no supplied apex, locate a unique dominant body excursion. Wrist peak
    and body peak are averaged inside a bounded neighbourhood; disagreement,
    missing limb evidence or a non-raised arm yields an explicit abstention.
    """
    params=J if _params is None else _params
    p,c=np.asarray(kp17,float),np.asarray(conf17,float)
    if p.ndim!=3 or p.shape[1:]!=(17,2) or c.shape!=p.shape[:2]:
        raise ValueError('Expected kp17 [T,17,2], conf17 [T,17]')
    if not np.isfinite(fps) or fps<=0:
        raise ValueError('fps must be finite and positive')
    if shooting_hand not in (None,*SIDES):
        raise ValueError('shooting_hand must be left or right')
    out=dict(frame=None,shooting_hand=shooting_hand,reliability=0.,is_proxy=True,
             reason=None,method='body_apex_raised_wrist',contact_verified=False)
    def abstain(reason):
        out['reason']=reason
        return out
    if len(p)<max(C['smooth_order']+2,fps*C['min_duration']):
        return abstain('Clip too short for pose release proxy')
    ps,good=_trajectory_pose(p,c,fps,params)
    torso=good[:,[5,6,11,12]].all(1)
    if torso.mean()<C['valid_fraction']:
        return abstain('Insufficient confident torso for pose release proxy')
    scale=float(np.median(np.linalg.norm(p[torso][:,[5,6]].mean(1)-p[torso][:,[11,12]].mean(1),axis=1)))
    if scale<C['min_torso']:
        return abstain('Degenerate torso scale')
    why=_camera_reason(p,good,scale)
    if why:
        return abstain(why)
    if apex_frame is None:
        _,candidates=_hip_candidates(ps,good,fps,params,scale)
        if not candidates:
            return abstain('No supported body apex; standing release requires ball evidence')
        if len(candidates)>1 and candidates[0][0]-candidates[1][0]<params['min_excursion']:
            return abstain('Multiple body excursions; pose-only shot segment ambiguous')
        apex_frame=candidates[0][1]
    if not isinstance(apex_frame,(int,np.integer)) or not 0<=apex_frame<len(p):
        return abstain('Supported hip apex required')
    radius=round(fps*params['release_window'])
    lo,hi=max(0,apex_frame-radius),min(len(p),apex_frame+radius+1)
    if not good[lo:hi,[5,6,11,12]].all():
        return abstain('Torso gap in apex neighbourhood')
    choices=[]
    for s,side in enumerate(SIDES):
        if shooting_hand is not None and shooting_hand!=side:
            continue
        if not good[lo:hi,[5+s,7+s,9+s]].all():
            continue
        wrist=ps[lo:hi,9+s,1]
        if np.min(ps[lo:hi,5+s,1]-wrist)<params['min_excursion']*scale:
            continue
        approach=max(0,apex_frame-round(fps*params['search_seconds']))
        visible=good[approach:hi][:,[9+s,11,12]].all(1)
        if visible.mean()<C['valid_fraction']:
            continue
        relative=ps[approach:hi,9+s,1]-ps[approach:hi,[11,12],1].mean(1)
        # An arm merely held overhead during a jump is not a shooting cue.
        # Require observed arm elevation relative to the body, not camera y.
        if np.ptp(relative[visible])<params['min_excursion']*scale:
            continue
        t=lo+int(np.argmin(wrist))
        choices.append((float(wrist.min()),t,side))
    if not choices:
        return abstain('No supported raised-arm motion with visible shoulder/elbow/wrist near body apex')
    choices.sort()
    hand=choices[0][2]
    if len(choices)>1 and abs(choices[0][0]-choices[1][0])<C['arm_separation']*scale:
        if abs(choices[0][1]-choices[1][1])>fps*params['cue_tolerance']:
            return abstain('Shooting arm ambiguous and wrist timing cues disagree')
        hand=None
    frame=round((choices[0][1]+apex_frame)/2)
    out.update(frame=int(frame),shooting_hand=shooting_hand or hand,
               reliability=float(c[lo:hi,[5,6,11,12]].min()),
               body_apex_frame=int(apex_frame),wrist_peak_frame=choices[0][1],
               search_radius_frames=int(radius),uncertainty_frames=None,
               reason='Raised-wrist/body-apex timing proxy; ball and finger separation unobserved')
    return out
