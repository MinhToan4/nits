"""COCO-17 dribble and movement proxies, fixed upright camera, image y down.

Action is supplied by the caller; event gates prevent judging unrelated/static
poses as successful actions. Ball handling and legal foot contacts stay unknown.
"""
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks, savgol_filter
import yaml

from .verdict import apply_verdict
from .borderline import near_threshold, reason as near_reason
from .event_checks import enrich


THRESHOLDS = yaml.safe_load(Path(__file__).with_name(
    "dribble_move_thresholds.yaml").read_text(encoding="utf-8"))
LIMIT = {k: v["value"] for k, v in THRESHOLDS.items()}
ERROR_NAMES = {
    "A0_knee_flexion": "Đi với gối quá thẳng",
    "A1_knee_flexion": "Chạy với gối quá thẳng",
    "A1_trunk_lean": "Thân ngả sau khi chạy tự nhiên",
    "A3_trunk_lean": "Thân ngả sau khi chạy lùi",
    "D1_knee_flexion": "Dẫn bóng với gối quá thẳng",
    "D1_trunk_lean": "Thân ngả sau khi dẫn bóng",
    "D1_elbow_pivot": "Khuỷu tay thiếu ổn định khi dẫn bóng",
    "A2a": "Các bước đầu tăng tốc chưa ngắn và nhanh",
    "A2b": "Độ ngả thân không phù hợp khi giảm tốc",
    "A6_takeoff": "Nhảy hai chân nhưng chân giậm không đúng",
    "A7_takeoff": "Nhảy một chân nhưng chân giậm không đúng",
    "A6_arm_swing": "Hai tay chưa vung lên khi nhảy hai chân",
    "A7_arm_swing": "Hai tay chưa vung lên khi nhảy một chân",
    "A6_knee_flexion": "Gối quá thẳng khi chuẩn bị hoặc tiếp đất",
    "A7_knee_flexion": "Gối quá thẳng khi chuẩn bị hoặc tiếp đất",
    "A7_swing_leg": "Chân lăng chưa nâng lên khi bật nhảy",
    "A7_last_stride": "Bước cuối chạy đà chưa dài hơn bước trước",
}
CORE_CHECKS = {
    "A0": ("walking", "knee_flexion"),
    "A2": ("speed_change", "deceleration_lean", "initial_steps"),
    "A6": ("jump_event", "knee_flexion", "arm_swing", "landing_flexion"),
    "A7": ("jump_event", "knee_flexion", "arm_swing", "landing_flexion", "swing_leg", "last_stride"),
    "D3": ("speed_change", "bounce_speed_relation"),
    "D1": ("dribble_path", "knee_flexion", "head_pitch", "free_arm", "elbow_pivot", "trunk_lean"),
    "D2": ("hand_change", "knee_flexion", "head_pitch"),
    "A1": ("running", "head_pitch", "shoulders", "knee_flexion", "trunk_lean", "arm_swing"),
    "A3": ("running", "backward_direction", "knee_flexion", "trunk_lean"),
    "A4": ("running", "side_direction", "foot_direction"),
    "A5": ("direction_change", "turn_rhythm"),
    "A8": ("two_step_stop", "knee_flexion", "balance", "post_stop_sway"),
    "A9": ("jump_stop", "knee_flexion", "balance", "post_stop_sway"),
    "A10": ("pivot", "knee_flexion", "bobbing", "balance", "pivot_foot_drift"),
}


def _check_frame(frame, offset=0):
    """Frame index a check was measured at (None when the rule has no single frame)."""
    try:
        f = float(frame)
    except (TypeError, ValueError):
        return None
    return int(offset + f) if f == f else None


def _angle(a, b, c):
    u, v = a - b, c - b
    den = np.linalg.norm(u, axis=-1) * np.linalg.norm(v, axis=-1)
    return np.degrees(np.arccos(np.clip(np.sum(u * v, axis=-1) /
                                      np.maximum(den, LIMIT["numeric_epsilon"]), -1, 1)))


def _runs(mask):
    edges = np.diff(np.r_[False, mask, False].astype(int))
    return zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1))


def judge(kp2d, conf, fps, action, *, segment=None, tier="P", pivot_foot=None, events=None, extras=None):
    """Return JSON-compatible verdict/evidence with original clip frame indices.

    segment is a half-open (start, end) frame interval. D1/D2 otherwise truncate
    at the first sustained bilateral wrist lift (gather proxy). tier='R' enables
    ankle drift only when pivot_foot ('left'/'right') is supplied by the caller;
    it never establishes a travelling violation. Only bounded short gaps fill.
    """
    p, c = np.asarray(kp2d, float), np.asarray(conf, float)
    if p.ndim != 3 or p.shape[1:] != (17, 2) or c.shape != p.shape[:2]:
        raise ValueError("Expected kp2d [T,17,2] and conf [T,17]")
    if not np.isscalar(fps) or not np.isfinite(fps) or fps <= 0:
        raise ValueError("fps must be finite and positive")
    if tier not in ("P", "R") or pivot_foot not in (None, "left", "right"):
        raise ValueError("tier must be P/R; pivot_foot must be left/right/None")
    ev = {} if events is None else dict(events)
    fps = float(fps)
    begin, end = 0, len(p)
    if segment is not None:
        if (len(segment) != 2 or any(isinstance(x, bool) or not isinstance(x, (int, np.integer))
                                     for x in segment)):
            raise ValueError("segment must contain integer frame bounds")
        begin, end = map(int, segment)
        if not 0 <= begin < end <= len(p):
            raise ValueError("segment must be inside clip and nonempty")
    p, c = p[begin:end].copy(), c[begin:end].copy()
    good = np.isfinite(p).all(2) & np.isfinite(c) & (c >= LIMIT["confidence"])
    out = dict(action=action, verdict="KHONG_DU_DU_LIEU", errors=[], metrics={},
               quality=dict(valid_frac=float(good.mean()) if good.size else 0.,
                            checks={}, tier=tier, event_is_proxy=True))
    q, m = out["quality"], out["metrics"]

    def unknown(rule, reason):
        q["checks"][rule] = dict(status="unknown", reason=reason)

    def check(rule, code=None, value=0., limit=None, bad=False, frame=0, detail=""):
        near = near_threshold(value, limit, THRESHOLDS[limit]["value"]) if limit in THRESHOLDS else None
        if near:
            q["checks"][rule] = dict(status="unknown", reason=near_reason(near), value=float(value),
                                     frame=_check_frame(frame, begin), near_threshold=near)
            return
        q["checks"][rule] = dict(status="fail" if bad else "pass", value=float(value),
                                 frame=_check_frame(frame, begin))
        if bad:
            out["errors"].append(dict(code=code, name_vi=ERROR_NAMES.get(code, detail), frame=int(begin + frame),
                                      value=float(value), threshold=THRESHOLDS[limit].copy(),
                                      evidence=dict(rule=rule, detail=detail, tier=tier)))

    def finish():
        core = CORE_CHECKS.get(action, ())
        tiers = {"ball_position": "B", "ball_control": "B", "change_subtype": "B",
                 "wrist_stiffness": "H", "flight_phase": "R", "rear_awareness": "R",
                 "ball_facing": "B", "concealment": "R", "travelling": "R",
                 "pivot_legality": "R", "pivot_foot_drift": "R",
                 "initial_steps": "R", "jump_event": "R", "last_stride": "R",
                 "bounce_speed_relation": "B", "head_pitch": "R", "ball_side_lean": "B"}
        extra = {
            "A0": {"gait_contacts": ("R", "Walking versus running requires actual ground-contact events")},
            "A1": {"trunk_lean": ("R", "Profile forward facing and phase required for slight forward lean"),
                   "running_knees": ("R", "Natural flexion varies by gait phase; labelled stance interval required"),
                   "relaxed_arm_swing": ("H", "Pose can describe arm swing but cannot measure relaxation or hand tension"),
                   "foot_surface": ("R", "Forefoot/whole-foot placement needs foot landmarks")},
            "A3": {"trunk_lean": ("R", "Known facing and profile lean phase required")},
            "A5": {"push_off_foot": ("R", "Opposite-direction ground push needs contact events and court turn direction")},
            "A8": {"heel_outward": ("R", "Heel/toe landmarks needed for outward first foot and sole drag"),
                   "oblique_torso": ("R", "Calibrated court/foot heading needed for oblique stopping posture")},
            "A9": {"backward_lean": ("R", "Travel bearing and profile view at independently established landing required"),
                   "foot_edge_drag": ("R", "COCO-17 lacks foot-edge contact")},
            "A10": {"back_pivot": ("R", "Heel/toe pivot bearing and requested front/back variant required; projected shoulder rotation is insufficient"),
                    "forefoot_weight": ("R", "Forefoot pressure and pivot weight distribution not visible")},
        }.get(action, {})
        for key, (check_tier, reason) in extra.items():
            if key not in q["checks"]: unknown(key, reason)
            tiers[key] = check_tier
        for key in ("foot_push", "foot_surface", "gait_contacts", "initial_steps", "last_stride"):
            tiers[key] = "R"
        prerequisite = next((q["checks"][key]["reason"] for key in ("duration", "torso")
                             if q["checks"].get(key, {}).get("status") == "unknown"), None)
        for key in core:
            if key not in q["checks"]:
                unknown(key, "Prerequisite unavailable: " + prerequisite if prerequisite else
                        "Required supported pose or independent action event unavailable")
        for key, item in q["checks"].items():
            item["textbook_lines"] = TEXTBOOK_LINES.get(action, {}).get(key, [])
        for error in out["errors"]:
            cited = q["checks"][error["evidence"]["rule"]]["textbook_lines"]
            error["textbook_lines"] = cited
            error["evidence"]["textbook_lines"] = cited
        # Preserve action/event gates: isolated posture is not an observed action.
        checks = q["checks"]
        required = core[:1] + (("backward_direction",) if action == "A3" else
                              ("side_direction",) if action == "A4" else ())
        quality_ok = bool(core) and all(checks.get(key, {}).get("status") in ("pass", "fail")
                                       for key in required)
        quality_ok = quality_ok and not any(checks.get(key, {}).get("status") == "unknown"
                                            for key in ("duration", "torso"))
        m["segment_frames"] = [begin, end]
        event_extras = None if extras is None else dict(extras)
        if event_extras is not None:
            for key in ('feet', 'feet_conf'):
                if event_extras.get(key) is not None:
                    event_extras[key] = np.asarray(event_extras[key])[begin:end]
            if event_extras.get('ball') is not None:
                ball = dict(event_extras['ball'])
                for key in ('xy', 'status', 'conf'):
                    ball[key] = np.asarray(ball[key])[begin:end]
                if 'segments' in ball.get('meta', {}):
                    ball['meta'] = {**ball['meta'], 'segments': ball['meta']['segments'][begin:end]}
                event_extras['ball'] = ball
            if pivot_foot is not None:
                event_extras.setdefault('pivot_foot', pivot_foot)
            if action in ("D1", "D2"):
                # Dribbling has no foot-event checks. A failed jump detector
                # must not masquerade as its action prerequisite/diagnostic.
                event_extras.pop('feet', None)
                event_extras.pop('feet_conf', None)
        event_core, tiers = enrich(out, np.asarray(kp2d)[begin:end], np.asarray(conf)[begin:end], fps,
                                  event_extras, TEXTBOOK_LINES.get(action, {}),
                                  {key: tiers.get(key, "P") for key in core}, tiers)
        if event_extras is not None:
            quality_ok = (bool(core) and all(checks.get(key, {}).get('status') in ('pass','fail') for key in required)
                          and not any(checks.get(key, {}).get('status') == 'unknown' for key in ('duration','torso')))
            for error in out['errors']:
                if error['evidence'].get('event_proxy') or error['evidence'].get('ball_proxy'):
                    error['frame'] += begin
            for item in out['quality']['checks'].values():
                if item.get('detail') and 'frame' in item:
                    item['frame'] += begin
            if 'ball_events' in m:
                m['ball_events']['meta']['frame_origin'] = begin
        quality_reason = ""
        if not quality_ok:
            quality_reason = prerequisite or (checks.get(required[0], {}).get("reason") if required else
                                               "Unsupported action") or "Required supported action/event proxy unavailable"
        result = apply_verdict(out, event_core, check_tiers=tiers,
                               quality_ok=quality_ok, quality_reason=quality_reason)
        for item in result["unchecked"]:
            item["textbook_lines"] = checks[item["check"]]["textbook_lines"]
        return result

    if action not in CORE_CHECKS:
        unknown("action", "action not implemented")
        return finish()
    if len(p) < max(5, int(np.ceil(fps * LIMIT["min_duration"]))):
        unknown("duration", "Clip too short")
        return finish()
    observed = good.copy()
    for j in range(17):
        valid = np.flatnonzero(good[:, j])
        for a, b in zip(valid[:-1], valid[1:]):
            if 1 < b-a <= fps * LIMIT["max_gap"] + 1:
                p[a:b+1, j] = np.linspace(p[a, j], p[b, j], b-a+1)
                good[a:b+1, j] = True
    q["interpolated_frac"] = float((good & ~observed).mean())
    torso_ok = good[:, [5, 6, 11, 12]].all(1)
    q["torso_valid_frac"] = float(torso_ok.mean())
    if torso_ok.mean() < LIMIT["valid_fraction"]:
        unknown("torso", "Insufficient shoulders/hips after bounded short-gap interpolation "
                f"({torso_ok.mean():.3f} supported; requires {LIMIT['valid_fraction']:.3f})")
        return finish()
    scale = float(np.median(np.linalg.norm(p[torso_ok, 5:7].mean(1) -
                                          p[torso_ok, 11:13].mean(1), axis=1)))
    if scale < LIMIT["min_torso"]:
        unknown("torso", "Degenerate torso")
        return finish()
    m["torso_px"] = scale
    p /= scale
    # Smooth supported runs without crossing remaining occlusions.
    window = max(LIMIT["smooth_order"] + 2, round(fps * LIMIT["smooth_window"]))
    window += 1 - window % 2
    for j in range(17):
        for a, b in _runs(good[:, j]):
            w = min(window, b-a if (b-a) % 2 else b-a-1)
            if w > LIMIT["smooth_order"]:
                p[a:b, j] = savgol_filter(p[a:b, j], w, LIMIT["smooth_order"], axis=0)
    hip, shoulder = p[:, 11:13].mean(1), p[:, 5:7].mean(1)
    if action in ("D1", "D2") and segment is None:
        lift = (good[:, [9, 10, 11, 12]].all(1) &
                ((p[:, [9, 10], 1] - hip[:, None, 1]) < -LIMIT["gather_height"]).all(1))
        for a, b in _runs(lift):
            if b - a >= np.ceil(fps * LIMIT["gather_duration"]):
                end = begin + int(a)
                p, good, hip, shoulder = p[:a], good[:a], hip[:a], shoulder[:a]
                m["gather_frame"] = end
                # Re-estimate scale from the retained interval, excluding shot.
                mask = good[:, [5, 6, 11, 12]].all(1)
                if mask.any():
                    factor = float(np.median(np.linalg.norm(shoulder[mask]-hip[mask], axis=1)))
                    if factor * scale < LIMIT["min_torso"]:
                        unknown("torso", "Degenerate pre-gather torso")
                        return finish()
                    p /= factor
                    hip /= factor
                    shoulder /= factor
                    scale *= factor
                    m["torso_px"] = scale
                break
    n = len(p)
    if n < max(5, int(np.ceil(fps * LIMIT["min_duration"]))):
        unknown("duration", "No sufficient pre-gather interval")
        return finish()

    def supported(ids, a=0, b=None, complete=False):
        mask = good[a:n if b is None else b, ids].all(1)
        return bool(mask.size and (mask.all() if complete else mask.mean() >= LIMIT["valid_fraction"]))

    def knee(a=0, b=None, rule="knee_flexion"):
        b = n if b is None else b
        ids = [11, 12, 13, 14, 15, 16]
        if not supported(ids, a, b):
            unknown(rule, "Missing hip/knee/ankle support")
            return
        mask = good[a:b, ids].all(1)
        if np.median(np.linalg.norm(p[a:b, 5] - p[a:b, 6], axis=1)) >= LIMIT["profile_width"]:
            unknown(rule, "Frontal/oblique flexion plane: projected straight knees cannot prove extended knees")
            return
        angles = []
        for h, k, ankle in ((11, 13, 15), (12, 14, 16)):
            lengths = [np.linalg.norm(p[a:b, u] - p[a:b, v], axis=1) for u, v in ((h, k), (k, ankle))]
            mask &= (np.minimum(*lengths) >= LIMIT["min_segment"])
            angles.append(_angle(p[a:b, h], p[a:b, k], p[a:b, ankle]))
        if mask.mean() < LIMIT["valid_fraction"]:
            unknown(rule, "Projected leg segments too short")
            return
        value = float(np.median(np.mean(angles, axis=0)[mask]))
        code = {"A3": "A3a", "A8": "A8b", "A9": "A9b", "A10": "A10b"}.get(action, action + "_knee_flexion")
        check(rule, code, value, "upright_knee", value > LIMIT["upright_knee"], a,
              "Too upright: median projected knee angle (COM height proxy)")

    def head():
        unknown("head_pitch", "Eye gaze toward ball/court cannot be established by nose-ear pitch; gaze/context required")

    def forward_lean():
        if not supported([0, 3, 4, 5, 6, 11, 12], complete=True):
            unknown("trunk_lean", "Continuous face and torso required")
            return
        face = p[:, 0, 0] - p[:, [3, 4], 0].mean(1)
        if abs(np.median(face)) < LIMIT["profile_offset"] or np.median(np.linalg.norm(p[:, 5] - p[:, 6], axis=1)) >= LIMIT["profile_width"]:
            unknown("trunk_lean", "Profile facing unavailable; forward/back lean unresolved")
            return
        value = float(np.median((shoulder[:, 0] - hip[:, 0]) * np.sign(np.median(face))))
        check("trunk_lean", action + "_trunk_lean", value, "lean_tolerance", value < -LIMIT["lean_tolerance"],
              detail="Projected forward torso inclination relative to profile face; tolerance includes near-vertical")

    def lean_backward(a=0, b=None):
        b = n if b is None else b
        if not supported([5, 6, 11, 12], a, b, complete=True):
            unknown("deceleration_lean", "Continuous torso required")
            return
        if np.median(np.linalg.norm(p[a:b, 5] - p[a:b, 6], axis=1)) >= LIMIT["profile_width"]:
            unknown("deceleration_lean", "Profile torso needed; depth lean unresolved")
            return
        direction = np.sign(np.median(velocity[a:b, 0]))
        value = float(np.median((shoulder[a:b, 0] - hip[a:b, 0]) * direction))
        check("deceleration_lean", "A2b", value, "lean_tolerance", value > LIMIT["lean_tolerance"], a,
              "During slowing, torso should lean backward relative to travel")

    if action in ("D1", "D2"):
        unknown("ball_position", "No ball track: D1d front/central ball position and true bounce height unknown")
        unknown("wrist_stiffness", "COCO-17 lacks hand orientation/fingers: D1a stiff wrist is unobservable")
        unknown("ball_control", "No ball track: D1b loss of control and actual hand transfer unknown")
        candidates = []
        for wrist in (9, 10):
            if not supported([wrist, 11, 12]):
                continue
            y = p[:, wrist, 1] - hip[:, 1]
            peaks, troughs, intervals = [], [], []
            # Long gaps remain boundaries. Each admitted cycle must contain
            # both extrema in one sufficiently long supported run.
            for a, b in _runs(good[:, [wrist, 11, 12]].all(1)):
                if b-a < np.ceil(fps * LIMIT["min_duration"]):
                    continue
                high, _ = find_peaks(y[a:b], prominence=LIMIT["wrist_prominence"],
                                     distance=max(1, round(fps * LIMIT["cycle_spacing"])))
                low, _ = find_peaks(-y[a:b], prominence=LIMIT["wrist_prominence"])
                if len(high) and len(low):
                    peaks.extend((high+a).tolist())
                    troughs.extend((low+a).tolist())
                    intervals.append([a, b])
            if intervals:
                excursion = max(float(np.ptp(y[a:b])) for a, b in intervals)
                candidates.append((excursion, wrist, np.asarray(peaks), np.asarray(troughs), intervals))
        if not candidates:
            unknown("dribble_path", "No up/down wrist cycle within a supported run of minimum duration "
                    "and sufficient overall wrist/hip support; not proof of absent dribbling")
            return finish()
        known_wrist = {"left": 9, "right": 10}.get(ev.get("dribbling_hand"))
        identified = [item for item in candidates if item[1] == known_wrist]
        _, wrist, peaks, troughs, intervals = max(identified or candidates, key=lambda x: x[0])
        m.update(dribbling_hand="left" if wrist == 9 else "right",
                 wrist_cycle_frames=(peaks + begin).tolist(),
                 wrist_cycle_intervals=[[int(a+begin), int(b+begin)] for a, b in intervals],
                 height_proxy="high" if np.median(p[troughs, wrist, 1] - hip[troughs, 1]) < LIMIT["wrist_high"] else "low")
        if supported([11, 12], complete=True):
            speed = float(np.median(np.linalg.norm(np.gradient(hip, axis=0) * fps, axis=1)))
            m["movement_proxy"] = "moving" if speed > LIMIT["moving_speed"] else "in_place"
        if action == "D2":
            unknown("change_subtype", "Wrist path cannot resolve behind-back/between-legs depth or confirm ball transfer")
            if not supported([9, 10, 11, 12], complete=True):
                unknown("hand_change", "Both continuous wrist paths required")
                return finish()
            events = []
            for w in (9, 10):
                x = p[:, w, 0] - hip[:, 0]
                for i in range(1, n - 1):
                    r = max(2, round(fps * LIMIT["cycle_spacing"]))
                    a, b = max(0, i-r), min(n, i+r)
                    before, after = np.median(x[a:i]), np.median(x[i:b])
                    if before * after < 0 and min(abs(before), abs(after)) > LIMIT["hand_margin"]:
                        if p[i, w, 1] > shoulder[i, 1]:
                            events.append(i)
            if not events or len(candidates) < 2:
                unknown("hand_change", "No bilateral cycles plus sustained wrist crossing near waist")
                return finish()
            m.update(hand_change_frame=begin + int(events[0]), change_candidate="crossover_or_occluded_transfer")
            check("hand_change", value=len(events), detail="Unconfirmed wrist crossing proxy")
        else:
            check("dribble_path", value=len(peaks))
            other = 10 if wrist == 9 else 9
            sh, el = (6, 8) if other == 10 else (5, 7)
            if (known_wrist is not None and known_wrist != wrist) or (known_wrist is None and len(candidates) > 1):
                unknown("free_arm", "Bilateral wrist cycles do not identify the ball hand/free arm; independent dribbling hand required")
            elif supported([sh, el, other, 11, 12]):
                mask = good[:, [sh, el, other, 11, 12]].all(1)
                reach = abs(p[mask, other, 0] - hip[mask, 0])
                extension = _angle(p[mask, sh], p[mask, el], p[mask, other])
                bad_fraction = float(np.mean((reach < LIMIT["free_arm_reach"]) &
                                             (extension > LIMIT["free_arm_extended"])))
                check("free_arm", "D1e", bad_fraction, "valid_fraction",
                      bad_fraction >= LIMIT["valid_fraction"], frame=int(np.flatnonzero(mask)[0]),
                      detail="Free arm hangs extended close to trunk; protection proxy only")
                q['checks']['free_arm']['valid_frac'] = float(mask.mean())
            else:
                unknown("free_arm", "Free arm unavailable")
        if action == "D1":
            elbow = 7 if wrist == 9 else 8
            if ev.get("dribbling_hand") == ("left" if wrist == 9 else "right") and supported([elbow, 11, 12], complete=True) and np.median(np.linalg.norm(p[:, 5] - p[:, 6], axis=1)) < LIMIT["profile_width"]:
                relative = p[:, elbow] - hip
                value = float(np.max(np.linalg.norm(relative - np.median(relative, axis=0), axis=1)))
                check("elbow_pivot", "D1_elbow_pivot", value, "elbow_excursion", value > LIMIT["elbow_excursion"],
                      detail="Elbow-relative-to-torso stability over wrist cycles; not wrist stiffness")
            else: unknown("elbow_pivot", "Independent dribbling hand, profile view and continuous elbow required; wrist cycle alone cannot identify ball hand")
            forward_lean()
            unknown("ball_side_lean", "Lateral inclination toward ball needs independently known ball side")
        knee()
        head()
        return finish()

    if not supported([11, 12], complete=True):
        unknown("trajectory", "Continuous hip trajectory required; long gaps are not bridged")
        return finish()
    velocity = np.gradient(hip, axis=0) * fps
    speed = np.linalg.norm(velocity, axis=1)
    m["median_speed_torso_s"] = float(np.median(speed))
    radius = max(2, round(fps * LIMIT["event_window"]))

    def stride_events():
        raw = ev.get("foot_contacts")
        if raw is None or ev.get("foot_contacts_reliable") is not True:
            return None
        raw = np.asarray(raw, float)
        if raw.shape != (len(kp2d), 2) or not np.all(np.isnan(raw) | (raw == 0) | (raw == 1)):
            raise ValueError("foot_contacts must be [T,2] with 0/1/NaN")
        raw = raw[begin:end]
        if not np.isfinite(raw).all() or not supported([15, 16], complete=True): return None
        if np.median(np.linalg.norm(p[:, 5] - p[:, 6], axis=1)) >= LIMIT["profile_width"]: return None
        onsets = np.argwhere((raw[1:] == 1) & (raw[:-1] == 0))
        return [(int(t + 1), int(side)) for t, side in onsets]

    if action in ("A0", "A2", "D3"):
        if action == "A0":
            if not supported([15, 16], complete=True) or np.median(speed) < LIMIT["moving_speed"]:
                unknown("walking", "No supported translation with ankles; depth walking unresolved")
            else:
                excursion = float(np.ptp(p[:, 15, 0] - p[:, 16, 0]))
                if excursion >= LIMIT["leg_excursion"]:
                    check("walking", value=excursion, detail="Walking-labelled clip with projected gait; contacts not inferred")
                    knee()
                else: unknown("walking", "No alternating leg excursion")
            unknown("gait_contacts", "Walking versus running requires foot-contact events")
            return finish()
        spread = float(np.quantile(speed, LIMIT["speed_high_quantile"]) - np.quantile(speed, LIMIT["speed_low_quantile"]))
        if spread < LIMIT["speed_change"]:
            unknown("speed_change", "No resolved projected speed change; depth motion or wrong interval possible")
        else:
            check("speed_change", value=spread, detail="Image-plane speed variation, not court speed")
            if action == "A2":
                decel = np.flatnonzero(np.gradient(speed) * fps < -LIMIT["deceleration"])
                if len(decel): lean_backward(int(decel[0]), int(decel[-1]) + 1)
                else: unknown("deceleration_lean", "No supported slowing phase in clip")
        if action == "A2":
            unknown("initial_steps", "First 4–5 short fast steps need independently labelled speed-change onset and foot contacts")
            onset = ev.get("speed_change_frame")
            strides = stride_events()
            if onset is not None and (isinstance(onset, bool) or not isinstance(onset, (int, np.integer)) or not begin <= onset < end):
                raise ValueError("speed_change_frame must be an integer inside segment")
            if strides is not None and onset is not None:
                prior = [(t, foot) for t, foot in strides if t < onset - begin]
                after = [(t, foot) for t, foot in strides if t >= onset - begin][:LIMIT["initial_step_max"]]
                if len(prior) >= 2 and len(after) >= LIMIT["initial_step_min"]:
                    sequence = prior[-2:] + after
                    alternating = all(a[1] != b[1] for a, b in zip(sequence, sequence[1:]))
                    if alternating:
                        lengths = [np.linalg.norm(p[b[0], 15+b[1]] - p[a[0], 15+a[1]]) for a, b in zip(sequence, sequence[1:])]
                        times = np.diff([x[0] for x in sequence]) / fps
                        if lengths[0] > LIMIT["min_segment"]:
                            length_ratio = float(max(lengths[1:]) / lengths[0])
                            time_ratio = float(max(times[1:]) / times[0])
                            value = max(length_ratio, time_ratio)
                            check("initial_steps", "A2a", value, "short_fast_ratio", value > LIMIT["short_fast_ratio"], after[0][0],
                                  "First 4-5 labelled acceleration contacts: shorter/faster than prior stride within tolerance")
            unknown("foot_push", "Forefoot push and relaxed hands cannot be measured with COCO-17")
        else:
            unknown("bounce_speed_relation", "Ball height and impact angle require ball tracking; wrist path is not ball trajectory")
        return finish()

    if action in ("A6", "A7"):
        contacts = ev.get("foot_contacts")
        if contacts is None or ev.get("foot_contacts_reliable") is not True:
            unknown("jump_event", "Independent reliable foot contacts required; ankle minima are not contact events")
            return finish()
        contacts = np.asarray(contacts, float)
        if contacts.shape != (len(kp2d), 2) or not np.all(np.isnan(contacts) | (contacts == 0) | (contacts == 1)):
            raise ValueError("foot_contacts must be [T,2] with 0/1/NaN")
        contacts = contacts[begin:end]
        if not np.isfinite(contacts).all() or not supported([15, 16], complete=True):
            unknown("jump_event", "Contact gap or occluded ankles")
            return finish()
        transitions = np.flatnonzero(contacts[:-1].any(1) & ~contacts[1:].any(1)) + 1
        if not len(transitions):
            unknown("jump_event", "No grounded-to-airborne transition")
            return finish()
        takeoff = int(transitions[0])
        landings = np.flatnonzero(contacts[takeoff:].any(1))
        if not len(landings):
            unknown("jump_event", "Landing outside clip")
            return finish()
        landing = takeoff + int(landings[0])
        count = int(contacts[takeoff - 1].sum())
        expected = LIMIT["two_feet"] if action == "A6" else LIMIT["one_foot"]
        check("jump_event", action + "_takeoff", count, "two_feet" if action == "A6" else "one_foot", count != expected,
              takeoff, "Independent grounded-foot count immediately before flight")
        a = max(0, takeoff - radius)
        knee(a, takeoff)
        if supported([5, 6, 9, 10], a, landing, complete=True):
            upward = (p[a, [9, 10], 1] - shoulder[a, 1]) - np.min(p[takeoff:landing, [9, 10], 1] - shoulder[takeoff:landing, None, 1], axis=0)
            value = float(np.min(upward))
            check("arm_swing", action + "_arm_swing", value, "arm_swing", value < LIMIT["arm_swing"], takeoff,
                  "Both wrists rise relative to shoulders from preparation into flight")
        else: unknown("arm_swing", "Both wrists/shoulders required through preparation and flight")
        knee(landing, min(n, landing + radius), rule="landing_flexion")
        unknown("foot_surface", "Heel-to-toe push and soft contact require foot landmarks/contact forces")
        if action == "A7":
            grounded = int(np.flatnonzero(contacts[takeoff - 1])[0])
            h, k = (12, 14) if grounded == 0 else (11, 13)
            if supported([h, k], a, landing, complete=True) and np.median(np.linalg.norm(p[a:landing, 5] - p[a:landing, 6], axis=1)) < LIMIT["profile_width"] and np.min(np.linalg.norm(p[a:landing, h] - p[a:landing, k], axis=1)) >= LIMIT["min_segment"]:
                lift = float((p[a, k, 1] - p[a, h, 1]) - np.min(p[takeoff:landing, k, 1] - p[takeoff:landing, h, 1]))
                check("swing_leg", "A7_swing_leg", lift, "swing_leg", lift < LIMIT["swing_leg"], takeoff,
                      "Swing knee rises relative to same-side hip; fore-aft depth unresolved")
            unknown("last_stride", "Last approach stride longer than previous needs labelled approach contacts and visible travel plane")
            strides = stride_events()
            before = [] if strides is None else [(t, foot) for t, foot in strides if t < takeoff]
            if len(before) >= 3:
                first, second, last = before[-3:]
                if first[1] != second[1] and second[1] != last[1]:
                    d1 = float(np.linalg.norm(p[second[0], 15+second[1]] - p[first[0], 15+first[1]]))
                    d2 = float(np.linalg.norm(p[last[0], 15+last[1]] - p[second[0], 15+second[1]]))
                    if d1 > LIMIT["min_segment"]:
                        check("last_stride", "A7_last_stride", d2/d1, "long_stride_ratio", d2/d1 < LIMIT["long_stride_ratio"], last[0],
                              "Projected final approach stride longer than previous; reliable contacts and profile required")
        return finish()

    if action in ("A1", "A3", "A4"):
        if not supported([15, 16], complete=True):
            unknown("running", "Continuous ankles required for gait proxy")
            return finish()
        excursion = float(np.ptp(p[:, 15, 0] - p[:, 16, 0]))
        m["ankle_separation_excursion"] = excursion
        if np.median(speed) < LIMIT["moving_speed"] or excursion < LIMIT["leg_excursion"]:
            unknown("running", "No supported translation plus alternating leg excursion; depth running may be invisible")
            return finish()
        check("running", value=excursion)
        unknown("flight_phase", "Ankles alone do not confirm running versus brisk walking")
        if action == "A1":
            knee()
            forward_lean()
            if supported([5, 6, 7, 8, 9, 10], complete=True):
                m["arm_excursion_torso"] = [float(np.ptp(p[:, wr, 0] - shoulder[:, 0])) for wr in (9, 10)]
                flex = max(float(np.median(_angle(p[:, sh], p[:, el], p[:, wr]))) for sh, el, wr in ((5, 7, 9), (6, 8, 10)))
                check("arm_swing", "A1a", flex, "running_arm_angle", flex > LIMIT["running_arm_angle"],
                      detail="Bent running arms; relaxation remains unobservable")
            else: unknown("arm_swing", "Continuous arm tracks required")
            head()
            if supported([3, 4, 5, 6]):
                mask = good[:, [3, 4, 5, 6]].all(1)
                gap = np.mean([np.linalg.norm(p[:, ear] - p[:, sh], axis=1)
                               for ear, sh in ((3, 5), (4, 6))], axis=0)
                value = float(np.median(gap[mask]))
                check("shoulders", "A1a", value, "raised_shoulder", value < LIMIT["raised_shoulder"],
                      detail="Small ear-shoulder gap: raised-shoulder proxy")
            else:
                unknown("shoulders", "Ears/shoulders missing")
        elif action == "A3":
            forward_lean()
            if supported([0, 3, 4, 5, 6], complete=True):
                face = p[:, 0, 0] - p[:, [3, 4], 0].mean(1)
                direction = np.sign(np.median(face))
                width = np.median(np.linalg.norm(p[:, 5] - p[:, 6], axis=1))
                if (abs(np.median(face)) > LIMIT["profile_offset"] and width < LIMIT["profile_width"]
                        and np.mean(np.sign(face) == direction) >= LIMIT["face_consistency"]):
                    signed = float(np.median(velocity[:, 0]) * direction)
                    if signed < -LIMIT["moving_speed"]:
                        check("backward_direction", value=signed)
                    else:
                        unknown("backward_direction", "No backward image-plane motion relative to profile face")
                else:
                    unknown("backward_direction", "Ambiguous profile facing")
            knee()
            unknown("rear_awareness", "Head rotation does not establish rearward visual awareness")
        else:
            width = float(np.median(np.linalg.norm(p[:, 5] - p[:, 6], axis=1)))
            if supported([5, 6], complete=True) and width > LIMIT["frontal_width"] and abs(np.median(velocity[:, 0])) > LIMIT["moving_speed"]:
                check("side_direction", value=width)
            else:
                unknown("side_direction", "No clear frontal torso with lateral image-plane translation")
            unknown("foot_direction", "COCO-17 has no toes/heels; A4 foot versus torso orientation unknown")
            unknown("ball_facing", "Ball and court heading unavailable")
        return finish()

    if action == "A5":
        turns = []
        for i in range(2*radius, n-2*radius):
            before = np.median(velocity[i-2*radius:i-radius, 0])
            after = np.median(velocity[i+radius:i+2*radius, 0])
            if before * after < 0 and min(abs(before), abs(after)) > LIMIT["turn_speed"]:
                turns.append(i)
        if not turns:
            unknown("direction_change", "No sustained image-plane reversal; depth turns unknown")
            return finish()
        i = min(turns, key=lambda x: speed[x])
        m["turn_frame"] = begin + int(i)
        check("direction_change", value=float(velocity[i+radius, 0] - velocity[i-radius, 0]))
        approach = float(np.median(speed[max(0, i-2*radius):i-radius+1]))
        exit_speed = float(np.median(speed[i+radius:min(n, i+2*radius)]))
        ratio = float(speed[i] / max(min(approach, exit_speed), LIMIT["numeric_epsilon"]))
        check("turn_rhythm", "A5a", ratio, "valid_fraction", ratio > LIMIT["valid_fraction"], i,
              "No clear deceleration at reversal and reacceleration afterward")
        unknown("concealment", "A5b intent/opponent awareness not observable")
        return finish()

    if action in ("A8", "A9"):
        unknown("travelling", "Ball gather/contact and court calibration absent; ankle tracks do not prove travelling")
        hold = max(3, round(fps * LIMIT["stop_window"]))
        stops = [a for a, b in _runs(speed < LIMIT["stationary_speed"])
                 if b-a >= hold and a >= hold and
                 np.max(speed[:a]) > LIMIT["moving_speed"]]
        if not stops or not supported([15, 16], complete=True):
            unknown("stop", "No approach followed by sustained stationary hips and supported ankles")
            return finish()
        stop = int(stops[0])
        a, b = max(0, stop-2*radius), min(n, stop+hold)
        foot_speed = np.linalg.norm(np.gradient(p[:, [15, 16]], axis=0) * fps, axis=2)
        contacts = []
        for j in (0, 1):
            runs = [u for u, v in _runs(foot_speed[a:b, j] < LIMIT["contact_speed"])
                    if v-u >= hold and a+v >= stop]
            contacts.append(a + runs[-1] if runs else None)
        m.update(stop_frame=begin+stop, ankle_settle_frames=[None if x is None else int(begin+x) for x in contacts])
        if None in contacts:
            unknown("stop", "No sustained ankle settling; foot contact unknown")
            return finish()
        gap = abs(contacts[0]-contacts[1]) / fps
        if action == "A8":
            if gap < LIMIT["two_step_gap"]:
                unknown("two_step_stop", "Settling is simultaneous; sequential two-step stop not supported")
                return finish()
            check("two_step_stop", value=gap)
        else:
            apex = a + int(np.argmin(hip[a:stop+1, 1]))
            rise = min(float(np.max(hip[a:apex+1, 1])), float(hip[stop, 1])) - hip[apex, 1]
            ankle_rise = min(float(min(np.max(p[a:apex+1, j, 1]), p[stop, j, 1]) - p[apex, j, 1]) for j in (15, 16))
            if not a < apex < stop or min(rise, ankle_rise) < LIMIT["jump_height"]:
                unknown("jump_stop", "No bilateral rise/fall plus near-synchronous ankle settling")
                return finish()
            check("jump_stop", value=rise)
        knee(stop, min(n, stop+hold))
        balance_start, balance_end = stop, min(n, stop+hold)
    else:  # A10
        unknown("pivot_legality", "Ankle center is not forefoot contact; ball gather and court context absent")
        if not supported([5, 6, 15, 16], complete=True):
            unknown("pivot", "Continuous shoulders and ankle tracks required")
            return finish()
        line = p[:, 6] - p[:, 5]
        if np.min(np.linalg.norm(line, axis=1)) < LIMIT["min_segment"]:
            unknown("pivot", "Shoulder line foreshortened; projected rotation ambiguous")
            return finish()
        rotation = float(np.ptp(np.degrees(np.unwrap(np.arctan2(line[:, 1], line[:, 0])))))
        foot_ranges = [float(np.max(np.linalg.norm(p[:, j] - p[0, j], axis=1))) for j in (15, 16)]
        m.update(projected_rotation_deg=rotation, ankle_excursions_torso=foot_ranges)
        if rotation < LIMIT["pivot_rotation"] or max(foot_ranges) < LIMIT["pivot_step"]:
            unknown("pivot", "No projected torso turn plus stepping ankle; depth pivot may be unobservable")
            return finish()
        check("pivot", value=rotation)
        bob = float(np.ptp(hip[:, 1]))
        check("bobbing", "A10b", bob, "pivot_bobbing", bob > LIMIT["pivot_bobbing"],
              detail="Hip height oscillation during supplied pivot interval")
        if tier == "R" and pivot_foot is not None:
            value = foot_ranges[0 if pivot_foot == "left" else 1]
            check("pivot_foot_drift", "A10a", value, "pivot_drift", value > LIMIT["pivot_drift"],
                  detail="Supplied pivot ankle drift in fixed camera; not a travelling ruling")
        else:
            unknown("pivot_foot_drift", "Requires tier R and externally identified pivot_foot with fixed camera")
        knee()
        balance_start, balance_end = 0, n

    a, b = balance_start, balance_end
    if supported([11, 12, 15, 16], a, b, complete=True):
        left = np.minimum(p[a:b, 15, 0], p[a:b, 16, 0])
        right = np.maximum(p[a:b, 15, 0], p[a:b, 16, 0])
        excess = float(np.maximum(left-hip[a:b, 0], hip[a:b, 0]-right).max())
        sway = float(np.ptp(hip[a:b, 0]))
        check("balance", "A10b" if action == "A10" else action+"b", max(0., excess),
              "balance_margin", excess > LIMIT["balance_margin"], a,
              "Hip projection outside ankle support interval; image-plane balance proxy")
        if action in ("A8", "A9"):
            check("post_stop_sway", action+"b", sway, "balance_sway", sway > LIMIT["balance_sway"], a,
                  "Post-stop horizontal hip sway")
    return finish()


SUPPORTED = {
    "A0": "Đi", "A2": "Chạy biến tốc", "A6": "Nhảy hai chân", "A7": "Nhảy một chân",
    "D3": "Dẫn bóng thay đổi tốc độ",
    "A1": "Chạy tự nhiên", "A3": "Chạy lùi", "A4": "Chạy nghiêng", "A5": "Chạy biến hướng",
    "A8": "Dừng hai bước", "A9": "Nhảy dừng", "A10": "Quay người",
    "D1": "Dẫn bóng tại chỗ hoặc di chuyển", "D2": "Đổi hướng hoặc đổi tay dẫn bóng",
}
judge_dribble_move = judge


def _citation_lines(action, key):
    lines = {"D1": [375, 376, 377, 383, 386, 389, 390, 391], "D2": [398, 399],
             "D3": [394], "A0": [102], "A1": [105, 106, 108, 108, 108, 108],
             "A2": [110, 112, 114], "A3": [118, 120, 120, 120], "A4": [122, 123],
             "A5": [129, 135, 135], "A6": [139], "A7": [141], "A8": [145, 156, 156, 156],
             "A9": [150, 156, 156, 156], "A10": [158, 159, 161, 161, 161, 161, 161]}.get(action, [])
    specific = {"elbow_pivot": [376], "trunk_lean": [375] if action.startswith("D") else ([106] if action == "A1" else [118]), "free_arm": [391], "ball_side_lean": [375],
                "wrist_stiffness": [375, 376, 383], "ball_position": [377, 389],
                "ball_control": [386], "bounce_speed_relation": [394],
                "landing_flexion": [141],
                "head_pitch": [390] if action.startswith("D") else [105, 108]}
    return list(dict.fromkeys(specific.get(key, lines)))

# Enumerate only clauses belonging to each action; diagnostic quality gates have no citation.
_EXTRA_CITATIONS = {
 "A0": dict(gait_contacts=[102]),
 "A1": dict(flight_phase=[106], running_knees=[106], relaxed_arm_swing=[106,108], foot_surface=[106]),
 "A2": dict(initial_steps=[110], deceleration_lean=[110,114], foot_push=[110]),
 "A3": dict(rear_awareness=[120], flight_phase=[118]),
 "A4": dict(flight_phase=[122], ball_facing=[122]),
 "A5": dict(concealment=[129,135], push_off_foot=[129]),
 "A6": dict(foot_surface=[139]), "A7": dict(foot_surface=[141]),
 "A8": dict(heel_outward=[145], oblique_torso=[145], travelling=[156]),
 "A9": dict(backward_lean=[150], foot_edge_drag=[150], travelling=[156]),
 "A10": dict(back_pivot=[158,161], forefoot_weight=[159], pivot_legality=[159,161]),
 "D1": dict(ball_position=[377,389], wrist_stiffness=[375,376,383], ball_control=[386], ball_side_lean=[375]),
 "D2": dict(ball_position=[377,389], wrist_stiffness=[375,376,383], ball_control=[386], change_subtype=[398,399]),
 "D3": dict(bounce_speed_relation=[394]),
}
TEXTBOOK_LINES = {a: {k: _citation_lines(a, k) for k in core} for a, core in CORE_CHECKS.items()}
for _a, _extra in _EXTRA_CITATIONS.items():
    TEXTBOOK_LINES[_a].update(_extra)
