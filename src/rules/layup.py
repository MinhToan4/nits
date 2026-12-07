"""Conservative E4–E9/F1–F2 proxies, COCO-17, fixed upright camera.

One action per clip. Ball events and ground contacts are optional external
evidence; they are never invented from wrist height or ankle minima.
See docs/05_layup.md for the event contract and limitations.
"""
from pathlib import Path

from scipy.signal import savgol_filter

import numpy as np
import yaml

from .verdict import apply_verdict
from .borderline import near_threshold, reason as near_reason
from .event_checks import enrich
from src.action_window import action_windowed

from .judge import _angle


THRESHOLDS = yaml.safe_load(Path(__file__).with_name("layup_thresholds.yaml").read_text(encoding="utf-8"))
LIMIT = {key: item["value"] for key, item in THRESHOLDS.items()}
LAYUPS = ("E4", "E5", "E6", "E7", "E8")
COMMON = ("step_count", "gather_airborne", "step_length", "step_low", "takeoff_foot",
          "knee_drive", "apex_timing", "hang_time", "lean", "landing", "catch_support")
CORE_CHECKS = {action: COMMON for action in LAYUPS}
CORE_CHECKS["E5"] = COMMON + ("release_extension",)
CORE_CHECKS["E6"] = tuple(rule for rule in COMMON if rule != "catch_support") + ("release_extension",)
CORE_CHECKS["E4"] += ("thigh_lowering", "elbow_raise", "ball_path")
for _a in ("E4", "E5", "E6"):
    CORE_CHECKS[_a] += ("arm_raise",)
CORE_CHECKS["E7"] += ("hook_arm",)
CORE_CHECKS["E8"] += ("hook_arm",)
CORE_CHECKS.update(E9=("takeoff_foot", "knee_drive", "hook_arm", "apex_timing", "thigh_lowering"),
                   F1=("drive_step", "pivot_release"), F2=("drive_step", "pivot_release"))
NAMES = {
    "E5_timing": "Ra bóng lệch đỉnh vươn người (tiêu chí kỹ thuật)",
    "E4a": "Sai bước/chân giậm (proxy)", "E4b": "Vội, nghiêng thân hoặc ra tay lệch đỉnh (proxy)",
    "E4c": "Tay kia không đỡ khi bắt (proxy, không kết luận mất bóng)",
    "E5a": "Sai bước/chân giậm (proxy)", "E5b": "Bắt bóng thiếu tay đỡ (proxy)",
    "E5c": "Tay chưa duỗi (proxy)", "E6a": "Sai bước/chân giậm (proxy)",
    "E6b": "Vội (proxy)", "E6c": "Hai tay chưa duỗi (proxy)",
    "E7a": "Vội (proxy)", "E7c": "Phối hợp bước/tay chân sai (proxy)",
    "E8a": "Vội (proxy)", "E8c": "Phối hợp bước/tay chân sai (proxy)",
    "E9a": "Tay chân không nhịp/đường tay móc sai (proxy)",
    "F1b": "Chân trụ nhấc trước khi bóng rời (proxy)",
    "F2b": "Chân trụ nhấc trước khi bóng rời (proxy)",
}


def _check_frame(frame, offset=0):
    """Frame index a check was measured at (None when the rule has no single frame)."""
    try:
        f = float(frame)
    except (TypeError, ValueError):
        return None
    return int(offset + f) if f == f else None


@action_windowed
def judge(kp2d, conf, fps, action, *, events=None, extras=None, _action_window=None):
    """Return JSON evidence. Invalid shapes/events raise ValueError.

    events: gather_frame, release_frame, shooting_hand ('left'/'right'),
    foot_contacts [T,2] (left/right, 0/1/NaN), foot_contacts_reliable=True,
    pivot_foot, drive_start_frame, drive_step_frame, drive_direction (-1/1).
    External event frames must be independently established, not pose guesses.
    """
    p, c = np.asarray(kp2d, dtype=float), np.asarray(conf, dtype=float)
    if p.ndim != 3 or p.shape[1:] != (17, 2) or c.shape != p.shape[:2]:
        raise ValueError("Expected kp2d [T,17,2] and conf [T,17]")
    if not np.isfinite(fps) or fps <= 0:
        raise ValueError("fps must be finite and positive")
    fps = float(fps)
    ev = {} if events is None else dict(events)
    n = len(p)
    scope = _action_window or dict(start_frame=0, end_frame=n)
    action_start, action_end = scope["start_frame"], scope["end_frame"]
    for key in ("gather_frame", "release_frame", "drive_start_frame", "drive_step_frame"):
        value = ev.get(key)
        if value is not None and (isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or not 0 <= value < n):
            raise ValueError(f"{key} must be an integer frame within the clip")
    for key in ("shooting_hand", "pivot_foot", "approach_side"):
        if ev.get(key) is not None and ev[key] not in ("left", "right"):
            raise ValueError(f"{key} must be left or right")
    if ev.get("approach_direction") is not None and ev["approach_direction"] not in (-1, 1):
        raise ValueError("approach_direction must be -1 or 1")
    if ev.get("drive_direction") is not None and ev["drive_direction"] not in (-1, 1):
        raise ValueError("drive_direction must be -1 or 1 in the image plane")
    if ev.get("gather_frame") is not None and ev.get("release_frame") is not None and ev["gather_frame"] >= ev["release_frame"]:
        raise ValueError("gather_frame must precede release_frame")
    contacts = None
    if ev.get("foot_contacts") is not None:
        contacts = np.asarray(ev["foot_contacts"], dtype=float)
        if contacts.shape != (n, 2) or not np.all(np.isnan(contacts) | (contacts == 0) | (contacts == 1)):
            raise ValueError("foot_contacts must be [T,2] with 0, 1 or NaN")
    good = np.isfinite(p).all(axis=2) & np.isfinite(c) & (c >= LIMIT["confidence"])
    out = dict(action=action, verdict="KHONG_DU_DU_LIEU", errors=[], metrics={},
               quality=dict(valid_frac=float(good.mean()) if n else 0.0, checks={}, unknown=[],
                            release_is_proxy=False, release_available=ev.get("release_frame") is not None))
    q, m = out["quality"], out["metrics"]
    if _action_window is not None:
        m["action_window"] = _action_window
    quality_ok = False
    quality_reason = "Insufficient supported duration/torso"

    def unknown(rule, reason, tier="P"):
        q["checks"][rule] = dict(status="unknown", reason=reason, tier=tier)

    def check(rule, code, value, limit, bad, frame, detail, tier="P"):
        if code is None:
            unknown(rule, "Measurement available but taxonomy has no corresponding error for this variant", tier)
            m[rule + "_observed"] = float(value)
            return
        near = near_threshold(value, limit, THRESHOLDS[limit]["value"]) if limit in THRESHOLDS else None
        if near:
            q["checks"][rule] = dict(status="unknown", reason=near_reason(near), tier=tier, value=float(value),
                                     frame=_check_frame(frame), near_threshold=near)
            return
        q["checks"][rule] = dict(status="fail" if bad else "pass", value=float(value), tier=tier,
                                 frame=_check_frame(frame))
        if bad:
            out["errors"].append(dict(code=code, name_vi=NAMES[code], frame=int(frame),
                                      value=float(value), threshold=THRESHOLDS[limit].copy(),
                                      evidence=dict(rule=rule, detail=detail, tier=tier)))

    def finish():
        core = CORE_CHECKS.get(action, ())
        # These checks need independently established ball/contact/context events.
        tiers = {key: "R" for key in ("step_count", "gather_airborne", "step_length",
                 "step_low", "takeoff_foot", "knee_drive", "hang_time", "landing",
                 "drive_step", "pivot_release", "deception", "thigh_lowering")}
        tiers.update({key: "B" for key in ("catch_support", "last_dribble", "ball_path",
                                          "catch_security", "E7d")})
        tiers.update({key: "H" for key in ("finger_roll", "E7b", "E8b", "palm_wrist", "E5d")})
        tiers["defender"] = "R"
        tiers.update({key: "R" for key in ("apex_timing", "lean", "release_extension", "hook_arm")})
        prerequisites = {
            "step_count": "Independent gather, true ball release and reliable foot contacts required",
            "gather_airborne": "Independent gather frame and reliable contacts at gather required",
            "step_length": "Two alternating post-gather contacts, takeoff and supported ankles required",
            "step_low": "Two alternating post-gather contacts, takeoff and supported hips required",
            "takeoff_foot": "Supported ankle ground-height plateaus and distinct departure ordering required (E6: explicit approach_side); reliable external contacts may also establish the foot",
            "knee_drive": "Reliable contact-defined takeoff, release, shooting hand and supported hip/knee required",
            "hang_time": "Reliable contact-defined takeoff and landing after release required",
            "landing": "Reliable left/right post-release touchdown events and supported ankles required",
            "elbow_raise": "True release, known shooting hand and visible elbow/shoulder required",
            "arm_raise": "Supported rise/fall hip apex and visible arm required",
            "thigh_lowering": "True release, contact-defined flight and visible swing thigh lowering onset required",
            "catch_support": "Independent ball gather and both wrists at gather required",
            "apex_timing": "Supported rise/fall around hip apex and distinct release proxy required",
            "lean": "True release, supported profile torso and calibrated approach_direction required",
            "release_extension": "Distinct release, shooting hand and nondegenerate supported arm required",
            "hook_arm": "Distinct shooting hand/release and supported wrist/ear path required",
            "drive_step": "External drive start/step, pivot foot, direction and supported ankles required",
            "pivot_release": "Independent dribble release, drive start, pivot foot and reliable contacts required",
            "ball_path": "Measured ball path and independently segmented waist-to-shoulder interval required",
        }
        if action in ("E4", "E5", "E6"):
            for key in ("takeoff_foot", "knee_drive", "hang_time", "landing", "arm_raise"):
                tiers[key] = "P"
        for key in core:
            if key not in q["checks"]:
                reason = prerequisites[key]
                if not quality_ok:
                    reason = quality_reason + "; " + reason
                unknown(key, reason, tiers.get(key, "P"))
        base, extra = _citation_spec(action)
        for key, (lines, tier, reason) in extra.items():
            if key not in q["checks"]: unknown(key, reason, tier)
            base[key] = lines
            tiers[key] = tier
        for key, item in q["checks"].items():
            item["textbook_lines"] = TEXTBOOK_LINES.get(action, {}).get(key, [])
            if item["status"] != "unknown" and not item["textbook_lines"]:
                item.update(status="unknown", reason="No verified textbook clause; excluded")
        for error in out["errors"]:
            lines = TEXTBOOK_LINES.get(action, {}).get(error["evidence"]["rule"], [])
            error["textbook_lines"] = lines
            error["evidence"]["textbook_lines"] = lines
        event_extras = None if extras is None else {**ev, **extras}
        event_core, tiers = enrich(out, kp2d, conf, fps, event_extras,
                                  TEXTBOOK_LINES.get(action, {}),
                                  {key: tiers.get(key, "P") for key in core}, tiers)
        result = apply_verdict(out, event_core,
                             check_tiers=tiers, quality_ok=quality_ok,
                             quality_reason="" if quality_ok else quality_reason)
        for item in result["unchecked"]:
            item["textbook_lines"] = q["checks"][item["check"]]["textbook_lines"]
        return result

    if action not in CORE_CHECKS:
        unknown("action", "action not implemented")
        return finish()
    if n < max(3, int(np.ceil(fps * LIMIT["min_duration"]))):
        quality_reason = "Clip too short"
        unknown("duration", "Clip too short")
        return finish()
    if scope.get("reason", "").startswith("Multiple similarly prominent"):
        quality_reason = scope["reason"]
        unknown("action_window", scope["reason"])
        return finish()
    torso_ok = good[:, [5, 6, 11, 12]].all(axis=1)
    if not torso_ok.any():
        quality_reason = "No supported torso"
        unknown("torso", "No supported torso")
        return finish()
    # Smooth each supported run independently; never bridge missing landmarks.
    p = p.copy()
    window = max(LIMIT["smooth_order"] + 2, round(fps * LIMIT["smooth_window"]))
    window += 1 - window % 2
    for joint in range(17):
        edges = np.diff(np.r_[False, good[:, joint], False].astype(int))
        for a, b in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
            w = min(window, b-a if (b-a) % 2 else b-a-1)
            if w > LIMIT["smooth_order"]:
                p[a:b, joint] = savgol_filter(p[a:b, joint], w, LIMIT["smooth_order"], axis=0)
    shoulder = p[:, [5, 6]].mean(axis=1)
    hip = p[:, [11, 12]].mean(axis=1)
    scale_support = torso_ok.copy()
    if torso_ok.mean() < LIMIT["valid_fraction"]:
        scale_support[:action_start] = False
        scale_support[action_end:] = False
    scale = float(np.median(np.linalg.norm(shoulder[scale_support] - hip[scale_support], axis=1)))
    if scale < LIMIT["min_torso"]:
        quality_reason = "Degenerate torso"
        unknown("torso", "Degenerate torso")
        return finish()
    q["action_torso_valid_frac"] = float(torso_ok[action_start:action_end].mean())
    quality_ok = bool(q["action_torso_valid_frac"] >= LIMIT["valid_fraction"])
    if not quality_ok:
        quality_reason = (f"Action torso support {q['action_torso_valid_frac']:.3f} below required "
                          f"{LIMIT['valid_fraction']}; missing/low-confidence shoulder or hip")
    p, shoulder, hip = p / scale, shoulder / scale, hip / scale
    m["torso_px"] = scale

    def supported(ids, start, end):
        return end > start and bool(good[start:end, ids].all())

    def contact_support(start, end):
        return (contacts is not None and ev.get("foot_contacts_reliable") is True
                and end > start and np.isfinite(contacts[start:end]).all()
                and supported([15, 16], start, end))

    if action in ("F1", "F2"):
        start, step = ev.get("drive_start_frame"), ev.get("drive_step_frame")
        pivot, release = ev.get("pivot_foot"), ev.get("release_frame")
        unknown("deception", "F1a/F2a intention and absence of a fake are not established by pose", "R")
        if start is not None and pivot is not None and release is not None and start < release and contact_support(start, release + 1):
            side = 0 if pivot == "left" else 1
            if contacts[start, side] != 1:
                unknown("pivot_release", "Pivot not grounded at drive start", "R")
            else:
                lifts = np.flatnonzero(contacts[start:release + 1, side] == 0)
                # Same-frame events cannot establish strict release-before-lift ordering.
                if len(lifts) and start + lifts[0] == release:
                    unknown("pivot_release", "Release and lift in same frame: ordering unresolved", "R")
                else:
                    lead = (release - (start + int(lifts[0]))) / fps if len(lifts) else -1 / fps
                    check("pivot_release", action + "b", lead, "pivot_lag", bool(len(lifts)), release,
                          "True dribble release versus first observed pivot lift; no lift through release passes", "R")
        direction = ev.get("drive_direction")
        if start is not None and step is not None and start < step and pivot is not None and direction is not None and supported([15, 16], start, step + 1):
            a, b = (16, 15) if pivot == "left" else (15, 16)
            initial = direction * (p[start, a, 0] - p[start, b, 0])
            final = direction * (p[step, a, 0] - p[step, b, 0])
            m["drive_projected_ankle_lead"] = [float(initial), float(final)]
            margin = LIMIT["low_margin"]
            matches = (initial < -margin and final > margin if action == "F1"
                       else initial > margin and final - initial > margin)
            if matches:
                q["checks"]["drive_step"] = dict(status="pass", tier="P", value=float(final - initial),
                    detail="Projected rear ankle crosses pivot (F1) or stepping ankle opens along supplied direction (F2); depth/toes unknown")
            else:
                unknown("drive_step", "Projected cross/open step ambiguous or inconsistent; no taxonomy code for geometry alone")
        return finish()

    step_code = {"E4": "E4a", "E5": "E5a", "E6": "E6a", "E7": "E7c", "E8": "E8c", "E9": "E9a"}[action]
    timing_code = {"E4": "E4b", "E5": "E5_timing", "E6": "E6b", "E7": "E7a", "E8": "E8a", "E9": "E9a"}[action]
    hand = ev.get("approach_side") if action == "E6" else ev.get("shooting_hand", (extras or {}).get("shooting_hand"))
    if hand is None and action != "E6":
        # Hand identification needs both wrists at the selected peak. Missing
        # run-up/recovery wrists do not invalidate that local observation;
        # individual trajectory checks retain their own duration/support gates.
        if good[action_start:action_end, [9, 10]].any(axis=0).all():
            heights = [float(np.where(good[action_start:action_end, wrist], p[action_start:action_end, wrist, 1], np.inf).min()) for wrist in (9, 10)]
            if abs(heights[0] - heights[1]) >= LIMIT["arm_margin"]:
                side = int(heights[1] < heights[0])
                peak = action_start + int(np.argmin(np.where(good[action_start:action_end, 9 + side], p[action_start:action_end, 9 + side, 1], np.inf)))
                if supported([9, 10], peak, peak + 1):
                    hand = ("left", "right")[side]
    if hand is None:
        unknown("shooting_hand", "Shooting hand ambiguous or both wrists not observed near candidate peak")
    m["shooting_hand"] = hand
    release = ev.get("release_frame")
    if release is not None:
        m["release_frame"] = release
    gather = ev.get("gather_frame")
    takeoff = landing = None
    if action in LAYUPS:
        for rule, reason in {
            "last_dribble": "Ball speed/force unavailable; pose cannot establish strong last dribble",
            "ball_path": "Waist-to-shoulder ball path needs ball tracking; wrist path is not the ball",
            "catch_security": "Ball retention after gather requires ball observations",
            "finger_roll": "COCO-17 lacks palm/finger rotation, spin and release fingers",
        }.items():
            unknown(rule, reason, "B")
        if action in ("E7", "E8"):
            unknown(action + "b", "Wrist rotation and finger-roll direction need hand landmarks/ball spin", "B")
        if action == "E7":
            unknown("E7d", "Blocked release requires defender and ball observations", "B")
        if gather is None or release is None or q["release_is_proxy"]:
            unknown("step_count", "Independent gather and true release frames required", "R")
        elif not contact_support(max(0, gather - 1), release + 1):
            unknown("step_count", "Foot contacts missing/unreliable or ankles occluded; no travelling decision", "R")
        elif gather == 0:
            unknown("step_count", "Gather at clip boundary; contact onset unresolved", "R")
        else:
            onsets = np.argwhere((contacts[gather + 1:release + 1] == 1) & (contacts[gather:release] == 0))
            steps = [(gather + 1 + int(t), int(side)) for t, side in onsets]
            m["ground_contacts_after_gather"] = [dict(frame=t, foot=("left", "right")[s]) for t, s in steps]
            m["step_count"] = len(steps)
            check("step_count", step_code, len(steps), "max_steps", len(steps) > LIMIT["max_steps"], release,
                  "Count each foot touchdown strictly after gather through true release; not an official travelling ruling", "R")
            check("gather_airborne", step_code, contacts[gather].sum(), "airborne_contacts", bool(contacts[gather].any()), gather,
                  "Textbook airborne gather, distinct from legal gather-step interpretations", "R")
            air = np.flatnonzero((contacts[gather:release + 1] == 0).all(axis=1))
            if len(air) and air[-1] + gather == release:
                takeoff = release
                while takeoff > gather and not contacts[takeoff - 1].any():
                    takeoff -= 1
                if takeoff == gather:
                    takeoff = None
            if len(steps) == 2 and steps[0][1] != steps[1][1] and takeoff is not None and supported([11, 12, 15, 16], gather, takeoff + 1):
                # Successive touchdown locations, not ankle separation in one frame.
                t1, s1 = steps[0]
                t2, s2 = steps[1]
                d1 = np.linalg.norm(p[t1, 15 + s1] - p[gather, 15 + (1 - s1)])
                d2 = np.linalg.norm(p[t2, 15 + s2] - p[t1, 15 + s1])
                if d2 > LIMIT["low_margin"]:
                    check("step_length", step_code, d1 / d2, "step_ratio", d1 / d2 < LIMIT["step_ratio"], t2,
                          "Projected first/second touchdown displacement; depth unobservable")
                low = float(hip[t1, 1] - hip[t2, 1])
                check("step_low", step_code, low, "low_margin", low < -LIMIT["low_margin"], t1,
                      "First-step hip should be at least as low as second-step hip within tolerance")

    # Hook and layup takeoff need reliable contacts, even when gather is unavailable.
    if takeoff is None and release is not None and contact_support(0, release + 1) and not contacts[release].any():
        t = release
        while t > 0 and not contacts[t - 1].any():
            t -= 1
        if t > 0:
            takeoff = t
    if takeoff is not None:
        m["takeoff_frame"] = takeoff
        feet = np.flatnonzero(contacts[takeoff - 1] == 1)
        if hand is not None and len(feet) == 1:
            foot = ("left", "right")[int(feet[0])]
            m["takeoff_foot"] = foot
            check("takeoff_foot", step_code, int(foot != hand), "opposite_foot", foot == hand, takeoff - 1,
                  "Last single grounded foot must oppose shooting hand")
        if hand is not None and supported([11, 12, 13, 14], takeoff, release + 1):
            h, k = (11, 13) if hand == "left" else (12, 14)
            thigh = p[takeoff:release + 1, k] - p[takeoff:release + 1, h]
            visible = np.linalg.norm(thigh, axis=1) >= LIMIT["min_thigh"]
            profile = supported([5, 6], takeoff, release + 1) and np.median(np.linalg.norm(p[takeoff:release + 1, 5] - p[takeoff:release + 1, 6], axis=1)) < LIMIT["profile_width"]
            if not profile or not visible.all():
                unknown("knee_drive", "Swing thigh foreshortened or flexion plane not visible in profile")
            elif action == "E9":
                if supported([k + 2], takeoff, release + 1):
                    angles = _angle(p[takeoff:release + 1, h], p[takeoff:release + 1, k], p[takeoff:release + 1, k + 2])
                    value = float(np.min(angles))
                    check("knee_drive", step_code, value, "hook_knee", value > LIMIT["hook_knee"], release,
                          "Hook requires a bent swing leg, not a horizontal thigh", "R")
            else:
                low = float(np.min(abs(thigh[:, 1])))
                check("knee_drive", step_code, low, "knee_parallel", low > LIMIT["knee_parallel"], release,
                      "Visible projected thigh reaches horizontal within tolerance", "R")
            if profile and visible.all() and action in ("E4", "E9") and supported([h, k], takeoff, min(n, release + round(fps * LIMIT["lower_window"]) + 1)):
                stop = min(n, release + round(fps * LIMIT["lower_window"]) + 1)
                relative = p[takeoff:stop, k, 1] - p[takeoff:stop, h, 1]
                peak = int(np.flatnonzero(relative <= np.min(relative) + LIMIT["lower_displacement"])[-1])
                onset = np.flatnonzero(relative[peak:] - relative[peak] >= LIMIT["lower_displacement"])
                if len(onset):
                    lowering = takeoff + peak + int(onset[0])
                    lag = (release - lowering) / fps
                    check("thigh_lowering", "E4b" if action == "E4" else "E9a", lag, "lower_lag", abs(lag) > LIMIT["lower_lag"], release,
                          "True release versus first sustained measurable lowering after raised thigh", "R")
                else:
                    unknown("thigh_lowering", "No visible lowering onset before clip/window end", "R")
        if contact_support(takeoff, n):
            after = np.flatnonzero(contacts[release + 1:].any(axis=1))
            if len(after):
                landing = release + 1 + int(after[0])
                m["landing_frame"] = landing
                if action in LAYUPS:
                    flight = (landing - takeoff) / fps
                    check("hang_time", timing_code, flight, "min_flight", flight < LIMIT["min_flight"], landing,
                          "Airborne interval from reliable contacts")
                    first = [np.flatnonzero(contacts[landing:, s] == 1) for s in (0, 1)]
                    if all(len(indices) for indices in first):
                        lag = abs(int(first[0][0]) - int(first[1][0])) / fps
                        check("landing", step_code, lag, "landing_lag", lag > LIMIT["landing_lag"], landing,
                              "First left/right touchdown time difference after release")
    start = max(0, release - round(LIMIT["event_window"] * fps)) if release is not None else 0
    end = min(n, release + round(LIMIT["event_window"] * fps) + 1) if release is not None else n
    if release is not None and supported([5, 6, 11, 12], start, end):
        apex = start + int(np.argmin(hip[start:end, 1]))
        jump = min(float(hip[start, 1]), float(hip[end - 1, 1])) - float(hip[apex, 1])
        m["hip_apex_frame"] = apex
        if action in (*LAYUPS, "E9") and start < apex < end - 1 and jump >= LIMIT["jump_height"]:
            lag = (release - apex) / fps
            check("apex_timing", timing_code, lag, "apex_lag", abs(lag) > LIMIT["apex_lag"], release,
                  "Independent ball release minus supported local hip apex")
        if action in LAYUPS and ev.get("approach_direction") is not None and np.linalg.norm(p[release, 5] - p[release, 6]) < LIMIT["profile_width"]:
            lean = float(np.degrees(np.arctan2(ev["approach_direction"] * (shoulder[release, 0] - hip[release, 0]), hip[release, 1] - shoulder[release, 1])))
            check("lean", timing_code, lean, "max_lean", lean > LIMIT["max_lean"], release,
                  "Signed forward lean in profile along independently supplied approach direction; backward lean is not penalised")
    if action in ("E4", "E5"):
        unknown("catch_support", "Ball-hand contact and secure support require ball tracking; wrist separation is insufficient", "B")
    if action == "E4" and release is not None and hand is not None:
        sh, el = (5, 7) if hand == "left" else (6, 8)
        if supported([sh, el], release, release + 1):
            height = float(p[release, el, 1] - p[release, sh, 1])
            check("elbow_raise", "E4b", height, "elbow_height", height > LIMIT["elbow_height"], release,
                  "Elbow raised near shoulder at true release; vertical image-plane criterion", "R")
    if release is not None and action in ("E5", "E6"):
        arms = [(5, 7, 9), (6, 8, 10)] if action == "E6" else ([(5, 7, 9)] if hand == "left" else [(6, 8, 10)] if hand == "right" else [])
        if arms and np.linalg.norm(p[release, 5] - p[release, 6]) < LIMIT["profile_width"] and all(supported(list(arm), release, release + 1) and min(np.linalg.norm(p[release, arm[0]] - p[release, arm[1]]), np.linalg.norm(p[release, arm[1]] - p[release, arm[2]])) > LIMIT["low_margin"] for arm in arms):
            angle = min(float(_angle(*[p[release, j] for j in arm])) for arm in arms)
            check("release_extension", "E5c" if action == "E5" else "E6c", angle, "release_angle", angle < LIMIT["release_angle"], release,
                  "Projected elbow extension, not palm orientation or finger action")
        unknown("palm_wrist", "No palm orientation or wrist flexion in COCO-17", "B")
        if action == "E5":
            unknown("E5d", "Wrist flick requires hand landmarks", "B")
    if action in ("E7", "E8", "E9"):
        if action == "E9":
            unknown("defender", "E9b requires defender and basket positions", "R")
        unknown("palm_wrist", "Palm toward basket is not observable", "B")
        if hand is not None and release is not None:
            wrist, ear = (9, 3) if hand == "left" else (10, 4)
            start = max(0, release - round(LIMIT["hook_window"] * fps))
            if supported([wrist, ear, 5, 6], start, release + 1) and np.median(np.linalg.norm(p[start:release + 1, 5] - p[start:release + 1, 6], axis=1)) < LIMIT["profile_width"]:
                distance = float(np.linalg.norm(p[start:release + 1, wrist] - p[start:release + 1, ear], axis=1).min())
                check("hook_arm", {"E7": "E7c", "E8": "E8c", "E9": "E9a"}[action], distance, "ear_distance", distance > LIMIT["ear_distance"], release,
                      "Shooting wrist passes beside ear, a partial hook-path proxy")
    if action in ("E4", "E5", "E6"):
        # These are image-plane observations, never inferred ball release/contact events.
        # A supported local rise and fall isolates the one jump supplied by the caller.
        if torso_ok.any():
            apex = action_start + int(np.argmin(np.where(torso_ok[action_start:action_end], hip[action_start:action_end, 1], np.inf)))
            start = max(action_start, apex - round(LIMIT["event_window"] * fps))
            stop = min(action_end, apex + round(LIMIT["event_window"] * fps) + 1)
            # Restrict to the contiguous supported torso run containing the apex.
            while start < apex and not torso_ok[start:apex + 1].all(): start += 1
            while stop > apex + 1 and not torso_ok[apex:stop].all(): stop -= 1
            rise = float(np.max(hip[start:apex + 1, 1]) - hip[apex, 1])
            fall = float(np.max(hip[apex:stop, 1]) - hip[apex, 1])
            m.update(hip_apex_frame=apex, pose_rise=rise, pose_fall=fall)
            if start < apex < stop - 1 and min(rise, fall) >= LIMIT["jump_height"]:
                if "hang_time" not in q["checks"]:
                    check("hang_time", timing_code, min(rise, fall), "jump_height", False, apex,
                          "Supported hip rise and fall around peak; vertical excursion only, not contact-defined flight time")
                # Search the ascent: line 511 raises the thigh BEFORE the release at the apex.
                if hand is not None and q["checks"].get("knee_drive", {}).get("status", "unknown") == "unknown":
                    h, k = (11, 13) if hand == "left" else (12, 14)
                    if supported([h, k, 5, 6], start, apex + 1):
                        thigh = p[start:apex + 1, k] - p[start:apex + 1, h]
                        lengths = np.linalg.norm(thigh, axis=1)
                        profile = np.linalg.norm(p[start:apex + 1, 5] - p[start:apex + 1, 6], axis=1) < LIMIT["profile_width"]
                        visible = (lengths >= LIMIT["min_thigh"]) & profile
                        if visible.any():
                            candidates = np.where(visible, np.abs(thigh[:, 1]), np.inf)
                            j = int(np.argmin(candidates))
                            value = float(candidates[j])
                            m["thigh_angle_horizontal_deg"] = float(np.degrees(np.arctan2(abs(thigh[j, 1]), abs(thigh[j, 0]))))
                            # A candidate from a preceding running bound is not the
                            # swing leg of this jump. A renewed hip descent between
                            # the candidate and apex makes that phase association unknown.
                            trajectory = hip[start + j:apex + 1, 1]
                            reversal = float(np.max(trajectory - np.minimum.accumulate(trajectory)))
                            m["thigh_candidate_hip_reversal"] = reversal
                            m["thigh_vertical_observed"] = value
                            if reversal > LIMIT["low_margin"]:
                                unknown("knee_drive", "Candidate thigh lift precedes a renewed hip descent; running stride versus shot swing phase unresolved without reliable ankle takeoff")
                            # Small projection relative to this clip's same thigh indicates depth loss.
                            elif lengths[j] < LIMIT["thigh_visible_fraction"] * float(np.max(lengths)):
                                unknown("knee_drive", "Candidate swing thigh foreshortened relative to its visible length; horizontal 3D orientation unresolved")
                            else:
                                check("knee_drive", step_code, value, "knee_parallel", value > LIMIT["knee_parallel"], start + j,
                                      "Swing hip-to-knee vertical difference during ascent; angle also reported; sagittal profile and segment visibility required")
                        else:
                            unknown("knee_drive", "No supported profile swing thigh of sufficient projected length during ascent")
                    else:
                        unknown("knee_drive", "Swing hip/knee or shoulders occluded during ascent; no interpolation across gaps")
                # High arm posture at the apex is observable; true release remains unknown.
                arms = [(5, 7, 9), (6, 8, 10)] if action == "E6" else ([(5, 7, 9)] if hand == "left" else [(6, 8, 10)] if hand == "right" else [])
                if arms:
                    a = max(start, apex - round(LIMIT["apex_lag"] * fps))
                    b = min(stop, apex + round(LIMIT["apex_lag"] * fps) + 1)
                    valid = good[a:b, [j for arm in arms for j in arm]].all(axis=1)
                    if valid.any():
                        values = np.array([np.maximum(p[a:b, el, 1] - p[a:b, sh, 1],
                                                       p[a:b, wr, 1] - p[a:b, sh, 1])
                                           for sh, el, wr in arms]).max(axis=0)
                        j = int(np.argmin(np.where(valid, values, np.inf)))
                        value = float(values[j])
                        m["apex_arm_frame"] = a + j
                        check("arm_raise", "E4b" if action == "E4" else "E5c" if action == "E5" else "E6c", value, "elbow_height", value > LIMIT["elbow_height"], a + j,
                              "Supported elbow and wrist high near hip apex; this is not ball-release timing")
                    else:
                        unknown("arm_raise", "No supported elbow/wrist/shoulder together in the apex neighbourhood")
                if "takeoff_foot" not in q["checks"] and not supported([15, 16], start, apex + 1):
                    unknown("takeoff_foot", "Ankle gaps in the ascent prevent reliable ground-height plateau/departure ordering")
                # Rough bilateral landing posture, NOT proof of simultaneous ground contacts.
                recovery = np.flatnonzero(hip[apex + 1:stop, 1] - hip[apex, 1] >= LIMIT["jump_height"])
                if len(recovery) and "landing" not in q["checks"]:
                    first = apex + 1 + int(recovery[0])
                    end = min(stop, first + max(1, round(LIMIT["landing_pose_window"] * fps)))
                    if supported([15, 16], first, end):
                        delta = np.abs(p[first:end, 15, 1] - p[first:end, 16, 1])
                        j = int(np.argmin(delta)); value = float(delta[j])
                        check("landing", step_code, value, "landing_height", value > LIMIT["landing_height"], first + j,
                              "Ankle height symmetry during descent after hip recovery; cannot certify simultaneous touchdown or forefoot loading")
                if "takeoff_foot" not in q["checks"] and hand is not None and supported([15, 16], start, apex + 1):
                    lifts = []
                    for ankle in (15, 16):
                        y = p[start:apex + 1, ankle, 1]
                        ground = float(np.max(y))
                        near = np.flatnonzero(y >= ground - LIMIT["low_margin"])
                        last = int(near[-1])
                        plateau = near[near >= last - round(LIMIT["ankle_plateau_window"] * fps)]
                        departure = start + last + 1
                        if (len(plateau) >= max(1, round(LIMIT["ankle_plateau_min"] * fps))
                                and departure < apex and ground - y[-1] >= LIMIT["jump_height"]):
                            lifts.append(departure)
                    if len(lifts) == 2 and abs(lifts[0] - lifts[1]) / fps >= LIMIT["ankle_order_margin"]:
                        foot = ("left", "right")[int(lifts[1] > lifts[0])]
                        m["pose_takeoff_foot"] = foot
                        check("takeoff_foot", step_code, int(foot != hand), "opposite_foot", foot == hand, max(lifts),
                              "Last ankle to leave its supported image-height plateau before hip apex; contact itself is unverified")
                    else:
                        unknown("takeoff_foot", "Ankle ground-height plateau/departure ordering ambiguous; depth motion or simultaneous lifts cannot identify takeoff leg")
            else:
                for key in ("hang_time", "arm_raise"):
                    if key not in q["checks"]: unknown(key, "No interior hip apex with supported rise AND fall above the vertical-excursion tolerance")
        else:
            for key in ("hang_time", "arm_raise"):
                if key not in q["checks"]: unknown(key, "Hip/shoulder gaps prevent reliable rise/fall and peak localisation")
    return finish()


judge_layup = judge


SUPPORTED = {
    "E4": "Di động hai bước ném rổ một tay trên cao",
    "E5": "Di động hai bước ném rổ một tay dưới thấp",
    "E6": "Di động hai bước ném rổ hai tay dưới thấp",
    "E7": "Di động hai bước ném rổ một tay móc xuôi",
    "E8": "Di động hai bước ném rổ một tay móc ngược",
    "E9": "Ném rổ móc câu", "F1": "Đột phá bước chéo", "F2": "Đột phá bước thuận",
}


def _citation_spec(action):
    base = {"step_count": [510, 515], "gather_airborne": [510], "step_length": [510],
            "step_low": [510], "takeoff_foot": [511], "knee_drive": [511],
            "apex_timing": [512, 524], "hang_time": [522], "lean": [522, 524],
            "landing": [513], "catch_support": [529], "thigh_lowering": [513],
            "last_dribble": [510], "ball_path": [511], "catch_security": [527],
            "finger_roll": [513], "release_extension": [548, 549],
            "hook_arm": [586, 591], "palm_wrist": [541], "E5d": [549],
            "E7b": [568, 570], "E8b": [577, 581], "E7d": [571],
            "defender": [590], "drive_step": [606] if action == "F1" else [610, 611],
            "pivot_release": [606, 611, 622], "deception": [621]}
    inheritance = {"E5": [541], "E6": [556], "E7": [541, 567], "E8": [541, 576]}.get(action, [])
    for key in ("step_count", "gather_airborne", "step_length", "step_low", "takeoff_foot", "knee_drive", "landing"):
        base[key] = base[key] + inheritance
    if action == "E5": base["apex_timing"] = [541]
    if action == "E6":
        base["apex_timing"] = [556]
        base["takeoff_foot"] = [510, 511, 556]
        base["release_extension"] = [561]
        base["palm_wrist"] = [556]
    if action in ("E7", "E8"):
        base["hook_arm"] = [567] if action == "E7" else [576]
        base["apex_timing"] = [568] if action == "E7" else [577]
    if action == "E9":
        base.update(takeoff_foot=[586], knee_drive=[586], palm_wrist=[586], apex_timing=[586], thigh_lowering=[590])
    # Enumerate unobservable textbook clauses explicitly, including early exits.
    extra = ({"foot_surface": ([510, 513], "R", "COCO-17 lacks heel/toe contact and pressure"),
              "elbow_raise": ([512], "R", "True release and visible elbow raising phase required")}
             if action in LAYUPS else {})
    if action in ("E7", "E8"):
        extra["backboard"] = ([568] if action == "E7" else [577], "B", "Ball/backboard track unavailable")
    if action == "E8": extra["open_shooting_angle"] = ([576, 581], "R", "Basket bearing and court plane required")
    if action == "E9": extra["basket_orientation"] = ([586], "R", "Basket position and gaze unavailable")
    if action in ("F1", "F2"):
        extra.update(drive_preparation=([602], "R", "Preparation event, basket and dominant side required"),
                     shoulder_shield=([606] if action == "F1" else [610, 611], "R", "Opponent bearing and shoulder contact unavailable"),
                     toe_crossing=([606] if action == "F1" else [610, 611], "R", "Ankle projection cannot establish toe crossing or oblique court step"))
    if action != "E4": extra.pop("elbow_raise", None)
    base["elbow_raise"] = [512]
    base["arm_raise"] = [512] if action == "E4" else [541, 548] if action == "E5" else [556, 561]
    if action == "E5": base["hang_time"] = [541]
    if action == "E6": base["hang_time"] = [556]
    if action == "E7": base["palm_wrist"] = [568]
    if action == "E8": base["palm_wrist"] = [577]
    base.update({k: v[0] for k, v in extra.items()})
    return base, extra

TEXTBOOK_LINES = {}
for _action in SUPPORTED:
    _base, _extra = _citation_spec(_action)
    _keys = set(CORE_CHECKS[_action]) | set(_extra)
    if _action in LAYUPS: _keys.update(("last_dribble", "ball_path", "catch_security", "finger_roll"))
    if _action in ("E4", "E5", "E6"): _keys.add("arm_raise")
    if _action in ("E5", "E6", "E7", "E8", "E9"): _keys.add("palm_wrist")
    if _action == "E5": _keys.add("E5d")
    if _action in ("E7", "E8"): _keys.add(_action + "b")
    if _action == "E7": _keys.add("E7d")
    if _action == "E9": _keys.add("defender")
    if _action in ("F1", "F2"): _keys.add("deception")
    TEXTBOOK_LINES[_action] = {k: _base.get(k, []) for k in sorted(_keys)}
