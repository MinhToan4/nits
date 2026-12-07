"""Conservative COCO-17 defense proxies; fixed upright camera, image y down.

Synthetic validation plus cached G3 demonstration sanity checks (not accuracy).
DUNG describes evaluated proxies, not full technique.
"""
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks, savgol_filter
import yaml

from .verdict import apply_verdict
from .borderline import BANDS, STRAIGHT_CEILING, near_threshold, reason as near_reason
from .event_checks import enrich, CITATIONS
from .defense_events import enrich_sliding


THRESHOLDS = yaml.safe_load(Path(__file__).with_name('defense_thresholds.yaml').read_text(encoding='utf-8'))
LIMIT = {k: v['value'] for k, v in THRESHOLDS.items()}
SUPPORTED = {
    'G1': 'Tư thế chân trước-sau', 'G2': 'Tư thế hai chân song song',
    'G3': 'Trượt ngang', 'G4': 'Trượt tiến', 'G5': 'Trượt lùi',
    'I1': 'Tư thế phòng thủ cao/trung bình/thấp',
    'I1_HIGH': 'Tư thế phòng thủ cao', 'I1_MEDIUM': 'Tư thế phòng thủ trung bình',
    'I1_LOW': 'Tư thế phòng thủ thấp', 'I2': 'Phòng thủ người ném rổ',
    'I3': 'Phòng thủ người dẫn bóng', 'I4': 'Phòng thủ đột phá',
}
NAMES = {'high': 'Đứng quá cao (proxy góc gối)',
         'width': 'Khoảng cách chân quá hẹp/rộng (chiếu 2D)',
         'balance': 'Thân lệch khỏi vùng chân đỡ (proxy thăng bằng)',
         'hands': 'Vị trí tay chưa phù hợp',
         'bob': 'Thân người nhấp nhô (proxy hông so với cổ chân)'}


def _runs(mask):
    edges = np.diff(np.r_[False, mask, False].astype(int))
    return zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1))


def judge_defense(kp2d, conf, fps, action, *, extras=None):
    """Return judge-compatible JSON evidence; malformed shapes/fps raise ValueError.

    I1 without subtype permits all three heights; use I1_HIGH/MEDIUM/LOW for
    a requested height. No subtype is guessed from a player's own pose.
    """
    p, c = np.asarray(kp2d, dtype=float).copy(), np.asarray(conf, dtype=float)
    if p.ndim != 3 or p.shape[1:] != (17, 2) or c.shape != p.shape[:2]:
        raise ValueError('Expected kp2d [T,17,2], conf [T,17]')
    if not np.isscalar(fps) or not np.isfinite(fps) or fps <= 0:
        raise ValueError('fps must be finite and positive')
    fps = float(fps)
    good = np.isfinite(p).all(axis=2) & np.isfinite(c) & (c >= LIMIT['confidence'])
    base = action.split('_')[0]
    sliding = action in ('G3', 'G4', 'G5')
    core = ['knee', 'width', 'balance', 'hands', 'foot_alignment']
    if sliding:
        core += ['bob', 'step_sequence']
    out = dict(action=action, verdict='KHONG_DU_DU_LIEU', errors=[], metrics={},
               quality=dict(valid_frac=float(good.mean()) if good.size else 0.0, checks={},
                            coverage_threshold=LIMIT['coverage'],
                            verdict_scope='Evaluated 2D proxies only; DUNG is not full certainty'),
               coverage=0.0, unchecked=[])
    checks, metrics = out['quality']['checks'], out['metrics']
    quality_ok = False

    def unknown(key, reason):
        checks[key] = dict(status='unknown', reason=reason)

    def lines_for(key):
        return TEXTBOOK_LINES.get(action, {}).get(key, [])

    def finish(reason='Prerequisites unavailable'):
        event_tiers = {"opponent_context": "R", "stance_height_subtype": "R",
                                            "step_sequence": "R", "reaction_speed": "R", "initiative": "R",
                                            "hand_side": "R", "foot_lift": "R", "heel_raise": "R",
                       "gaze": "R", "opponent_distance": "R", "adjustment_steps": "R"}
        adapter = enrich_sliding if sliding else enrich
        event_core, event_tiers = adapter(out, kp2d, conf, fps, extras,
                                        TEXTBOOK_LINES.get(action, {}),
                                        {key: "R" if key == "step_sequence" else "P" for key in core} if action in SUPPORTED else {}, event_tiers)
        result = apply_verdict(out, event_core, check_tiers=event_tiers,
                               quality_ok=quality_ok, quality_reason=reason if not quality_ok else "")
        for key, item in checks.items():
            item['textbook_lines'] = lines_for(key)
        for item in result['unchecked']:
            item['textbook_lines'] = lines_for(item['check'])
        for item in result['errors']:
            item['textbook_lines'] = lines_for(item['evidence'].get('check', item['evidence'].get('rule')))
            item['evidence']['textbook_lines'] = item['textbook_lines']
        return result

    def mask_for(ids):
        return good[:, ids].all(axis=1)

    def supported(mask):
        return bool(mask.size and mask.mean() >= LIMIT['valid_fraction'])

    def record(key, kind, values, mask, bad, threshold):
        mask = mask & np.isfinite(values)
        if not supported(mask):
            unknown(key, 'Insufficient confident nondegenerate projected landmarks for this check')
            return
        # Require a contiguous failure, never bridge missing observations.
        def sustained(flags):
            return [(a, b) for a, b in _runs(mask & flags) if b-a >= np.ceil(fps * LIMIT['failure_duration'])]
        failures = sustained(bad)
        band = BANDS.get(threshold)
        if band:
            # Angles within the 2D measurement-error band of the threshold are not graded (borderline_thresholds.yaml).
            clear = (np.abs(values - LIMIT[threshold]) >= band) | (values >= STRAIGHT_CEILING)
            loose, failures = failures, sustained(bad & clear)
            centre = float(np.median(values[mask]))
            near = None
            if loose and not failures:
                f0 = loose[0][0]
                near = near_threshold(values[f0], threshold, LIMIT[threshold])
                frame0 = f0
            elif not loose:
                near = near_threshold(centre, threshold, LIMIT[threshold])
                frame0 = int(np.flatnonzero(mask)[0])
            if near:
                checks[key] = dict(status='unknown', reason=near_reason(near), value=float(near['value']),
                                   frame=int(frame0), near_threshold=near)
                metrics[key] = dict(median=centre, unit=THRESHOLDS[threshold]['unit'])
                return
        frame = failures[0][0] if failures else int(np.flatnonzero(mask)[0])
        value = float(values[frame])
        checks[key] = dict(status='fail' if failures else 'pass', value=value, frame=int(frame))
        metrics[key] = dict(median=float(np.median(values[mask])), unit=THRESHOLDS[threshold]['unit'])
        if failures:
            # Taxonomy only defines G3a/c broadly; suffixes below are local proxy IDs.
            code = (base + ('c' if kind == 'hands' else 'a')) if sliding else base + '_' + kind
            out['errors'].append(dict(code=code, name_vi=NAMES[kind], frame=int(frame), value=value,
                                      threshold=THRESHOLDS[threshold].copy(),
                                      evidence=dict(check=key, proxy=kind, end_frame=int(failures[0][1]-1),
                                                    failure_duration=THRESHOLDS['failure_duration'].copy(),
                                                    detail='Sustained projected proxy failure; not a 3D measurement')))

    if action not in SUPPORTED:
        return finish('Unsupported defense action')
    if len(p) < max(LIMIT['smooth_order']+2, np.ceil(fps*LIMIT['min_duration'])):
        return finish('Clip too short for smoothing and sustained evidence')
    p[~good] = np.nan
    window = max(LIMIT['smooth_order']+2, round(fps*LIMIT['smooth_window']))
    window += 1-window % 2
    for j in range(17):
        for a, b in _runs(good[:, j]):
            w = min(window, b-a if (b-a) % 2 else b-a-1)
            if w > LIMIT['smooth_order']:
                p[a:b, j] = savgol_filter(p[a:b, j], w, LIMIT['smooth_order'], axis=0)
    torso_mask = mask_for([5, 6, 11, 12])
    shoulder, hip = p[:, [5, 6]].mean(axis=1), p[:, [11, 12]].mean(axis=1)
    lengths = np.linalg.norm(shoulder-hip, axis=1)
    torso_mask &= lengths >= LIMIT['min_torso']
    out['quality']['torso_valid_frac'] = float(torso_mask.mean())
    if not supported(torso_mask):
        return finish('Insufficient confident shoulders/hips or degenerate torso')
    quality_ok = True
    unknown('reaction_speed', 'No opponent stimulus or direction-change event; absolute speed cannot establish slowness')
    if base.startswith('I'):
        unknown('initiative', 'Initiative and tactical appropriateness require opponent and game context')
    if action in ('G3', 'I4'):
        unknown('gaze', 'COCO-17 face landmarks do not reveal eye gaze or the tracked opponent')
    if action == 'I2':
        unknown('opponent_distance', 'The textbook 1-2 step distance requires opponent position and a calibrated step-length scale')
        unknown('adjustment_steps', 'Small position adjustments require opponent context and foot-contact events')
    if action in ('G1', 'G2'):
        unknown('trunk_lean', 'Slight forward lean is a depth direction; no calibrated sagittal trunk axis')
    if sliding:
        unknown('foot_lift', 'Foot contact and floor plane are unavailable; ankle height is not sole clearance')
    scale = float(np.median(lengths[torso_mask]))
    metrics['torso_px'] = scale
    p /= scale
    hip, shoulder = hip/scale, shoulder/scale
    sw = np.abs(p[:, 6, 0]-p[:, 5, 0])
    frontal_mask = torso_mask & (sw >= LIMIT['frontal_width'])
    # A narrow shoulder projection alone does not establish profile.
    face_mask = mask_for([0, 3, 4])
    face_offset = p[:, 0, 0]-p[:, [3, 4], 0].mean(axis=1)
    profile_mask = torso_mask & face_mask & (sw <= LIMIT['profile_width']) & (np.abs(face_offset) >= LIMIT['profile_face_offset'])
    frontal = supported(frontal_mask)
    profile = supported(profile_mask)
    if profile:
        signs = np.sign(face_offset[profile_mask])
        profile = max(np.mean(signs > 0), np.mean(signs < 0)) >= LIMIT['orientation_consistency']
    checks_view = 'frontal' if frontal else 'profile' if profile else 'ambiguous'
    out['quality']['view'] = checks_view
    unknown('foot_alignment', 'Front/back depth and parallel foot orientation unavailable without calibrated view and foot landmarks')
    unknown('heel_raise', 'COCO-17 has no heel/toe landmarks')
    if base.startswith('I'):
        unknown('opponent_context', 'Single-player pose lacks opponent, ball, basket and attack direction; action is supplied by caller')
    if action == 'I1':
        unknown('stance_height_subtype', 'I1 permits high/medium/low; no target subtype supplied')

    # Flexion is assessed only with a consistent profile and long projected legs.
    knee_mask = profile_mask & mask_for([11, 12, 13, 14, 15, 16])
    angles = []
    for h, k, a in ((11, 13, 15), (12, 14, 16)):
        u, v = p[:, h]-p[:, k], p[:, a]-p[:, k]
        nu, nv = np.linalg.norm(u, axis=1), np.linalg.norm(v, axis=1)
        knee_mask &= (nu >= LIMIT['min_segment']) & (nv >= LIMIT['min_segment'])
        angles.append(np.degrees(np.arccos(np.clip(np.sum(u*v, axis=1)/np.maximum(nu*nv, np.finfo(float).eps), -1, 1))))
    if profile:
        knee = np.mean(angles, axis=0)
        limit = 'knee_high' if action in ('I1', 'I1_HIGH') else 'knee_low' if action in ('I1_LOW', 'I4') else 'knee_medium'
        record('knee', 'high', knee, knee_mask, knee > LIMIT[limit], limit)
    else:
        # Visible projected bending provides one-sided evidence. A straight
        # frontal projection does NOT prove extended knees (flexion may be in depth).
        knee = np.max(angles, axis=0)
        visible = frontal_mask & mask_for([11, 12, 13, 14, 15, 16])
        for h, k, a in ((11, 13, 15), (12, 14, 16)):
            visible &= (np.linalg.norm(p[:, h]-p[:, k], axis=1) >= LIMIT['min_segment']) & (np.linalg.norm(p[:, a]-p[:, k], axis=1) >= LIMIT['min_segment'])
        limit = 'knee_high' if action in ('I1', 'I1_HIGH') else 'knee_low' if action in ('I1_LOW', 'I4') else 'knee_medium'
        if frontal and supported(visible) and np.all(knee[visible] <= LIMIT[limit]):
            record('knee', 'high', knee, visible, np.zeros(len(p), dtype=bool), limit)
            checks['knee']['observation'] = 'Visible projected bending only; not a recovered sagittal angle'
        else:
            unknown('knee', 'No reliable visible bend: frontal straight projection can hide sagittal flexion; ambiguous views cannot recover it')

    feet_mask = frontal_mask & mask_for([15, 16])
    if frontal:
        width = np.abs(p[:, 16, 0]-p[:, 15, 0])/np.maximum(sw, np.finfo(float).eps)
        equal = action in ('G1', 'I1_HIGH')
        wider = action in ('G2', 'G3', 'I1_MEDIUM')
        if equal or wider:
            low = 'width_equal_min' if equal else 'width_wider_min'
            record('width', 'width', width, feet_mask, width < LIMIT[low], low)
            if equal and checks['width']['status'] == 'pass':
                record('width', 'width', width, feet_mask, width > LIMIT['width_equal_max'], 'width_equal_max')
        else:
            unknown('width', 'No unique lateral width requirement for this subtype; front/back spacing cannot be recovered')
        lo, hi = np.minimum(p[:, 15, 0], p[:, 16, 0]), np.maximum(p[:, 15, 0], p[:, 16, 0])
        outside = np.maximum(lo-shoulder[:, 0], shoulder[:, 0]-hi)
        record('balance', 'balance', outside, feet_mask, outside > LIMIT['balance_margin'], 'balance_margin')
    else:
        unknown('width', 'Shoulder/ankle lateral width foreshortened or frontal view unavailable')
        unknown('balance', 'Support interval unreliable outside frontal projection; COM and depth unobserved')

    arm_mask = torso_mask & mask_for([9, 10])
    up = p[:, [5, 6], 1]-p[:, [9, 10], 1]
    spread = (p[:, [9, 10], 0]-p[:, [5, 6], 0])*np.array([-1, 1])*np.sign(p[:, 6, 0]-p[:, 5, 0])[:, None]
    down = -up
    if action in ('G1', 'G4', 'G5', 'I2', 'I1_HIGH', 'I1_MEDIUM') and frontal:
        # Either anatomical assignment is allowed, but the OTHER hand must spread.
        downward = action in ('I1_HIGH', 'I1_MEDIUM')
        side = spread >= LIMIT['hand_spread']
        if downward:
            side &= down >= LIMIT['hand_down']
        else:
            side &= np.abs(down) <= LIMIT['hand_side_height']
        arrangement = ((up[:, 0] >= LIMIT['hand_up']) & side[:, 1]) | ((up[:, 1] >= LIMIT['hand_up']) & side[:, 0])
        record('hands', 'hands', arrangement.astype(float), arm_mask & frontal_mask,
               ~arrangement, 'hand_up')
        requirements = {k: THRESHOLDS[k] for k in ('hand_up', 'hand_spread', 'hand_down' if downward else 'hand_side_height')}
        checks['hands']['requirements'] = requirements
        if checks['hands']['status'] == 'fail':
            out['errors'][-1]['evidence']['requirements'] = requirements
            out['errors'][-1]['evidence']['value_unit'] = 'boolean_pattern_satisfied'
        unknown('hand_side', 'Front foot identity in depth unavailable; both arm roles observed but foot/arm pairing is not verified')
    elif action in ('G1', 'G4', 'G5', 'I2', 'I1_HIGH', 'I1_MEDIUM'):
        unknown('hands', 'Opposite arm lateral spread is foreshortened outside frontal view; raised wrist alone cannot verify both roles')
    elif action in ('I3', 'I1_LOW', 'I4') and frontal:
        values = np.min(spread, axis=1)
        record('hands', 'hands', values, arm_mask & frontal_mask, values < LIMIT['hand_spread'], 'hand_spread')
        if checks['hands']['status'] == 'pass':
            values = np.min(down, axis=1)
            record('hands', 'hands', values, arm_mask & frontal_mask, values < LIMIT['hand_down'], 'hand_down')
    else:
        unknown('hands', 'No unique hand requirement for subtype, or lateral spread is foreshortened')

    if sliding:
        unknown('step_sequence', 'Projected ankle excursions are segments only: foot contact, push-off and forward/back direction not observable')
        # Temporal comparisons require complete support and stable projected scale.
        temporal = torso_mask & mask_for([15, 16])
        stable_scale = bool(temporal.all() and
                            (np.quantile(lengths, LIMIT['quantile_high']) -
                             np.quantile(lengths, LIMIT['quantile_low'])) / scale <= LIMIT['scale_variation'])
        temporal_view = frontal if action == 'G3' else profile
        if stable_scale and temporal_view:
            ankle = p[:, [15, 16]].mean(axis=1)
            height = ankle[:, 1]-hip[:, 1]
            bob = float(np.quantile(height, LIMIT['quantile_high'])-np.quantile(height, LIMIT['quantile_low']))
            metrics['hip_height_range'] = bob
            values = np.full(len(p), bob)
            record('bob', 'bob', values, temporal, values > LIMIT['bob'], 'bob')
            rel = p[:, [15, 16], 0]-hip[:, None, 0]
            segments = []
            for side in range(2):
                for a, b in _runs(temporal):
                    peaks, _ = find_peaks(rel[a:b, side], prominence=LIMIT['step_prominence'],
                                          distance=max(1, round(fps*LIMIT['step_distance'])))
                    boundaries = [a] + [int(a+(x+y)//2) for x, y in zip(peaks[:-1], peaks[1:])] + [b]
                    segments += [dict(frame=int(a+i), start_frame=int(boundaries[n]),
                                      end_frame=int(boundaries[n+1]-1),
                                      foot='left' if side == 0 else 'right',
                                      kind='projected_ankle_excursion') for n, i in enumerate(peaks)]
            metrics['step_segments'] = sorted(segments, key=lambda x: x['frame'])
        else:
            unknown('bob', 'Requires complete hip/ankle support, stable torso scale, frontal lateral or profile forward/back view; gaps/depth/zoom are ambiguous')
            metrics['step_segments'] = []
        if action == 'G3' and frontal and temporal.all():
            body_order = np.sign(p[:, 6, 0]-p[:, 5, 0])
            if max(np.mean(body_order > 0), np.mean(body_order < 0)) < LIMIT['orientation_consistency']:
                unknown('hands', 'Shoulder order changes; anatomical moving-side hand cannot be assigned reliably during a turn or tracking swap')
                return finish()
            # Direction of projected hip motion only; ignore stationary/reversal frames.
            velocity = np.gradient(hip[:, 0])*fps
            moving = np.abs(velocity) >= LIMIT['motion_speed']
            left_is_low = (velocity*body_order) < 0
            wrist_y = np.where(left_is_low, p[:, 9, 1], p[:, 10, 1])
            shoulder_y = np.where(left_is_low, p[:, 5, 1], p[:, 6, 1])
            down = wrist_y-shoulder_y
            record('hands', 'hands', down, arm_mask & frontal_mask & moving,
                   down < LIMIT['hand_down'], 'hand_down')
    return finish()


def _citation_lines(action, key):
    base = action.split("_")[0]
    sliding = action in ("G3", "G4", "G5")
    stance = 630 if action == 'G1' else 639 if action == 'G2' else 646 if action == 'G3' else 654 if action == 'G4' else 656 if action == 'G5' else 713 if action == 'I1_HIGH' else 715 if action == 'I1_MEDIUM' else 717 if action == 'I1_LOW' else 734 if action == 'I2' else 738 if action == 'I3' else 742 if action == 'I4' else 713
    lines = {'knee': [644, 646] if sliding else [713, 715, 717] if action == 'I1' else [630, 734] if action == 'I2' else [639, 738] if action == 'I3' else [stance],
            'width': [639, 646] if action == 'G3' else [713, 715, 717] if action == 'I1' else [stance],
            'foot_alignment': [713, 715, 717] if action == 'I1' else [stance],
            'hands': [661] if action == 'G3' else [662] if action in ('G4', 'G5') else [706, 734] if action == 'I2' else [713, 715, 717] if action == 'I1' else [stance],
            'bob': [658], 'step_sequence': [647, 654, 656],
            'reaction_speed': [658, 659] if sliding else [749],
            'heel_raise': [630, 639], 'opponent_context': [643, 748, 751],
            'initiative': [751, 753], 'hand_side': [630, 662, 734],
            'gaze': [646] if action == 'G3' else [742],
            'opponent_distance': [734], 'adjustment_steps': [734],
            'balance': [643, 658] if sliding else [630, 639] if base.startswith('G') else [750, 751],
            'trunk_lean': [630, 639], 'foot_lift': [658]}.get(key, [stance])

    if key == "stance_height_subtype": lines = [713, 715, 717]
    if action == "G2" and key == "hands": lines = []
    if action.startswith("G"):
        lines = [n for n in lines if 624 <= n <= 662]
    return lines

TEXTBOOK_LINES = {a: {k: _citation_lines(a, k) for k in ['knee', 'width', 'balance', 'hands', 'foot_alignment', 'bob', 'step_sequence', 'reaction_speed', 'heel_raise', 'opponent_context', 'initiative', 'hand_side', 'gaze', 'opponent_distance', 'adjustment_steps', 'trunk_lean', 'foot_lift', 'stance_height_subtype']} for a in SUPPORTED}
TEXTBOOK_LINES['G3'].update(CITATIONS['G3'])
