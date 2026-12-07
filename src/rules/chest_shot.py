"""E1: two-hand chest set shot. One action, upright fixed camera, COCO-17.

Pose criteria describe visible joint motion, never ball trajectory or finger
action. Source references use LF line numbers (the source has embedded CRs).
"""
from pathlib import Path

import numpy as np
from scipy.signal import savgol_filter
import yaml

from .judge import _angle
from .verdict import apply_verdict
from .borderline import near_threshold, reason as near_reason
from .event_checks import enrich


SUPPORTED = {"E1": "Tại chỗ ném rổ hai tay trước ngực"}
THRESHOLDS = yaml.safe_load(Path(__file__).with_name(
    "chest_shot_thresholds.yaml").read_text(encoding="utf-8"))
LIMIT = {key: item["value"] for key, item in THRESHOLDS.items()}
CORE_CHECKS = dict(stance_width="P", prep_knees="P", prep_elbows="P",
                   release_extension="P", arm_ascent="P", final_body="P",
                   ball_path="B", low_trajectory="B", ball_release="B",
                   distance_goal="B", wrist_fingers="H", gaze="H",
                   weight_transfer="R", foot_push="R", coordination="R", ball_ascent="B")
LINES = dict(stance_width=[434], prep_knees=[434], prep_elbows=[434],
             release_extension=[436], arm_ascent=[435, 436], final_body=[436],
             ball_path=[434, 435, 436], low_trajectory=[438],
             ball_release=[436], distance_goal=[447], wrist_fingers=[434, 436, 448, 449],
             gaze=[434], weight_transfer=[436], foot_push=[435], coordination=[443, 446], ball_ascent=[435,436])
UNKNOWN = dict(
    ball_path="No ball centre/track: chest hold and small upward arc cannot be inferred from wrists",
    low_trajectory="Tier B: low ball trajectory (E1a, line 438) needs ball flight and basket/camera calibration; arm ascent is not ball launch angle",
    ball_release="No ball-hand contact: true release, ball spin and flight unobserved",
    distance_goal="Tier B: E1c needs ball flight, basket position and shooting distance",
    wrist_fingers="Tier H: COCO-17 has no hand orientation, thumb/index/middle landmarks or ball contact; finger selection and rolling unknown",
    gaze="Tier H: face points cannot determine eye fixation on the target",
    weight_transfer="Tier R: no contact/force events to measure weight on the front foot; parallel stance is allowed at preparation",
    foot_push="Tier R: ground reaction force/foot contact absent; cannot measure ground push",
    coordination="Tier R: qualitative whole-body coordination (E1b) has no specified rigid peak sequence; force and ball event unavailable")


def judge_chest_shot(kp2d, conf, fps, action="E1", *, extras=None):
    p, c = np.asarray(kp2d, dtype=float), np.asarray(conf, dtype=float)
    if p.ndim != 3 or p.shape[1:] != (17, 2) or c.shape != p.shape[:2]:
        raise ValueError("Expected kp2d [T,17,2] and conf [T,17]")
    if not np.isfinite(fps) or fps <= 0:
        raise ValueError("fps must be finite and positive")
    fps = float(fps)
    good = np.isfinite(p).all(axis=2) & np.isfinite(c) & (c >= LIMIT["confidence"])
    out = dict(action=action, errors=[], metrics={}, quality=dict(
        valid_frac=float(good.mean()) if len(p) else 0.0, checks={}, release_is_proxy=True))
    q, m = out["quality"], out["metrics"]
    quality_ok = False

    def unknown(key, reason):
        q["checks"][key] = dict(status="unknown", reason=reason,
                                textbook_lines=LINES[key])

    if action in SUPPORTED:
        for key in CORE_CHECKS:
            unknown(key, UNKNOWN.get(key, "Required supported preparation/event or view unavailable"))

    def finish(reason=""):
        for key, item in q["checks"].items():
            if item.get("reason") == "Required supported preparation/event or view unavailable":
                item["reason"] = reason or "Projected prerequisite unavailable at the required phase"
        event_core, event_tiers = enrich(out, kp2d, conf, fps, extras, LINES,
                                        CORE_CHECKS if action in SUPPORTED else {})
        if extras is not None and 'foot_push' in q['checks']:
            q['checks']['foot_push']['reason'] = 'Heel/toe contacts supplied; force and front-foot loading remain unmeasured (435-436); no mandatory step-in'
        result = apply_verdict(out, event_core, check_tiers=event_tiers,
                               quality_ok=quality_ok, quality_reason=reason)
        for item in result["unchecked"]:
            item["textbook_lines"] = LINES[item["check"]]
        return result

    def check(key, value, threshold, bad, frame, detail):
        lines = LINES[key]
        near = near_threshold(value, threshold, THRESHOLDS[threshold]["value"]) if threshold in THRESHOLDS else None
        if near:
            q["checks"][key] = dict(status="unknown", reason=near_reason(near), value=float(value),
                                    frame=int(frame), textbook_lines=lines, near_threshold=near)
            return
        q["checks"][key] = dict(status="fail" if bad else "pass", value=float(value),
                                frame=int(frame), textbook_lines=lines)
        if bad:
            # Separate criterion IDs: do not label joint motion as ball-flight E1a/c.
            names = dict(stance_width="Hai chân chưa rộng bằng vai", prep_knees="Hai gối chưa khuỵu",
                         prep_elbows="Khuỷu tay chưa ép sát sườn", release_extension="Cẳng tay chưa duỗi",
                         arm_ascent="Tay chưa đưa chếch lên cao", final_body="Thân người chưa vươn thẳng")
            out["errors"].append(dict(code="E1_" + key, name_vi=names[key], frame=int(frame),
                value=float(value), threshold=THRESHOLDS[threshold].copy(), textbook_lines=lines,
                evidence=dict(rule=key, detail=detail, textbook_lines=lines)))

    if action not in SUPPORTED:
        return finish("Action not implemented")
    if len(p) < max(LIMIT["smooth_order"] + 2, int(np.ceil(fps * LIMIT["min_duration"]))):
        return finish("Clip too short to identify preparation and final arm event")
    p = p.copy()
    observed = good.copy()
    # Interpolate bounded short gaps only; smooth each supported run separately.
    for j in range(17):
        valid = np.flatnonzero(good[:, j])
        for left, right in zip(valid[:-1], valid[1:]):
            if 1 < right - left <= fps * LIMIT["max_gap"] + 1:
                for axis in range(2):
                    p[left:right + 1, j, axis] = np.linspace(p[left, j, axis], p[right, j, axis], right - left + 1)
                good[left:right + 1, j] = True
        window = max(LIMIT["smooth_order"] + 2, round(fps * LIMIT["smooth_window"]))
        window += 1 - window % 2
        edges = np.diff(np.r_[False, good[:, j], False].astype(int))
        for start, end in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
            w = min(window, end - start if (end - start) % 2 else end - start - 1)
            if w > LIMIT["smooth_order"]:
                p[start:end, j] = savgol_filter(p[start:end, j], w, LIMIT["smooth_order"], axis=0)
    q["interpolated_frac"] = float((good & ~observed).mean())

    def reliable(ids, start, end):
        mask = good[start:end, ids]
        return bool(mask.size and mask.all())

    torso_good = good[:, [5, 6, 11, 12]].all(axis=1)
    if torso_good.mean() < LIMIT["valid_fraction"]:
        return finish("Insufficient shoulder/hip support")
    shoulder = p[:, [5, 6]].mean(axis=1)
    hip = p[:, [11, 12]].mean(axis=1)
    scale = float(np.median(np.linalg.norm(shoulder[torso_good] - hip[torso_good], axis=1)))
    if scale < LIMIT["min_torso"]:
        return finish("Degenerate torso length")
    p /= scale
    shoulder /= scale
    hip /= scale
    m["torso_px"] = scale
    arms_good = good[:, [5, 6, 7, 8, 9, 10, 11, 12]].all(axis=1)
    if arms_good.mean() < LIMIT["valid_fraction"]:
        return finish("Both arms must be observed; cannot substitute one arm for two-hand technique")
    wrist = p[:, [9, 10]].mean(axis=1)
    height = np.where(arms_good, wrist[:, 1] - shoulder[:, 1], np.inf)
    event = int(np.argmin(height))
    start = max(0, event - round(fps * LIMIT["event_window"]))
    end = min(len(p), event + round(fps * LIMIT["follow_window"]) + 1)
    m.update(arm_event_frame=event, event_start_frame=start)
    if event in (0, len(p) - 1) or event <= start:
        return finish("Arm event at clip boundary; phase identification ambiguous")
    if not reliable([5, 6, 7, 8, 9, 10, 11, 12], start, end):
        return finish("Missing joints or long occlusion in preparation/final arm window")
    chest = shoulder[start:event].copy()
    chest[:, 1] += LIMIT["chest_offset"]
    distances = np.linalg.norm(wrist[start:event] - chest, axis=1)
    prep = start + int(np.argmin(distances))
    if distances.min() > LIMIT["prep_distance"]:
        return finish("No supported chest-level arm preparation; ball position remains unknown")
    if height[prep] - height[event] < LIMIT["event_excursion_min"]:
        return finish("Insufficient arm excursion to identify one chest-shot action")
    m["preparation_frame"] = prep
    quality_ok = True
    width = float(abs(p[prep, 5, 0] - p[prep, 6, 0]))
    frontal = width >= LIMIT["frontal_width"]
    profile = width < LIMIT["profile_width"]
    if frontal and reliable([15, 16], prep, prep + 1):
        ratio = float(abs(p[prep, 15, 0] - p[prep, 16, 0]) / width)
        deviation = abs(ratio - LIMIT["stance_equal_ratio"])
        check("stance_width", deviation, "stance_width_tolerance", deviation > LIMIT["stance_width_tolerance"],
              prep, "Projected ankle/shoulder width; parallel and staggered preparation both allowed")
    else:
        unknown("stance_width", "Need frontal view and ankles: sagittal foot spacing is not lateral stance width")
    pairs = ((5, 7), (7, 9), (6, 8), (8, 10))
    prep_visible = min(np.linalg.norm(p[prep, a] - p[prep, b]) for a, b in pairs) >= LIMIT["min_segment"]
    if frontal and prep_visible:
        flare = float(max(abs(p[prep, 7, 0] - p[prep, 5, 0]), abs(p[prep, 8, 0] - p[prep, 6, 0])))
        check("prep_elbows", flare, "prep_elbow_offset", flare > LIMIT["prep_elbow_offset"], prep,
              "Elbow lateral offset from same-side shoulder at chest preparation; ribs proxy")
    else:
        unknown("prep_elbows", "Need frontal view and nonforeshortened arms to assess rib-side elbow tuck")
    final_visible = all(np.linalg.norm(p[event:end, a] - p[event:end, b], axis=1).min() >= LIMIT["min_segment"]
                        for a, b in pairs)
    if final_visible:
        angles = [_angle(p[event:end, s], p[event:end, e], p[event:end, w])
                  for s, e, w in ((5, 7, 9), (6, 8, 10))]
        angle = float(min(x.max() for x in angles))
        check("release_extension", angle, "release_angle", angle < LIMIT["release_angle"], event,
              "Minimum of the two maximum projected elbow extensions; not true ball release or finger action")
        ascent = float(min(p[prep, w, 1] - shoulder[prep, 1] -
                           (p[event, w, 1] - shoulder[event, 1]) for w in (9, 10)))
        check("arm_ascent", ascent, "arm_ascent_min", ascent < LIMIT["arm_ascent_min"], event,
              "Both wrists move upward relative to shoulders; does not estimate ball trajectory or launch angle")
    else:
        unknown("release_extension", "Final arm segments foreshortened")
        unknown("arm_ascent", "Final arm segments foreshortened")
    legs = ((11, 13), (13, 15), (12, 14), (14, 16))
    if profile and reliable([11, 12, 13, 14, 15, 16], prep, prep + 1):
        if min(np.linalg.norm(p[prep, a] - p[prep, b]) for a, b in legs) >= LIMIT["min_segment"]:
            knee = float(np.mean([_angle(p[prep, h], p[prep, k], p[prep, a])
                                  for h, k, a in ((11, 13, 15), (12, 14, 16))]))
            check("prep_knees", knee, "prep_knee_max", knee > LIMIT["prep_knee_max"], prep,
                  "Sagittal projected knee angle: flag too straight, never excessive flexion")
        else:
            unknown("prep_knees", "Projected thigh/shin too short at preparation: knee flexion unreliable")
    else:
        unknown("prep_knees", "Need sagittal view and visible legs; frontal extension cannot disprove flexion in depth")
    if profile and reliable([5, 6, 11, 12, 13, 14], event, end):
        segments = ((5, 11), (6, 12), (11, 13), (12, 14))
        if all(np.linalg.norm(p[event:end, a] - p[event:end, b], axis=1).min() >= LIMIT["min_segment"]
               for a, b in segments):
            angles = [_angle(p[event:end, s], p[event:end, h], p[event:end, k])
                      for s, h, k in ((5, 11, 13), (6, 12, 14))]
            angle = float(min(x.max() for x in angles))
            check("final_body", angle, "body_angle_min", angle < LIMIT["body_angle_min"], event,
                  "Sagittal trunk-thigh alignment at completion; not centre-of-pressure or weight transfer")
        else:
            unknown("final_body", "Projected torso/thigh segments too short in final arm window")
    else:
        unknown("final_body", "Need sagittal view and visible trunk/thighs to assess body extension")
    return finish()


judge = judge_chest_shot


# One-based physical LF lines; preserve standalone CRs inside source lines.
TEXTBOOK_LINES = {"E1": LINES}
