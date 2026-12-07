"""Textbook-traceable, conservative COCO-17 passing/catching checks.

Physical (one-based) source-file lines are used, not the audit's stale numbering.
No ball contact, release, wrist rotation, force or axial rotation is inferred.
"""
from pathlib import Path

import numpy as np
from scipy.signal import savgol_filter
import yaml

from .verdict import apply_verdict
from .borderline import near_threshold, reason as near_reason
from .event_checks import enrich


THRESHOLDS = yaml.safe_load(Path(__file__).with_name("passing_thresholds.yaml").read_text(encoding="utf-8"))
LIMIT = {key: item["value"] for key, item in THRESHOLDS.items()}
CHECK_NAMES = {
    "stance_width": "Kho?ng c?ch hai ch?n kh?ng ??ng t? th? chu?n b?",
    "knees_flexed": "G?i qu? th?ng ? t? th? chu?n b?",
    "elbows_tucked": "Khu?u tay kh?ng kh?p s?t n?ch",
    "arm_extension": "C?nh tay ch?a du?i ? pha v??n tay",
}
BALL_REASON = "needs ball detector (phase 2)"
HAND_REASON = "COCO-17 has wrists but no hand orientation, fingers, grip or force observations"
SUPPORTED = {
    "B1": "B?t b?ng hai tay", "B2": "B?t b?ng m?t tay",
    "C1": "Chuy?n b?ng hai tay tr??c ng?c", "C3": "Chuy?n b?ng hai tay tr?n ??u",
    "C5": "Chuy?n b?ng m?t tay tr?n vai", "C6": "Chuy?n b?ng m?t tay d??i th?p",
    "C7": "Chuy?n b?ng m?t tay b?n m?nh",
}


def _spec(lines, tier="P", reason="", code=None):
    return dict(textbook_lines=list(lines), tier=tier, reason=reason, code=code)


def _unknown(lines, tier, reason, code=None):
    return _spec(lines, tier, reason, code)


# Fixed denominators include unavailable checks. No silent dropping on early exits.
SPECS = {}
for action, line in (("B1", 177), ("B2", 194), ("C1", 226), ("C6", 302), ("C7", 320)):
    SPECS[action] = {
        "stance_width": _spec([line]), "knees_flexed": _spec([line]),
        "stance_depth": _unknown([line], "R", "Fore-aft foot placement needs calibrated target direction/depth"),
    }
SPECS["B1"].update({
    "hand_shape": _unknown([178, 184], "H", HAND_REASON, "B1a"),
    "reach_toward_ball": _unknown([178, 189], "B", BALL_REASON),
    "give_and_pull": _unknown([179, 189], "B", "Need ball-contact timing to identify yielding and subsequent chest recovery"),
    "ball_retention": _unknown([186], "B", BALL_REASON, "B1b"),
    "face_ball": _unknown([177], "B", BALL_REASON),
})
SPECS["B2"].update({
    "reach_toward_ball": _unknown([195, 202], "B", BALL_REASON),
    "hand_relaxed": _unknown([195], "H", HAND_REASON),
    "give_and_pull": _unknown([195, 203, 204], "B", "Need ball-contact timing and hand landmarks for yielding and pull to chest"),
    "support_rotation": _unknown([195], "R", "Small axial turn toward catching hand needs 3D and identified ball hand"),
    "two_hand_secure": _unknown([196], "B", "Need ball and finger contacts to verify two-hand security"),
    "ball_drop_on_catch": _unknown([200], "B", BALL_REASON, "B2a"),
    "ball_drop_on_pull": _unknown([202], "B", BALL_REASON, "B2b"),
    "face_ball": _unknown([194], "B", BALL_REASON),
})
SPECS["C1"].update({
    "arm_extension": _spec([228]),
    "preparation_ball": _unknown([227], "B", "Ball must be at upper abdomen; wrist proximity alone does not establish this"),
    "wrist_use_hold": _unknown([227, 228, 230], "H", HAND_REASON, "C1a"),
    "coordination": _unknown([228, 233, 233, 234], "R", "Pose speed peaks do not measure transfer of force or ball-release timing", "C1b"),
    "rear_foot_push": _unknown([228], "R", "Foot contact and push-off force are unavailable; a forward step is not required"),
    "forward_transfer": _unknown([228], "R", "Target direction, body weight and release timing are unavailable"),
    "gaze_target": _unknown([226], "R", "COCO face points do not measure gaze; intended target unavailable"),
    "relaxed_preparation": _unknown([227], "R", "Muscular relaxation cannot be established from static arm position"),
    "arm_arc": _unknown([228], "B", "Ball trajectory and release needed to locate the small preparatory arc"),
})
SPECS["C3"] = {
    "elbows_tucked": _spec([268]),
    "arm_extension": _spec([269]),
    "overhead_ball": _unknown([268], "B", "Need ball centre and calibrated centimetres: ball is about 5 cm from forehead, not above nose"),
    "upright_preparation": _unknown([268], "R", "Uncalibrated camera roll/tilt prevents absolute upright judgment"),
    "forward_lean": _unknown([269, 275], "R", "Need known target direction and release phase; wrist travel does not establish either"),
    "wrist_fingers": _unknown([269, 274], "H", HAND_REASON),
    "distance": _unknown([272], "B", "Ball range and receiver position unavailable", "C3a"),
    "coordination": _unknown([274, 275], "R", "Need release timing and movement context; no arbitrary knee-trunk peak order", "C3b"),
    "stance_depth": _unknown([268], "R", "Parallel or fore-aft stance allowed; target plane unavailable"),
}
SPECS["C5"] = {
    "arm_extension": _spec([288]),
    "preparation_ball": _unknown([287, 288], "B", "Ball starts at chest then rises to shoulder; wrists cannot identify ball position"),
    "rotation_toward_target": _unknown([288, 294, 297], "R", "Axial rotation toward target is REQUIRED; need 3D and target direction"),
    "awkward_twist": _unknown([295, 295, 296, 297], "R", "Text says stiff/awkward twisting prevents the pass; axial angle alone cannot establish dysfunction", "C5b"),
    "coordination": _unknown([288, 293, 293], "R", "Need release/force observations; pose speed peaks do not establish force transfer", "C5a"),
    "wrist_fingers": _unknown([288], "H", HAND_REASON),
    "forward_transfer": _unknown([288], "R", "Need target direction, release phase and weight transfer"),
    "winding_motion": _unknown([288], "R", "Backward lean then elbow from back to front needs target depth and release phase"),
    "stance": _unknown([287], "R", "Width explicitly varies with distance; no fixed width or mandatory step"),
}
SPECS["C6"].update({
    "arm_extension": _spec([303, 313]),
    "low_weight": _unknown([302], "R", "Body centre of gravity and supported weight cannot be inferred from image hip height"),
    "preparation_ball": _unknown([302], "B", "Ball starts at chest, not below shoulder"),
    "backswing": _unknown([303], "B", "Need ball hand and depth to distinguish backward travel along trunk"),
    "wrist_support": _unknown([309, 312, 313], "H", HAND_REASON, "C6a"),
    "awkward_twist": _unknown([303, 312, 315], "R", "Some trunk turning is allowed; stiffness cannot be inferred from rotation magnitude", "C6b"),
    "opposite_foot_forward": _unknown([314], "R", "Need ball-holding hand and calibrated fore-aft foot depth"),
})
# C6 has no shoulder-width prescription. The common preparation only says front/back.
del SPECS["C6"]["stance_width"]
SPECS["C7"].update({
    "arm_extension": _spec([321, 331]),
    "low_weight": _unknown([320], "R", "Body centre of gravity and supported weight cannot be inferred from image hip height"),
    "wrist_finger_release": _unknown([321], "H", HAND_REASON),
    "preparation_ball": _unknown([320], "B", "Ball starts at chest; low wrist preparation is not prescribed"),
    "horizontal_swing": _unknown([321], "R", "Parallel to court surface requires camera/ground calibration, not constant image y"),
    "backswing_rotation": _unknown([321, 331], "R", "Need ball hand, axial rotation and target direction", "C7a"),
    "force_order": _unknown([331, 331, 332], "H", "Wrist snap timing requires hand landmarks and ball release", "C7b"),
    "accuracy": _unknown([332, 332], "B", "Need ball and intended receiver", "C7c"),
    "concealment": _unknown([322, 332, 332], "R", "Need defender viewpoint, fake and intended target", "C7d"),
})
CORE_CHECKS = {a: tuple(spec) for a, spec in SPECS.items()}


def _angle(a, b, c):
    u, v = a - b, c - b
    norm = np.linalg.norm(u, axis=-1) * np.linalg.norm(v, axis=-1)
    return np.degrees(np.arccos(np.clip(np.sum(u * v, axis=-1) / np.maximum(norm, np.finfo(float).eps), -1, 1)))


def _judge(kp2d, conf, fps, action, specs, thresholds, extras=None):
    limits = {key: item["value"] for key, item in thresholds.items()}
    p, c = np.asarray(kp2d, dtype=float), np.asarray(conf, dtype=float)
    if p.ndim != 3 or p.shape[1:] != (17, 2) or c.shape != p.shape[:2]:
        raise ValueError("Expected kp2d [T,17,2] and conf [T,17]")
    if not np.isscalar(fps) or not np.isfinite(fps) or fps <= 0:
        raise ValueError("fps must be finite and positive")
    good = np.isfinite(p).all(axis=2) & np.isfinite(c) & (c >= limits["confidence"])
    spec = specs.get(action, {})
    out = dict(action=action, verdict="KHONG_DU_DU_LIEU", errors=[], metrics={},
               quality=dict(valid_frac=float(good.mean()) if good.size else 0.0,
                            checks={}, validation="synthetic only; no real passing clip"))
    checks = out["quality"]["checks"]
    for key, entry in spec.items():
        checks[key] = dict(status="unknown", reason=entry["reason"] or "Supported pose/event unavailable",
                           textbook_lines=entry["textbook_lines"], tier=entry["tier"])
        if entry["code"]:
            checks[key]["code"] = entry["code"]
    quality_ok, reason = False, "Unsupported action"

    def finish():
        if not quality_ok:
            for item in checks.values():
                if item["tier"] == "P" and item["status"] == "unknown":
                    item["reason"] = reason
        event_core, event_tiers = enrich(out, kp2d, conf, fps, extras,
                                        {k: v['textbook_lines'] for k,v in spec.items()},
                                        {k: v['tier'] for k,v in spec.items()})
        if extras is not None and 'rear_foot_push' in checks:
            checks['rear_foot_push']['reason'] = 'Heel/toe contact diagnostics available when reliable; push-off force remains unmeasured (228); no mandatory step-in'
        result = apply_verdict(out, event_core, check_tiers=event_tiers,
                               quality_ok=quality_ok, quality_reason=reason)
        for item in result["unchecked"]:
            item["textbook_lines"] = checks[item["check"]]["textbook_lines"]
        return result

    def unknown(key, why):
        checks[key].update(status="unknown", reason=why)

    def check(key, value, limit, bad, frame, detail):
        entry = spec[key]
        near = near_threshold(value, limit, thresholds[limit]["value"]) if limit in thresholds else None
        if near:
            checks[key] = dict(status="unknown", reason=near_reason(near), value=float(value), frame=int(frame),
                               textbook_lines=entry["textbook_lines"], tier=entry["tier"], near_threshold=near)
            return
        item = dict(status="fail" if bad else "pass", value=float(value), frame=int(frame),
                    threshold=thresholds[limit].copy(), textbook_lines=entry["textbook_lines"],
                    detail=detail, tier=entry["tier"])
        checks[key] = item
        if bad:
            code = entry["code"] or action + "_" + key + "_proxy"
            out["errors"].append(dict(code=code, name_vi=CHECK_NAMES[key], frame=int(frame), value=float(value),
                threshold=item["threshold"].copy(), textbook_lines=entry["textbook_lines"],
                evidence=dict(rule=key, detail=detail, textbook_lines=entry["textbook_lines"])))

    if not spec:
        return finish()
    if len(p) < max(limits["min_frames"], int(np.ceil(fps * limits["min_duration"]))):
        reason = "Clip too short for supported preparation and motion"
        return finish()
    if not good[:, [5, 6, 11, 12]].all():
        reason = "Missing/low-confidence torso joints; no interpolation across gaps"
        return finish()
    torso = np.linalg.norm(p[:, [5, 6]].mean(axis=1) - p[:, [11, 12]].mean(axis=1), axis=1)
    if torso.min() < limits["min_torso"]:
        reason = "Degenerate torso length"
        return finish()
    scale = float(np.median(torso))
    out["metrics"]["torso_px"] = scale
    p = p.copy() / scale
    window = max(limits["smooth_min_frames"], round(fps * limits["smooth_window"]) | 1)
    for joint in range(17):
        edges = np.diff(np.r_[False, good[:, joint], False].astype(int))
        for start, stop in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
            w = min(window, (stop - start - 1) | 1)
            if w > limits["smooth_polyorder"]:
                p[start:stop, joint] = savgol_filter(p[start:stop, joint], w, limits["smooth_polyorder"], axis=0)
    hold = max(1, round(fps * limits["hold_window"]))
    shoulder = p[:, [5, 6]].mean(axis=1)
    hip = p[:, [11, 12]].mean(axis=1)
    quality_ok, reason = True, ""

    def visible(ids, stop=None):
        return bool(good[:stop, ids].all())

    def segments(pairs):
        lengths = [np.linalg.norm(p[:, b] - p[:, a], axis=1) for a, b in pairs]
        return all(v.min() >= limits["min_segment"] and v.max() / v.min() <= limits["segment_ratio"] for v in lengths)

    if "stance_width" in spec:
        if not visible([15, 16], hold):
            unknown("stance_width", "Preparation ankles missing or low confidence")
        elif np.median(np.linalg.norm(p[:hold, 6] - p[:hold, 5], axis=1)) < limits["frontal_width"]:
            unknown("stance_width", "Shoulders foreshortened; stance-to-shoulder width ratio unreliable")
        else:
            # Horizontal distances intentionally exclude fore-aft/depth stance.
            sw = np.abs(p[:hold, 6, 0] - p[:hold, 5, 0])
            if sw.min() < limits["frontal_width"]:
                unknown("stance_width", "Shoulder line tilted/foreshortened; horizontal width unreliable")
            else:
                width = float(np.median(np.abs(p[:hold, 16, 0] - p[:hold, 15, 0]) / sw))
                wide = action == "C4"
                lo = "wide_stance_min" if wide else "stance_min"
                hi = "wide_stance_max" if wide else "stance_max"
                key = lo if wide or width < limits[lo] else hi
                bad = width < limits[lo] or (not wide and width > limits[hi])
                check("stance_width", width, key, bad, 0,
                      "Projected ankle/shoulder width; upright frontal image-plane assumption; " +
                      ("wider than shoulders" if wide else "approximately shoulder width"))
    if "knees_flexed" in spec:
        ids = [11, 12, 13, 14, 15, 16]
        pairs = ((11, 13), (13, 15), (12, 14), (14, 16))
        if not visible(ids) or not segments(pairs):
            unknown("knees_flexed", "Missing/short or changing projected leg segments: knee angle unreliable")
        elif np.median(np.linalg.norm(p[:, 6] - p[:, 5], axis=1)) >= limits["profile_width"]:
            unknown("knees_flexed", "Frontal/oblique view: sagittal knee flexion can project as a straight leg; need profile")
        else:
            angles = np.stack([_angle(p[:hold, h], p[:hold, k], p[:hold, a]) for h, k, a in ((11, 13, 15), (12, 14, 16))])
            angle = float(np.median(angles, axis=1).max())
            check("knees_flexed", angle, "knee_max", angle > limits["knee_max"], 0,
                  "Larger preparation knee angle: flag too straight, not too flexed; image-plane proxy")

    arms = ((5, 7, 9), (6, 8, 10))
    selected = arms
    if action in ("C5", "C6", "C7", "C8"):
        if visible([5, 6, 7, 8, 9, 10]):
            radii = [np.linalg.norm(p[:, w] - shoulder, axis=1) for _, _, w in arms]
            excursions = [float(np.ptp(v)) for v in radii]
            if abs(excursions[0] - excursions[1]) >= limits["arm_margin"]:
                selected = (arms[int(np.argmax(excursions))],)
            else:
                selected = ()
        else:
            selected = ()
    if "elbows_tucked" in spec:
        if not visible([5, 6, 7, 8]) or not segments(((5, 7), (6, 8))):
            unknown("elbows_tucked", "Missing or foreshortened upper arms")
        elif np.median(np.linalg.norm(p[:hold, 6] - p[:hold, 5], axis=1)) < limits["frontal_width"]:
            unknown("elbows_tucked", "Needs frontal view to observe elbows held near armpits")
        else:
            offset = float(max(np.median(np.abs(p[:hold, e, 0] - p[:hold, s, 0])) for s, e, _ in arms))
            check("elbows_tucked", offset, "elbow_tuck_max", offset > limits["elbow_tuck_max"], 0,
                  "Projected lateral upper-arm offset, not ball-to-forehead distance")
    if "arm_extension" in spec:
        ids = [i for arm in selected for i in arm]
        pairs = [(a, b) for s, e, w in selected for a, b in ((s, e), (e, w))]
        if not selected or not visible(ids) or not segments(pairs):
            unknown("arm_extension", "Ambiguous active arm, missing confidence or foreshortened/changing arm segments")
        else:
            radii = np.stack([np.linalg.norm(p[:, w] - p[:, s], axis=1) for s, _, w in selected])
            reach = radii.mean(axis=0)
            event = int(np.argmax(reach))
            out["metrics"]["extension_proxy_frame"] = event
            if np.ptp(reach) < limits["motion"] or not hold <= event < len(p) - hold:
                unknown("arm_extension", "No interior extension event; static, truncated or motion mainly in depth")
            else:
                angle = float(min(np.median(_angle(p[event:event+hold, s], p[event:event+hold, e], p[event:event+hold, w])) for s, e, w in selected))
                check("arm_extension", angle, "extension", angle < limits["extension"], event,
                      "Worst active arm near maximal projected reach; release unobserved, image-plane proxy")
    return finish()


def judge_passing(kp2d, conf, fps, action, *, extras=None):
    return _judge(kp2d, conf, fps, action, SPECS, THRESHOLDS, extras=extras)


judge = judge_passing


# One-based physical LF lines; preserve standalone CRs inside source lines.
TEXTBOOK_LINES = {a: {k: list(v["textbook_lines"]) for k, v in specs.items()} for a, specs in SPECS.items()}
