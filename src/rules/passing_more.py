"""Additional passes; see docs/05_passing_more.md for sensor limits."""
from pathlib import Path

import yaml

from .passing import _judge, _spec, _unknown, BALL_REASON, HAND_REASON

THRESHOLDS = yaml.safe_load(Path(__file__).with_name("passing_more_thresholds.yaml").read_text(encoding="utf-8"))
SUPPORTED = {
    "C2": "Chuy?n b?ng hai tay b?t ??t",
    "C4": "Chuy?n b?ng hai tay t? d??i th?p",
    "C8": "Chuy?n b?ng m?t tay b?t ??t",
    "C9": "Chuy?n b?ng k?n (d??i tay, sau l?ng, qua vai)",
}
SPECS = {}
for action, line in (("C2", 244), ("C4", 280), ("C8", 339)):
    SPECS[action] = {
        "stance_width": _spec([line]), "knees_flexed": _spec([line]) if action != "C8" else
            _unknown([339], "R", "Low centre of gravity is prescribed, not specifically a knee angle; need supported body-weight model"),
        "stance_depth": _unknown([line], "R", "Fore-aft foot placement requires calibrated depth/target direction"),
        "low_weight": _unknown([line], "R", "Low body centre of gravity is not directly measured by hip height in an uncalibrated image"),
        "preparation_ball": _unknown([line], "B", "Need ball centre: upper abdomen C2, waist C4, chest C8"),
    }
# C8 does not explicitly prescribe knee flexion: no pose knee-angle failure.
SPECS["C2"].update({
    "arm_extension": _spec([245]),
    "wrist_down": _unknown([245], "H", HAND_REASON),
    "arc_and_release": _unknown([245], "B", "Need ball trajectory and release; wrist translation cannot establish ball path"),
    "bounce_location": _unknown([245, 257], "B", "Need ball-floor bounce, passer/receiver and defender positions; 2/3 from passer (1/3 from receiver), with defender-dependent alternative"),
    "weight_transfer": _unknown([245], "R", "Need target direction and body weight; no mandatory forward step"),
    "concealment": _unknown([251, 258, 259], "R", "Need defender viewpoint, fake and intended target", "C2a"),
    "even_force_wrist_fingers": _unknown([256, 260, 261], "H", "Copy-pasted catch error is interpreted using correction: even two-hand force, wrist rotation and even finger pressure; pose cannot measure these", "C2b"),
})
SPECS["C4"].update({
    "arm_extension": _spec([281, 282]),
    "swing_along_thigh": _unknown([281, 282], "B", "Need ball hand/path and target direction to observe swing from rear thigh"),
    "step_forward": _unknown([282], "R", "Text says usually one step (not mandatory); need foot-contact events and target direction"),
    "backspin_height": _unknown([282], "B", "Ball spin and flight height need tracked ball and hand interaction"),
    "grip": _unknown([280], "H", HAND_REASON),
    "use_distance": _unknown([278], "R", "4-6 m describes use context, not a technique failure; metric court scale and receiver unavailable"),
})
SPECS["C8"].update({
    "wrist_snap": _unknown([340, 344], "H", HAND_REASON, "C8b"),
    "lateral_transfer": _unknown([340], "B", "Need ball hand and court direction to identify transfer and lateral ball path"),
    "bounce_location": _unknown([344], "B", "Need ball-floor bounce and passer/receiver locations: about 2/3 from passer"),
    "coordination": _unknown([342, 343], "R", "Need action phases and ball release; no invented full-body timing order", "C8a"),
    "concealment_fake": _unknown([340, 344, 345, 346, 347], "R", "Left-step/right-pass fake needs foot contacts, target and defender context", "C8c"),
})
SPECS["C9"] = {
    "concealment": _unknown([348], "R", "Need defender viewpoint and intended direction; single-player pose cannot establish secrecy"),
    "short_strong_hand_finish": _unknown([349], "H", "Short hand/finger motion and strong finish need hand landmarks and force; wrist displacement is not hand amplitude"),
    "underhand_variant": _unknown([350], "B", "Need ball-bearing hand and receiver: cross in front of non-ball arm"),
    "behind_back_variant": _unknown([351], "R", "Bent arm behind torso plus axial turn is depth-ambiguous in COCO-17; hand flick also unobserved"),
    "over_shoulder_variant": _unknown([352], "B", "Need ball hand, receiver and release phase; either same-side or opposite shoulder allowed"),
}
CORE_CHECKS = {a: tuple(spec) for a, spec in SPECS.items()}


def judge_passing_more(kp2d, conf, fps, action, *, extras=None):
    return _judge(kp2d, conf, fps, action, SPECS, THRESHOLDS, extras=extras)


judge = judge_passing_more


# One-based physical LF lines; preserve standalone CRs inside source lines.
TEXTBOOK_LINES = {a: {k: list(v["textbook_lines"]) for k, v in specs.items()} for a, specs in SPECS.items()}
