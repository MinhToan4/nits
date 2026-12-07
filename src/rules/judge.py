"""COCO-17, image y downward; one shot per clip, fixed upright camera.

Errors are proxy failures, never measurements of the ball or finger action.
Unknown checks are explicit; a detected error takes precedence over unknowns.
"""
from pathlib import Path

import numpy as np
from scipy.signal import savgol_filter
import yaml

from .verdict import apply_verdict
from .borderline import near_threshold, reason as near_reason
from .event_checks import enrich, CITATIONS
from src.action_window import action_windowed


THRESHOLDS = yaml.safe_load(Path(__file__).with_name("thresholds.yaml").read_text(encoding="utf-8"))
LIMIT = {key: entry["value"] for key, entry in THRESHOLDS.items()}
CORE_CHECKS = {
    "E2": dict(elbow_height="P", prep_elbows="P", stance_width="P",
               release_extension="P", stance="R", kinetic_chain="P",
               early_forearm="P", ball_set="B", wrist_flexion_ball="H",
               ball_release="B", weight_transfer="R", gaze="H", ball_lift="B"),
    "E3": dict(prep_knees="P", stance_width="P", arm_raise="P",
               kinetic_chain="R", apex_timing="B", drift="R", ball_set="B",
               wrist_flexion_ball="H", ball_release="B", foot_push="R",
               guide_hand="B", preparation_speed="R", balance="R", takeoff_both="P", ball_lift="B"),
}
# LF-based source line numbers, preserving embedded lone CRs in the textbook.
LINES = {
    "E2": dict(elbow_height=[454, 465], prep_elbows=[453], stance_width=[453],
               release_extension=[455], stance=[453, 462], kinetic_chain=[455, 476, 477],
               early_forearm=[467], ball_set=[453, 454], wrist_flexion_ball=[455, 471],
               ball_release=[455, 465, 468], weight_transfer=[453, 455], gaze=[453], ball_lift=[453,454]),
    "E3": dict(prep_knees=[487], stance_width=[487], arm_raise=[488],
               kinetic_chain=[488, 499], apex_timing=[488, 493, 496], drift=[494, 503],
               ball_set=[487, 488], wrist_flexion_ball=[488], ball_release=[488, 496],
               foot_push=[488], guide_hand=[488], preparation_speed=[492, 504], balance=[493], ball_lift=[487,488]),
}
NAMES = {
    "E2a": "Chân trước sai bên tay ném (proxy hướng mặt)",
    "E2b": "Khuỷu thấp/lệch hoặc duỗi cẳng tay sớm",
    "E2c": "Không gập cổ tay và miết ngón tay theo bóng",
    "E2_extension": "Tay chưa gần duỗi thẳng ở tư thế kết thúc (pose)",
    "E2d": "Phối hợp chân–thân–tay không nhịp nhàng (proxy)",
    "E3a": "Bóng ra tay muộn",
    "E3b": "Phối hợp toàn thân không nhịp nhàng",
    "E3c": "Lao người về trước khi nhảy ném",
    "E3_preparation": "Tư thế chuẩn bị chưa đúng",
    "E3_arm_raise": "Tay ném chưa đưa lên vùng đầu",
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
    denominator = np.linalg.norm(u, axis=-1) * np.linalg.norm(v, axis=-1)
    cosine = np.sum(u * v, axis=-1) / np.maximum(denominator, np.finfo(float).eps)
    return np.degrees(np.arccos(np.clip(cosine, -1, 1)))


@action_windowed
def judge(kp2d, conf, fps, action, *, extras=None, _action_window=None):
    """Return JSON-compatible evidence; unsupported actions abstain.

    DUNG means evaluable proxies passed with sufficient core-check coverage;
    it is not full certainty. Coverage and unchecked evidence are always returned.
    Malformed arrays raise ValueError; insufficient observations instead abstain.
    """
    p, c = np.asarray(kp2d, dtype=float), np.asarray(conf, dtype=float)
    if p.ndim != 3 or p.shape[1:] != (17, 2) or c.shape != p.shape[:2]:
        raise ValueError("Expected kp2d [T,17,2] and conf [T,17]")
    if not np.isfinite(fps) or fps <= 0:
        raise ValueError("fps must be finite and positive")
    fps = float(fps)
    scope = _action_window or dict(start_frame=0, end_frame=len(p))
    action_start, action_end = scope["start_frame"], scope["end_frame"]
    good = np.isfinite(p).all(axis=2) & np.isfinite(c) & (c >= LIMIT["confidence"])
    out = dict(action=action, verdict="KHONG_DU_DU_LIEU", errors=[], metrics={},
               quality=dict(valid_frac=float(good.mean()) if len(p) else 0.0,
                            checks={}, unknown=[], release_is_proxy=True))
    q, m = out["quality"], out["metrics"]
    if _action_window is not None:
        m["action_window"] = _action_window
    quality_ok = False

    def unknown(rule, reason):
        q["checks"][rule] = dict(status="unknown", reason=reason)

    for rule in CORE_CHECKS.get(action, {}):
        unknown(rule, "Required preparation/event or supported view unavailable")

    def finish():
        core = CORE_CHECKS.get(action, {})
        prerequisite_reasons = "; ".join(
            q["checks"][key]["reason"] for key in
            ("duration", "torso", "shooting_arm", "shot_window", "release")
            if key in q["checks"])
        for rule, item in q["checks"].items():
            if item.get("reason") == "Required preparation/event or supported view unavailable":
                dependency = {"early_forearm": "kinetic_chain", "elbow_height": "set_point"}.get(rule)
                cause = q["checks"].get(dependency, {}).get("reason")
                item["reason"] = "Prerequisite unavailable: " + (prerequisite_reasons or cause or
                    "No identifiable supported preparation/event for this check")
            item["textbook_lines"] = TEXTBOOK_LINES.get(action, {}).get(rule, [])
        for error in out["errors"]:
            rule = error["evidence"]["rule"]
            lines = q["checks"][rule]["textbook_lines"]
            error["textbook_lines"] = lines
            error["evidence"]["textbook_lines"] = lines
        reasons = "; ".join(item["reason"] for item in q["checks"].values()
                            if item["status"] == "unknown")
        core, event_tiers = enrich(out, kp2d, conf, fps, extras,
                                  TEXTBOOK_LINES.get(action, {}), core)
        result = apply_verdict(out, core, check_tiers=event_tiers, quality_ok=quality_ok,
                               quality_reason=(q.get("unsupported_action") or
                                   "Prerequisites unavailable: " + reasons) if not quality_ok else "")
        for item in result["unchecked"]:
            item["textbook_lines"] = q["checks"][item["check"]]["textbook_lines"]
        return result

    def check(rule, code, value, limit, bad, frame, evidence):
        near = near_threshold(value, limit, THRESHOLDS[limit]["value"]) if limit in THRESHOLDS else None
        if near:
            q["checks"][rule] = dict(status="unknown", reason=near_reason(near), value=float(value),
                                     frame=_check_frame(frame), near_threshold=near)
            return
        q["checks"][rule] = dict(status="fail" if bad else "pass", value=float(value), frame=_check_frame(frame))
        if bad:
            out["errors"].append(dict(code=code, name_vi=NAMES[code], frame=int(frame),
                                      value=float(value), threshold=THRESHOLDS[limit].copy(),
                                      evidence=dict(rule=rule, detail=evidence)))

    if action not in ("E2", "E3"):
        q["unsupported_action"] = "action not implemented"
        return finish()
    if len(p) < max(LIMIT["smooth_order"] + 2, int(np.ceil(fps * LIMIT["min_duration"]))):
        unknown("duration", "Clip too short")
        return finish()
    if scope.get("reason", "").startswith("Multiple similarly prominent"):
        unknown("shot_window", scope["reason"])
        return finish()

    # Fill only short, bounded gaps. Never extrapolate or bridge long occlusion.
    p = p.copy()
    observed = good.copy()
    for j in range(17):
        valid = np.flatnonzero(good[:, j])
        for left, right in zip(valid[:-1], valid[1:]):
            if 1 < right - left <= fps * LIMIT["max_gap"] + 1:
                for axis in range(2):
                    p[left:right + 1, j, axis] = np.linspace(p[left, j, axis], p[right, j, axis], right - left + 1)
                good[left:right + 1, j] = True
    window = max(LIMIT["smooth_order"] + 2, round(fps * LIMIT["smooth_window"]))
    window += 1 - window % 2
    window = min(window, len(p) if len(p) % 2 else len(p) - 1)
    for j in range(17):
        # Smooth each valid run independently, retaining the original support mask.
        edges = np.diff(np.r_[False, good[:, j], False].astype(int))
        for start, end in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
            w = min(window, (end - start) if (end - start) % 2 else end - start - 1)
            if w > LIMIT["smooth_order"]:
                p[start:end, j] = savgol_filter(p[start:end, j], w, LIMIT["smooth_order"], axis=0)
    q["interpolated_frac"] = float((good & ~observed).mean())
    q["smooth_window_frames"] = int(window)

    def reliable(ids, start, end):
        mask = good[start:end, ids]
        return bool(mask.size and mask.all())

    torso_ok = good[:, [5, 6, 11, 12]].all(axis=1)
    q["action_torso_valid_frac"] = float(torso_ok[action_start:action_end].mean())
    if q["action_torso_valid_frac"] < LIMIT["valid_fraction"]:
        unknown("torso", "Insufficient shoulder/hip support")
        return finish()
    shoulder = p[:, [5, 6]].mean(axis=1)
    hip = p[:, [11, 12]].mean(axis=1)
    scale_support = torso_ok.copy()
    if torso_ok.mean() < LIMIT["valid_fraction"]:
        scale_support[:action_start] = False
        scale_support[action_end:] = False
    scale = float(np.median(np.linalg.norm(shoulder[scale_support] - hip[scale_support], axis=1)))
    if scale < LIMIT["min_torso"]:
        unknown("torso", "Degenerate torso length")
        return finish()
    m["torso_px"] = scale
    # A constant clip-median scale preserves vertical jump and velocity signals.
    p /= scale
    shoulder /= scale
    hip /= scale
    peaks = []
    arm_fractions = []
    for s, e, w in ((5, 7, 9), (6, 8, 10)):
        mask = good[:, [s, e, w]].all(axis=1)
        arm_fractions.append(float(mask[action_start:action_end].mean()))
        mask[:action_start] = False
        mask[action_end:] = False
        height = np.where(mask, p[:, w, 1], np.inf)
        peaks.append((float(height.min()), s, e, w, height))
    q["arm_valid_frac"] = dict(zip(("left", "right"), arm_fractions))
    declared = (extras or {}).get("shooting_hand")
    if declared in ("left", "right"):
        # The caller/user states the shooting hand: no need to infer it from the wrist heights,
        # but that arm itself must still be observed.
        own = peaks[0 if declared == "left" else 1]
        if arm_fractions[0 if declared == "left" else 1] < LIMIT["valid_fraction"] or not np.isfinite(own[0]):
            unknown("shooting_arm", "Declared shooting arm is not observed")
            return finish()
        peaks = [own]
    else:
        peaks.sort(key=lambda x: x[0])
        if (min(arm_fractions) < LIMIT["valid_fraction"] or not np.isfinite(peaks[0][0])
                or peaks[1][0] - peaks[0][0] < LIMIT["arm_margin"]):
            unknown("shooting_arm", "Highest wrists are ambiguous or not observed")
            return finish()
    _, s, e, w, height = peaks[0]
    m["shooting_arm"] = "left" if s == 5 else "right"
    elbow = _angle(p[:, s], p[:, e], p[:, w])
    peak = int(np.argmin(height))
    # Select the greatest extension in the local highest-wrist plateau.
    radius = max(1, round(fps * LIMIT["follow_window"]))
    candidates = np.arange(max(0, peak - radius), min(len(p), peak + radius + 1))
    candidates = candidates[height[candidates] <= height[peak] + LIMIT["release_plateau"]]
    release = int(candidates[np.argmax(elbow[candidates])])
    start = max(action_start, release - round(fps * LIMIT["event_window"]))
    end = min(action_end, release + radius + 1)
    m.update(release_frame=release, event_start_frame=start)
    if (min(len(p), release + radius + 1) - max(0, release - round(fps * LIMIT["event_window"]))) / fps < LIMIT["min_duration"]:
        unknown("release", "Insufficient action duration around candidate release at clip edge")
        return finish()
    # Only the shooting arm and torso in the release neighbourhood are shared
    # prerequisites. Preparation and guide-hand gaps belong to their checks.
    required = [s, e, w, 5, 6, 11, 12]
    release_start = max(start, release - radius)
    if not reliable(required, release_start, end):
        missing = [j for j in required if not reliable([j], release_start, end)]
        m["shot_window_missing_frames"] = {str(j): (release_start + np.flatnonzero(~good[release_start:end, j])).tolist() for j in missing}
        unknown("shot_window", f"Missing joints or long occlusion around candidate release: COCO ids {missing}, frames [{release_start}, {end})")
        return finish()
    if release == 0 or release == len(p) - 1:
        unknown("release", "Candidate release at clip boundary")
        return finish()
    quality_ok = True
    segments = np.stack([np.linalg.norm(p[:, e] - p[:, s], axis=1),
                         np.linalg.norm(p[:, w] - p[:, e], axis=1)])
    arm_visible = bool(segments[:, release:end].min() >= LIMIT["min_segment"])

    if action == "E2" and reliable([0, s, e, w], start, release + 1):
        forehead = p[start:release + 1, 0].copy()
        forehead[:, 1] -= LIMIT["forehead_offset"]
        distance = np.linalg.norm(p[start:release + 1, w] - forehead, axis=1)
        setpoint = start + int(np.argmin(distance))
        m["set_frame"] = setpoint
        m["set_distance_torso"] = float(distance.min())
        if (distance.min() <= LIMIT["set_distance"] and setpoint < release
                and segments[:, setpoint].min() >= LIMIT["min_segment"]):
            low = p[setpoint, e, 1] - p[setpoint, s, 1]
            m["set_elbow_angle_deg"] = float(elbow[setpoint])
            check("elbow_height", "E2b", low, "elbow_below", low > LIMIT["elbow_below"], setpoint,
                  "(elbow_y - shoulder_y) / torso at wrist-near-forehead proxy")
        else:
            unknown("set_point", "No distinct supported wrist-near-forehead set point or arm foreshortened")
    elif action == "E2":
        unknown("set_point", "Forehead or shooting arm not observed throughout set-point search")

    if action == "E2" and arm_visible:
        angle = float(elbow[release:end].max())
        check("release_extension", "E2_extension", angle, "release_angle",
              angle < LIMIT["release_angle"], release,
              "Maximum projected elbow angle in final arm window; not wrist/finger action or true release")
    elif action == "E2":
        unknown("release_extension", "Foreshortened arm: projected extension unreliable")
    unknown("ball_release", "No ball track: true release, trajectory, spin and secure hold unobserved")
    unknown("wrist_flexion_ball", "COCO-17 has no hand/finger orientation: wrist flexion and finger roll unobserved")
    unknown("ball_set", "Ball centre/hand contact absent: chest/waist-to-head path, grip and 5cm forehead distance cannot be measured")
    if action == "E2":
        unknown("weight_transfer", "No foot-contact or force data: weight on front foot and ground push unknown")
        unknown("gaze", "COCO face points do not measure eye gaze or target fixation")
    else:
        unknown("foot_push", "No foot-contact/force events: simultaneous two-foot takeoff and force unknown")
        unknown("guide_hand", "No ball-hand contact: guide-hand departure relative to extension unknown")
        unknown("preparation_speed", "No defender, fake or readiness context: cannot assign a preparation time limit")
        unknown("balance", "2D pose cannot establish dynamic balance in flight without depth/force context")

    # Locate a chest-level preparation pose; never infer ball position from wrists.
    prepare = None
    if release > start and reliable([5, 6, 7, 8, 9, 10], start, release):
        chest = shoulder[start:release].copy()
        chest[:, 1] += LIMIT["chest_offset"]
        dist = np.linalg.norm(p[start:release, [9, 10]].mean(axis=1) - chest, axis=1)
        candidate = start + int(np.argmin(dist))
        if dist.min() <= LIMIT["prep_distance"]:
            prepare = candidate
    if action == "E3":
        # Minimum supported hip height before the arm event is a crouch candidate.
        prepare = (start + int(np.argmax(hip[start:release, 1]))
                   if release > start and reliable([5, 6, 11, 12], start, release) else None)
    m["preparation_frame"] = prepare
    if prepare is not None:
        width = float(abs(p[prepare, 5, 0] - p[prepare, 6, 0]))
        front = width >= LIMIT["frontal_width"]
        if front and reliable([15, 16], prepare, prepare + 1):
            ratio = float(abs(p[prepare, 15, 0] - p[prepare, 16, 0]) / width)
            deviation = abs(ratio - LIMIT["stance_equal_ratio"])
            check("stance_width", "E2a" if action == "E2" else "E3_preparation",
                  deviation, "stance_width_tolerance", deviation > LIMIT["stance_width_tolerance"],
                  prepare, "Projected ankle/shoulder width deviation from equal width; frontal-view proxy")
        else:
            unknown("stance_width", "Side/oblique view or missing ankles: lateral stance width unobservable")
        if action == "E2" and front:
            lengths = [np.linalg.norm(p[prepare, a] - p[prepare, b])
                       for a, b in ((5, 7), (7, 9), (6, 8), (8, 10))]
            if min(lengths) >= LIMIT["min_segment"]:
                flare = float(max(abs(p[prepare, 7, 0] - p[prepare, 5, 0]),
                                  abs(p[prepare, 8, 0] - p[prepare, 6, 0])))
                check("prep_elbows", "E2a", flare, "prep_elbow_offset",
                      flare > LIMIT["prep_elbow_offset"], prepare,
                      "Elbow-to-ipsilateral-shoulder lateral offset at chest preparation; ribs proxy")
            else:
                unknown("prep_elbows", "Projected arm segments too short at chest preparation")
        elif action == "E2":
            unknown("prep_elbows", "Rib-side lateral elbow position requires frontal view")
        if action == "E3":
            profile = width < LIMIT["profile_width"]
            ids = [11, 12, 13, 14, 15, 16]
            if profile and reliable(ids, prepare, prepare + 1):
                lengths = [np.linalg.norm(p[prepare, a] - p[prepare, b])
                           for a, b in ((11, 13), (13, 15), (12, 14), (14, 16))]
                if min(lengths) >= LIMIT["min_segment"]:
                    knee = float(np.mean([_angle(p[prepare, h], p[prepare, k], p[prepare, a])
                                          for h, k, a in ((11, 13, 15), (12, 14, 16))]))
                    check("prep_knees", "E3_preparation", knee, "prep_knee_max",
                          knee > LIMIT["prep_knee_max"], prepare,
                          "Projected knee angle before jump; larger means too straight, profile view only")
                else:
                    unknown("prep_knees", "Foreshortened thigh/shin at preparation")
            else:
                unknown("prep_knees", "Knee flexion in depth unobservable in frontal/oblique view or missing legs")
    if action == "E3":
        if arm_visible and reliable([0], release, end):
            above = float((p[release:end, 0, 1] - p[release:end, w, 1]).max())
            check("arm_raise", "E3_arm_raise", above, "overhead_margin",
                  above < LIMIT["overhead_margin"], release,
                  "Arm reaches head region; not ball height, release or a full-extension requirement")
        else:
            unknown("arm_raise", "Arm foreshortened or head missing")

    # Face direction is used only with a consistent, clearly projected profile.
    if action == "E2":
        if reliable([0, 3, 4, 5, 6, 15, 16], start, release + 1):
            face = p[start:release + 1, 0, 0] - p[start:release + 1, [3, 4], 0].mean(axis=1)
            direction = float(np.sign(np.median(face)))
            width = np.median(np.linalg.norm(p[start:release + 1, 5] - p[start:release + 1, 6], axis=1))
            q["stance_direction"] = dict(shoulder_width_torso=float(width),
                                         nose_offset_torso=float(np.median(face)),
                                         consistency=float(np.mean(np.sign(face) == direction)))
            profile = width < LIMIT["profile_width"] and abs(np.median(face)) > LIMIT["profile_nose_offset"]
            profile = profile and np.mean(np.sign(face) == direction) >= LIMIT["direction_consistency"]
            if profile:
                a, b = (15, 16) if s == 5 else (16, 15)
                lead = float(direction * (p[start, a, 0] - p[start, b, 0]))
                if abs(lead) <= LIMIT["leading_foot"]:
                    unknown("stance", "Feet overlap in projection; leading foot indeterminate")
                else:
                    m["shooting_foot_lead_facing_torso"] = lead
                    unknown("stance", "Profile face direction estimated, but basket direction absent: cannot establish shooting-side foot toward target")
            else:
                unknown("stance", f"No reliable profile direction: shoulder width {width:.3f} torso "
                        f"(requires <{LIMIT['profile_width']}), nose offset {abs(np.median(face)):.3f} torso "
                        f"(requires >{LIMIT['profile_nose_offset']}), consistency "
                        f"{np.mean(np.sign(face) == direction):.3f} (requires >={LIMIT['direction_consistency']}); basket absent")
        else:
            unknown("stance", "Missing face/ankles")

    # Peak extension speeds: knee angle -> hip angle -> elbow angle -> wrist ascent.
    leg_ids = [11, 12, 13, 14, 15, 16]
    chain_segments = [(5, 11), (6, 12), (11, 13), (12, 14), (13, 15), (14, 16), (s, e), (e, w)]
    support_issues = []
    missing = [j for j in leg_ids if not reliable([j], start, release + 1)]
    if missing:
        support_issues.append(f"Missing/low-confidence leg joints (COCO ids): {missing}")
    if not reliable([s, e, w, 5, 6], start, release + 1):
        support_issues.append("Missing/low-confidence shooting arm or shoulders during chain preparation")
    for a, b in chain_segments:
        if not reliable([a, b], start, release + 1):
            continue
        lengths = np.linalg.norm(p[start:release + 1, a] - p[start:release + 1, b], axis=1)
        i = int(np.argmin(lengths))
        if lengths[i] < LIMIT["min_segment"]:
            support_issues.append(f"Projected segment {a}-{b} too short: {lengths[i]:.5f} torso "
                                  f"at frame {start + i} < {LIMIT['min_segment']} "
                                  "(foreshortening/pose ambiguity, not missing joints)")
    if action == "E2" and not support_issues:
        knees = np.mean([_angle(p[:, h], p[:, k], p[:, a]) for h, k, a in ((11, 13, 15), (12, 14, 16))], axis=0)
        hips = np.mean([_angle(p[:, sh], p[:, h], p[:, k]) for sh, h, k in ((5, 11, 13), (6, 12, 14))], axis=0)
        signals = [knees, hips, elbow, -p[:, w, 1]]
        peak_frames, peak_speeds = [], []
        motion_issues = []
        for idx, signal in enumerate(signals):
            local = signal[start:release + 1]
            speed = np.gradient(local) * fps
            i = int(np.argmax(speed))
            peak_frames.append(start + i)
            peak_speeds.append(float(speed[i]))
            minimum = LIMIT["extension_speed"] if idx < 3 else LIMIT["translation_speed"]
            label = ("knee", "hip", "elbow", "wrist")[idx]
            if speed[i] < minimum:
                motion_issues.append(f"{label} peak speed {speed[i]:.3f} < {minimum}")
            if not 0 < i < len(local) - 1:
                motion_issues.append(f"{label} peak at analysis-window boundary frame {start + i}")
            if idx < 3:
                if np.ptp(local) < LIMIT["angle_excursion"]:
                    motion_issues.append(f"{label} angle excursion {np.ptp(local):.3f} < {LIMIT['angle_excursion']}")
                if np.abs(speed).max() > LIMIT["max_angular_speed"]:
                    motion_issues.append(f"{label} angular speed exceeds {LIMIT['max_angular_speed']} deg/s")
        m.update(chain_peak_frames=peak_frames, chain_peak_speeds=peak_speeds)
        if not motion_issues:
            lags = np.diff(peak_frames) / fps
            m["chain_lags_s"] = lags.tolist()
            early = (peak_frames[0] - peak_frames[2]) / fps
            check("early_forearm", "E2b", early, "early_extension", early > LIMIT["early_extension"], peak_frames[2],
                  "knee peak time minus elbow-extension peak time (positive means elbow early)")
            for i, lag in enumerate(lags):
                limit = "chain_reversal" if lag < 0 else "chain_lag"
                check(f"chain_{i}", "E2d", lag, limit, abs(lag) > LIMIT[limit], peak_frames[i + 1],
                      "Successive knee→hip→elbow→wrist peak lag in seconds; angular then linear speeds")
            q["checks"]["kinetic_chain"] = dict(status="fail" if any(
                q["checks"][rule]["status"] == "fail" for rule in
                ("early_forearm", "chain_0", "chain_1", "chain_2")) else "pass")
        else:
            unknown("kinetic_chain", "; ".join(motion_issues))
    else:
        unknown("kinetic_chain", "; ".join(support_issues) if action == "E2" else
                "Textbook E3 specifies simultaneous jump/arm motion, not rigid knee-hip-elbow peak ordering; force/ball timing unavailable")

    if action == "E3":
        unknown("drift", "No calibrated facing/basket axis: image-x drift cannot distinguish forward lunge, lateral travel or permitted fadeaway (503)")
        unknown("apex_timing", "No ball track: true release relative to apex unknown; E3a is late only (496), never early")
        # Arm follow-through is too short to establish the descent of a jump.
        # Use the independently selected action interval for the body cycle.
        jump_end = action_end if scope.get("anchor_frame") is not None else end
        if not reliable([5, 6, 11, 12], start, jump_end):
            unknown("jump", "Torso gap across action rise/fall; hip apex unobservable")
            quality_ok = False
            return finish()
        apex = start + int(np.argmin(hip[start:jump_end, 1]))
        jump_start = start + int(np.argmax(hip[start:apex + 1, 1]))
        jump = float(min(hip[jump_start, 1], np.max(hip[apex:jump_end, 1])) - hip[apex, 1])
        m.update(hip_apex_frame=apex, jump_start_frame=jump_start, jump_height_torso=jump)
        if start < apex < jump_end - 1 and jump >= LIMIT["jump_height"]:
            lag = (release - apex) / fps
            m["apex_lag_frames"] = release - apex
            m["wrist_event_apex_lag_s"] = lag
            m["wrist_event_after_apex_tolerance"] = bool(lag > LIMIT["apex_lag"])
            m["hip_dx_torso"] = float(hip[jump_end - 1, 0] - hip[jump_start, 0])
        else:
            quality_ok = False
            unknown("jump", "No supported rise and fall around hip apex in shot window")

    return finish()


SUPPORTED = {"E2": "Tại chỗ ném rổ một tay trên cao", "E3": "Nhảy ném rổ một tay trên cao"}
judge_e2_e3 = judge


# One-based physical LF lines; preserve standalone CRs inside source lines.
TEXTBOOK_LINES = {a: dict(lines) for a, lines in LINES.items()}
TEXTBOOK_LINES['E3'].update(CITATIONS['E3'])
for _i in range(2):
    TEXTBOOK_LINES["E2"][f"chain_{_i}"] = [455, 477]
