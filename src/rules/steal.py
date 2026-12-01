"""Textbook-grounded, conservative single-player COCO-17 steal observations.

Caller supplies the action and a complete action clip; no ball/contact inference.
"""
from pathlib import Path
import numpy as np
from scipy.signal import savgol_filter
import yaml
from .verdict import apply_verdict

THRESHOLDS = yaml.safe_load(Path(__file__).with_name('steal_thresholds.yaml').read_text(encoding='utf-8'))
LIMIT = {k: v['value'] for k, v in THRESHOLDS.items()}
SUPPORTED = {'H1': 'Cướp bóng kéo về', 'H2': 'Cướp bóng đẩy ra',
             'H3': 'Phá bóng khỏi hai tay', 'H4': 'Phá bóng khi dẫn bóng',
             'H5': 'Phá bóng khi ném rổ', 'H6': 'Cắt bóng'}
# Fixed per-action denominators include sensor-dependent prerequisites.
SPECS = {
 'H1': {'body_turn': ('P', [667], 'Axial body turn cannot be recovered from a single view when shoulders overlap or orientation is unchanged'),
        'pull': ('B', [667], 'Ball trajectory needed to verify pulling toward the body and horizontal ball spin'),
        'grip': ('H', [667], 'Hands/fingers and ball required: one hand above, one below, secure grip'),
        'turn_timing': ('R', [667], 'Ball grasp/pull event needed to align simultaneous body turn')},
 'H2': {'step': ('P', [669], 'A stable profile view is needed for projected forward step'),
        'reach': ('P', [669], 'A stable profile view is needed for two-arm forward push excursion'),
        'lunge': ('P', [669], 'A stable profile view is needed for projected body advance'),
        'ball_push': ('B', [669], 'Two hands holding and pushing the ball cannot be established from wrists'),
        'approach': ('R', [669], 'Behind/beside opponent, right/left step choice and simultaneity require opponent and grasp event')},
 'H3': {'step': ('P', [676], 'A stable profile view is needed for projected forward step'),
        'knee': ('P', [676], 'Knee flexion needs nonforeshortened visible leg segments'),
        'reach': ('P', [676], 'Straight reaching arm needs visible nonforeshortened segments'),
        'return': ('P', [676], 'A complete profile step-and-return clip is needed'),
        'strike': ('B', [676], 'Ball trajectory needed for strike toward ball, from front OR below; upward strike is preferred, not mandatory'),
        'fingers': ('H', [676], 'Finger pressure against ball requires hand landmarks and ball'),
        'catch_timing': ('R', [676], 'Opponent catch event required; wrist peaks are not catch timestamps')},
 'H4': {'near_hand': ('R', [681], 'Near hand requires opponent position; side/behind variant not identified from one player'),
        'bounce_timing': ('B', [681], 'Ball and floor bounce needed for just-risen-ball timing'),
        'drive_timing': ('R', [684], 'Behind variant requires opponent drive onset')},
 'H5': {'contact': ('B', [688], 'Direct ball contact and placement beside/above ball require ball tracking'),
        'hand_flexion': ('H', [688], 'Flexed hand cannot be inferred from COCO wrist location'),
        'shot_timing': ('R', [688], 'Opponent shot event required; no generic raised-arm rule in this paragraph')},
 'H6': {'acceleration': ('R', [695], 'Maximal acceleration and overtaking require opponent, distance, ball direction and capability baseline'),
        'shield': ('R', [695], 'Shoulder/two-arm shielding and slight side lean are relative to opponent proximity'),
        'possession': ('B', [695], 'Possession followed immediately by dribbling needs ball tracking')},
}


def _runs(mask):
    edges = np.diff(np.r_[False, mask, False].astype(int))
    return zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1))


def judge_steal(kp2d, conf, fps, action, *, extras=None):
    p, c = np.asarray(kp2d, dtype=float).copy(), np.asarray(conf, dtype=float)
    if p.ndim != 3 or p.shape[1:] != (17, 2) or c.shape != p.shape[:2]:
        raise ValueError('Expected kp2d [T,17,2], conf [T,17]')
    if not np.isscalar(fps) or not np.isfinite(fps) or fps <= 0:
        raise ValueError('fps must be finite and positive')
    good = np.isfinite(p).all(axis=2) & np.isfinite(c) & (c >= LIMIT['confidence'])
    specs = dict(SPECS.get(action, {}))
    if specs:
        specs['no_collision'] = ('R', [665] if action in ('H1', 'H2') else [674] if action in ('H3', 'H4', 'H5') else [695],
                                 'Contact/foul and opponent collision cannot be judged from a single player track')
    checks = {k: dict(status='unknown', tier=t, textbook_lines=lines, reason=reason)
              for k, (t, lines, reason) in specs.items()}
    out = dict(action=action, verdict='KHONG_DU_DU_LIEU', errors=[], metrics={},
               quality=dict(valid_frac=float(good.mean()) if good.size else 0., checks=checks),
               coverage=0., unchecked=[])
    quality_ok = False
    reason = 'Unsupported action or insufficient duration/confident torso'

    def finish():
        result = apply_verdict(out, {k: v[0] for k, v in specs.items()}, quality_ok=quality_ok,
                               quality_reason='' if quality_ok else reason)
        for item in result['unchecked']:
            item['textbook_lines'] = checks[item['check']]['textbook_lines']
        return result

    def supported(mask):
        return bool(mask.size and mask.mean() >= LIMIT['valid_fraction'])

    def record(key, value, bad, threshold, frame, detail):
        lines = specs[key][1]
        checks[key] = dict(status='fail' if bad else 'pass', value=float(value), frame=int(frame),
                           textbook_lines=lines, observation=detail)
        out['metrics'][key] = dict(value=float(value), unit=THRESHOLDS[threshold]['unit'])
        if bad:
            out['errors'].append(dict(code=action+'_'+key, name_vi={'step':'Chưa có bước tiến quan sát được',
                'reach':'Tay chưa thực hiện động tác yêu cầu', 'lunge':'Thân chưa lao về trước',
                'return':'Chưa trở về tư thế ban đầu', 'knee':'Gối chưa khuỵu'}[key],
                frame=int(frame), value=float(value), threshold=THRESHOLDS[threshold].copy(),
                textbook_lines=lines, evidence=dict(check=key, textbook_lines=lines, detail=detail)))

    if not specs or len(p) < max(LIMIT['smooth_order']+2, np.ceil(fps*LIMIT['min_duration'])):
        return finish()
    p[~good] = np.nan
    window = max(LIMIT['smooth_order']+2, round(fps*LIMIT['smooth_window']))
    window += 1-window % 2
    for j in range(17):
        for a, b in _runs(good[:, j]):
            w = min(window, b-a if (b-a) % 2 else b-a-1)
            if w > LIMIT['smooth_order']:
                p[a:b, j] = savgol_filter(p[a:b, j], w, LIMIT['smooth_order'], axis=0)
    torso = good[:, [5, 6, 11, 12]].all(axis=1)
    shoulder = p[:, [5, 6]].mean(axis=1)
    hip = p[:, [11, 12]].mean(axis=1)
    lengths = np.linalg.norm(shoulder-hip, axis=1)
    torso &= lengths >= LIMIT['min_torso']
    if not supported(torso):
        return finish()
    quality_ok = True
    scale = float(np.median(lengths[torso]))
    p /= scale
    shoulder, hip = shoulder/scale, hip/scale
    out['metrics']['torso_px'] = scale
    # Pose diagnostics explicitly never act as ball/contact substitutes.
    if torso.all():
        out['metrics']['projected_body_travel'] = float(np.ptp(hip[:, 0]))
        out['metrics']['projected_shoulder_width_range'] = float(np.ptp(np.abs(p[:, 6, 0]-p[:, 5, 0])))
        if action == 'H1' and np.ptp(lengths)/scale <= LIMIT['scale_variation']:
            sw = np.abs(p[:, 6, 0]-p[:, 5, 0])
            hw = np.abs(p[:, 12, 0]-p[:, 11, 0])
            # Positive-only evidence: both girdles visibly change projection.
            # Unchanged projection cannot disprove an axial turn in depth.
            change = np.minimum(np.abs(sw-sw[0]), np.abs(hw-hw[0]))
            frame = int(np.argmax(change))
            if change[frame] >= LIMIT['turn_projection'] and (sw[frame]-sw[0])*(hw[frame]-hw[0]) > 0:
                record('body_turn', change[frame], False, 'turn_projection', frame,
                       'Consistent shoulder/hip projection change under fixed-camera assumption; turn angle and ball-pull timing unverified')
    face = good[:, [0, 3, 4]].all(axis=1)
    offset = p[:, 0, 0]-p[:, [3, 4], 0].mean(axis=1)
    profile = torso & face & (np.abs(p[:, 6, 0]-p[:, 5, 0]) <= LIMIT['profile_width']) & (np.abs(offset) >= LIMIT['profile_face_offset'])
    stable = torso.all() and np.ptp(lengths)/scale <= LIMIT['scale_variation']
    profile_ok = bool(profile.all() and stable and (np.all(offset > 0) or np.all(offset < 0)))
    out['quality']['view'] = 'stable_profile' if profile_ok else 'unestablished'
    # Body turn changes shoulder projection but is not identifiable in 3D:
    # retain the observable range as a diagnostic, never fail for absent range.
    if action not in ('H2', 'H3') or not profile_ok:
        return finish()
    direction = float(np.sign(np.median(offset)))
    complete_legs = good[:, [11, 12, 13, 14, 15, 16]].all()
    if complete_legs:
        ankle = p[:, [15, 16], 0]*direction
        excursion = np.max(ankle-ankle[0], axis=0)
        step = float(np.max(excursion))
        frame = int(np.argmax(np.max(ankle-ankle[0], axis=1)))
        record('step', step, step < LIMIT['step'], 'step', frame,
               'Projected ankle advance in established facing direction; not foot contact or exact step order')
        if action == 'H3' and step >= LIMIT['step']:
            residual = float(np.max(np.abs(ankle[-1]-ankle[0])))
            record('return', residual, residual > LIMIT['return'], 'return', len(p)-1,
                   'End ankle positions relative to start in complete action clip; not a contact event')
    arms = good[:, [5, 6, 7, 8, 9, 10]].all()
    if action == 'H2':
        if arms:
            wrists = p[:, [9, 10], 0]*direction
            advance = wrists-wrists[0]
            values = np.min(advance, axis=1)
            frame = int(np.argmax(values))
            record('reach', values[frame], values[frame] < LIMIT['reach'], 'reach', frame,
                   'Both wrists advance in the facing direction, including body travel; does not verify holding/pushing ball')
        travel = (hip[:, 0]-hip[0, 0])*direction
        frame = int(np.argmax(travel))
        record('lunge', travel[frame], travel[frame] < LIMIT['lunge'], 'lunge', frame,
               'Projected body advance; no inference about distance to ball-handler')
    else:
        # Reaching frame is a pose event only; catch/strike timing stays unknown.
        if arms:
            reach = (p[:, [9, 10], 0]-p[:, [5, 6], 0])*direction
            frame, side = np.unravel_index(np.argmax(reach), reach.shape)
            h, e, w = (5, 7, 9) if side == 0 else (6, 8, 10)
            u, v = p[frame, h]-p[frame, e], p[frame, w]-p[frame, e]
            nu, nv = np.linalg.norm(u), np.linalg.norm(v)
            if min(nu, nv) >= LIMIT['min_segment'] and reach[frame, side] >= LIMIT['reach']:
                angle = float(np.degrees(np.arccos(np.clip(np.dot(u,v)/(nu*nv), -1, 1))))
                record('reach', angle, angle < LIMIT['elbow_extension'], 'elbow_extension', frame,
                       'Elbow extension at maximum forward wrist reach; strike direction may be front or below')
                if complete_legs:
                    angles = []
                    for h, k, a in ((11,13,15), (12,14,16)):
                        u, v = p[frame,h]-p[frame,k], p[frame,a]-p[frame,k]
                        nu, nv = np.linalg.norm(u), np.linalg.norm(v)
                        if min(nu,nv) >= LIMIT['min_segment']:
                            angles.append(float(np.degrees(np.arccos(np.clip(np.dot(u,v)/(nu*nv), -1, 1)))))
                    if len(angles) == 2:
                        angle = min(angles)
                        record('knee', angle, angle > LIMIT['knee'], 'knee', frame,
                               'At least one visible flexed knee at forward reach, not estimated ground reaction')
    return finish()


# One-based physical LF lines; preserve standalone CRs inside source lines.
TEXTBOOK_LINES = {a: {k: list(v[1]) for k, v in specs.items()} for a, specs in SPECS.items()}
for _a, _specs in TEXTBOOK_LINES.items():
    _specs["no_collision"] = [665] if _a in ("H1", "H2") else [674] if _a in ("H3", "H4", "H5") else [695]
