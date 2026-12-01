"""Controlled fault sensitivity and real-data abstention, not accuracy claims."""
import json
from pathlib import Path

import numpy as np
import pytest

from src.rules.layup import CORE_CHECKS, THRESHOLDS, judge


DATA = Path(__file__).resolve().parents[1] / "data/open/plos"


@pytest.fixture
def motion():
    n, fps = 90, 30.0
    p = np.zeros((n, 17, 2))
    p[:] = [[0, 160], [-10, 155], [10, 155], [-20, 170], [20, 170],
            [-20, 200], [20, 200], [-30, 250], [30, 140], [-20, 270],
            [40, 100], [-15, 300], [15, 300], [-15, 370], [15, 370],
            [0, 450], [30, 450]]
    t = np.arange(n)
    rise = np.maximum(0, 1 - abs(t - 45) / 15) * 60
    p[:, :, 1] -= rise[:, None]
    # A distinct highest wrist at apex; guide hand beside ball at gather.
    p[:, 10, 1] += abs(t - 45) * 0.5
    p[7:14, 9] = p[7:14, 10] + [-10, 5]
    p[20:, 16, 0] = 160
    p[30:, 15, 0] = 220
    p[35:46, 14, 0] = p[35:46, 12, 0] + 60
    p[35:46, 14, 1] = p[35:46, 12, 1]
    contacts = np.zeros((n, 2))
    contacts[:8] = 1
    contacts[20:26, 1] = 1
    contacts[30:35, 0] = 1
    contacts[60:] = 1
    events = dict(gather_frame=10, release_frame=45, shooting_hand="right", approach_direction=1,
                  foot_contacts=contacts, foot_contacts_reliable=True)
    return p, np.ones((n, 17)), fps, events


def test_complete_layup_and_no_mutation(motion):
    p, c, fps, events = motion
    before = p.copy()
    result = judge(p, c, fps, "E4", events=events)
    assert result["verdict"] != "SAI", result
    assert result["coverage_all"] > 0
    assert result["metrics"]["step_count"] == 2
    assert result["metrics"]["takeoff_foot"] == "left"
    assert not result["quality"]["release_is_proxy"]
    assert "catch_security" in result["quality"]["unknown"]
    json.dumps(result, allow_nan=False)
    np.testing.assert_array_equal(p, before)


@pytest.mark.parametrize("action", ["E4", "E5", "E6", "E7", "E8", "E9", "F1", "F2"])
def test_supported_base_does_not_report_error(action, motion):
    p, c, fps, events = motion
    if action == "E6":
        # Two extended arms, rather than the one-arm guide-hand fixture.
        p[:, [5, 7, 9]] = p[:, [6, 8, 10]] * [-1, 1]
    if action in ("E7", "E8", "E9"):
        # Correct hook path passes beside the ear, not the overhand-shot path.
        p[:, 4] = p[:, 10] + [20, 0]
    out = judge(p, c, fps, action, events=events)
    assert out["verdict"] != "SAI", out
    assert out["errors"] == []


@pytest.mark.parametrize("action,code", [("E4", "E4a"), ("E5", "E5a"),
    ("E6", "E6a"), ("E7", "E7c"), ("E8", "E8c")])
def test_third_touchdown(action, code, motion):
    p, c, fps, events = motion
    events["foot_contacts"][38:40, 1] = 1
    result = judge(p, c, fps, action, events=events)
    assert result["verdict"] == "SAI"
    assert result["metrics"]["step_count"] == 3
    assert any(e["code"] == code and e["evidence"]["rule"] == "step_count" and e["evidence"]["tier"] == "B" for e in result["errors"])


@pytest.mark.parametrize("fault,rule,code", [("wrong_foot", "takeoff_foot", "E4a"),
    ("early", "apex_timing", "E4b"),
    ("lean", "lean", "E4b"), ("short_first", "step_length", "E4a"),
    ("low_knee", "knee_drive", "E4a"), ("late_landing", "landing", "E4a")])
def test_fault_sensitivity(fault, rule, code, motion):
    p, c, fps, events = motion
    if fault == "wrong_foot":
        events["foot_contacts"][30:35] = [0, 1]
    elif fault == "catch":
        p[7:14, 9] += [200, 0]
    elif fault == "early":
        events["release_frame"] = 36
    elif fault == "lean":
        p[42:49, [5, 6], 0] += 100
    elif fault == "short_first":
        p[20, 16, 0] = 20
    elif fault == "low_knee":
        p[35:46, 14, 1] = p[35:46, 12, 1] + 80
    elif fault == "late_landing":
        events["foot_contacts"][60:70, 1] = 0
    result = judge(p, c, fps, "E4", events=events)
    assert result["verdict"] == "SAI"
    assert any(e["code"] == code and e["evidence"]["rule"] == rule for e in result["errors"]), result


@pytest.mark.parametrize("fault", ["no_gather", "no_release", "unreliable", "gap", "ankle", "boundary"])
def test_travelling_abstains_on_unreliable_evidence(fault, motion):
    p, c, fps, events = motion
    if fault == "no_gather":
        events.pop("gather_frame")
    elif fault == "no_release":
        events.pop("release_frame")
    elif fault == "unreliable":
        events["foot_contacts_reliable"] = False
    elif fault == "gap":
        events["foot_contacts"][25, 1] = np.nan
    elif fault == "ankle":
        c[25, 16] = 0
    else:
        events["gather_frame"] = 0
    result = judge(p, c, fps, "E4", events=events)
    assert result["quality"]["checks"]["step_count"]["status"] == "unknown"
    assert "step_count" not in result["metrics"]


def test_contacts_at_gather_and_after_release_not_counted(motion):
    p, c, fps, events = motion
    events["foot_contacts"][9:12, 1] = 1
    events["foot_contacts"][48:50, 1] = 1
    r = judge(p, c, fps, "E4", events=events)
    assert r["metrics"]["step_count"] == 2
    assert r["quality"]["checks"]["gather_airborne"]["status"] == "fail"


@pytest.mark.parametrize("action", ["F1", "F2"])
@pytest.mark.parametrize("lift,status", [(20, "fail"), (30, "unknown"), (31, "pass")])
def test_drive_pivot_timing(action, lift, status, motion):
    p, c, fps, _ = motion
    contacts = np.ones((len(p), 2))
    contacts[lift:, 0] = 0
    events = dict(drive_start_frame=10, release_frame=30, pivot_foot="left",
                  foot_contacts=contacts, foot_contacts_reliable=True)
    r = judge(p, c, fps, action, events=events)
    assert r["quality"]["checks"]["pivot_release"]["status"] == status
    if status == "fail":
        assert r["errors"][0]["code"] == action + "b"


@pytest.mark.parametrize("action", ["F1", "F2"])
def test_drive_projected_step(action, motion):
    p, c, fps, _ = motion
    p[7:14, 16, 0], p[17:24, 16, 0] = (-40 if action == "F1" else 40), 100
    r = judge(p, c, fps, action, events=dict(drive_start_frame=10, drive_step_frame=20,
                                           pivot_foot="left", drive_direction=1))
    assert r["quality"]["checks"]["drive_step"]["status"] == "pass"
    assert r["quality"]["checks"]["pivot_release"]["status"] == "unknown"


def test_cross_step_does_not_also_pass_as_open_step(motion):
    p, c, fps, _ = motion
    p[7:14, 16, 0], p[17:24, 16, 0] = -40, 100
    ev = dict(drive_start_frame=10, drive_step_frame=20, pivot_foot="left", drive_direction=1)
    r = judge(p, c, fps, "F2", events=ev)
    assert r["quality"]["checks"]["drive_step"]["status"] == "unknown"


def test_short_flight_and_late_release(motion):
    p, c, fps, events = motion
    events["foot_contacts"][44:] = 1
    events["release_frame"] = 40
    # Nine airborne frames at 60 fps is below the minimum hang-time tolerance.
    r = judge(p, c, 60, "E4", events=events)
    assert any(e["evidence"]["rule"] == "hang_time" and e["code"] == "E4b" for e in r["errors"])
    events["release_frame"] = 53
    r = judge(p, c, fps, "E4", events=events)
    assert any(e["evidence"]["rule"] == "apex_timing" and e["code"] == "E4b" for e in r["errors"])


@pytest.mark.parametrize("action", ["E7", "E8"])
def test_finger_roll_remains_partially_unknown(action, motion):
    p, c, fps, events = motion
    r = judge(p, c, fps, action, events=events)
    assert r["quality"]["checks"][action + "b"]["status"] == "unknown"
    assert r["quality"]["checks"]["step_count"]["status"] == "pass"


@pytest.mark.parametrize("action,code", [("E5", "E5c"), ("E6", "E6c")])
def test_underhand_extension(action, code, motion):
    p, c, fps, events = motion
    # Force acute elbow angle without changing hand selection or ball events.
    p[45, 8] = [120, 130]
    r = judge(p, c, fps, action, events=events)
    assert any(e["code"] == code for e in r["errors"])
    assert r["verdict"] == "SAI"
    assert "palm_wrist" in r["quality"]["unknown"]


def test_hook_wrong_takeoff_uses_taxonomy(motion):
    p, c, fps, events = motion
    events["foot_contacts"][30:35] = [0, 1]
    r = judge(p, c, fps, "E9", events=events)
    assert any(e["code"] == "E9a" and e["evidence"]["rule"] == "takeoff_foot" for e in r["errors"])
    assert {"defender", "palm_wrist"} <= set(r["quality"]["unknown"])


def test_empty_missing_degenerate_and_invariance(motion):
    p, c, fps, events = motion
    for a, b in [(p[:0], c[:0]), (p * np.nan, c), (p, c * 0), (p * 0, c)]:
        r = judge(a, b, fps, "E4")
        assert r["verdict"] == "KHONG_DU_DU_LIEU"
        assert r["coverage"] == 0
        json.dumps(r, allow_nan=False)
    base = judge(p, c, fps, "E4", events=events)
    transformed = judge(p * 3 + [300, 200], c, fps, "E4", events=events)
    assert base["verdict"] == transformed["verdict"]
    assert base["quality"]["unknown"] == transformed["quality"]["unknown"]


@pytest.mark.parametrize("events", [{"gather_frame": -1}, {"release_frame": 1.5},
    {"gather_frame": 20, "release_frame": 10}, {"shooting_hand": "both"},
    {"foot_contacts": [[2, 0]]}, {"drive_direction": 0}])
def test_invalid_events(events, motion):
    p, c, fps, _ = motion
    with pytest.raises(ValueError):
        judge(p, c, fps, "E4", events=events)


def test_invalid_inputs():
    with pytest.raises(ValueError):
        judge(np.zeros((20, 33, 2)), np.ones((20, 33)), 30, "E4")
    with pytest.raises(ValueError):
        judge(np.zeros((20, 17, 2)), np.ones((20, 17)), 0, "E4")


def test_threshold_provenance():
    for entry in THRESHOLDS.values():
        assert set(entry) == {"value", "unit", "source"}
        assert entry["source"].startswith(("textbook: ", "heuristic - needs calibration"))


@pytest.mark.parametrize("name,action", [("s003", "E4"), ("s006", "E4"), ("s008", "E4"),
    ("s002", "E9"), ("s007", "E9"), ("s004", "E_TIP_IN"), ("s005", "E_DUNK")])
def test_real_clip_evidence(name, action):
    path = DATA / f"{name}_pose.npz"
    if not path.exists():
        pytest.skip("Optional local pose fixture unavailable")
    with np.load(path, allow_pickle=False) as d:
        r = judge(d["kp2d"], d["conf"], float(d["fps"]), action)
    json.dumps(r, allow_nan=False)
    if action == "E4":
        assert r["verdict"] == "DUNG", r
        assert r["quality"]["evaluable_P"] >= 3
        assert r["quality"]["total_P"] == 5  # true-release coordination is B, not pose
        assert r["quality"]["checks"]["thigh_lowering"]["tier"] == "B"
        assert r["quality"]["checks"]["thigh_lowering"]["status"] == "unknown"
        assert not r["errors"]
        assert r["quality"]["checks"]["step_count"]["status"] == "unknown"
    if action in CORE_CHECKS:
        assert r["quality"]["core_total"] == len(CORE_CHECKS[action])
    else:
        assert r["verdict"] == "KHONG_DU_DU_LIEU"
    print(name, action, r["verdict"], r["coverage"], r["errors"])



def test_e6_takeoff_uses_approach_side(motion):
    p, c, fps, ev = motion
    p[:, [5, 7, 9]] = p[:, [6, 8, 10]] * [-1, 1]
    ev["approach_side"] = "right"
    good = judge(p, c, fps, "E6", events=ev)
    assert good["verdict"] != "SAI", good
    assert good["quality"]["checks"]["takeoff_foot"]["status"] == "pass"
    ev["foot_contacts"][30:35] = [0, 1]
    bad = judge(p, c, fps, "E6", events=ev)
    assert bad["verdict"] == "SAI"
    assert any(e["code"] == "E6a" and e["evidence"]["rule"] == "takeoff_foot" for e in bad["errors"])
    ev.pop("approach_side")
    assert judge(p, c, fps, "E6", events=ev)["quality"]["checks"]["takeoff_foot"]["status"] == "unknown"


def test_e5_timing_has_textbook_code(motion):
    p, c, fps, ev = motion
    ev["release_frame"] = 36
    out = judge(p, c, fps, "E5", events=ev)
    assert out["verdict"] == "SAI"
    assert any(e["code"] == "E5_timing" and e["textbook_lines"] == [541] for e in out["errors"])


def test_release_and_ball_support_never_guessed(motion):
    p, c, fps, ev = motion
    p[:, 9, 0] -= 300
    ev.pop("release_frame")
    out = judge(p, c, fps, "E4", events=ev)
    # Supported pose posture remains useful when ball release is absent.
    assert out["verdict"] != "SAI"
    assert out["quality"]["checks"]["apex_timing"]["status"] == "unknown"
    assert out["quality"]["checks"]["catch_support"]["status"] == "unknown"


def test_e4_horizontal_thigh_and_lowering(motion):
    p, c, fps, ev = motion
    out = judge(p, c, fps, "E4", events=ev)
    assert out["quality"]["checks"]["knee_drive"]["status"] == "pass"
    assert out["quality"]["checks"]["thigh_lowering"]["status"] == "pass"
    p[38:, 14, 1] = p[38:, 12, 1] + 70
    out = judge(p, c, fps, "E4", events=ev)
    assert out["verdict"] == "SAI"
    assert any(e["evidence"]["rule"] == "thigh_lowering" for e in out["errors"])
    p[:, 14] = p[:, 12] + [0, 1]
    out = judge(p, c, fps, "E4", events=ev)
    assert out["quality"]["checks"]["knee_drive"]["status"] == "unknown"


@pytest.mark.parametrize("action", list(CORE_CHECKS))
def test_textbook_lines_on_checks_and_errors(action, motion):
    p, c, fps, ev = motion
    out = judge(p, c, fps, action, events=ev)
    for item in out["quality"]["checks"].values():
        assert "textbook_lines" in item
        if item["status"] != "unknown": assert item["textbook_lines"]
    for error in out["errors"]:
        assert error["textbook_lines"] == error["evidence"]["textbook_lines"]



def test_backward_lean_not_forward_rushing(motion):
    p, c, fps, ev = motion
    p[42:49, [5, 6], 0] -= 100
    out = judge(p, c, fps, "E4", events=ev)
    assert not any(e["evidence"]["rule"] == "lean" for e in out["errors"])
    ev.pop("approach_direction")
    out = judge(p, c, fps, "E4", events=ev)
    assert out["quality"]["checks"]["lean"]["status"] == "unknown"


@pytest.fixture
def pose_only_motion(motion):
    p, c, fps, _ = motion
    # Ankle plateaus depart at different times before a single supported hip peak.
    # Image y is downward; these are pose tracks, not supplied contact events.
    for ankle, lift in ((15,35),(16,25)):
        p[:lift, ankle, 1] = 450
        p[lift:46, ankle, 1] = np.linspace(450,350,46-lift)
        p[46:61, ankle, 1] = np.linspace(350,450,15)
        p[61:, ankle, 1] = 450
    return p,c,fps


@pytest.mark.parametrize("action", ["E4","E5","E6"])
def test_pose_only_core_and_perturbations(action, pose_only_motion):
    p,c,fps = pose_only_motion
    ev = {"shooting_hand":"right", "approach_side":"right"}
    if action == "E6":
        p[:,[5,7,9]] = p[:,[6,8,10]] * [-1,1]
    out = judge(p,c,fps,action,events=ev)
    assert out["verdict"] == "DUNG",out
    assert out["quality"]["total_P"] == 5
    if action == "E4":
        assert out["quality"]["checks"]["thigh_lowering"]["tier"] == "B"
        assert out["quality"]["checks"]["thigh_lowering"]["status"] == "unknown"
    assert out["quality"]["evaluable_P"] == 5
    assert out["metrics"]["pose_takeoff_foot"] == "left"
    assert "release_frame" not in out["metrics"]
    assert out["quality"]["checks"]["apex_timing"]["status"] == "unknown"
    bad = p.copy()
    bad[:,14,1] = bad[:,12,1] + 80
    result = judge(bad,c,fps,action,events=ev)
    assert result["verdict"] == "SAI", result
    assert any(e["code"] == action+"a" and e["evidence"]["rule"] == "knee_drive" for e in result["errors"])
    bad = p.copy()
    bad[:,[15,16],1] = bad[:,[16,15],1]
    result = judge(bad,c,fps,action,events=ev)
    assert result["verdict"] == "SAI",result
    assert any(e["code"] == action+"a" and e["evidence"]["rule"] == "takeoff_foot" for e in result["errors"])


def test_pose_only_landing_asymmetry(pose_only_motion):
    p,c,fps = pose_only_motion
    p[46:,16,1] -= 100
    out = judge(p,c,fps,"E4",events={"shooting_hand":"right"})
    assert out["verdict"] == "SAI",out
    assert any(e["code"] == "E4a" and e["evidence"]["rule"] == "landing" for e in out["errors"])


def test_pose_only_low_coverage_is_unknown(pose_only_motion):
    p,c,fps = pose_only_motion
    c[:,[7,8,9,10,13,14,15,16]] = 0
    out = judge(p,c,fps,"E4")
    assert out["verdict"] == "KHONG_DU_DU_LIEU"
    assert out["quality"]["total_P"] == 5 and out["quality"]["evaluable_P"] <= 1


def test_s006_ambiguous_stride_is_not_a_threshold_pass():
    path = DATA / "s006_pose.npz"
    if not path.exists(): pytest.skip("Optional local pose fixture unavailable")
    with np.load(path,allow_pickle=False) as d:
        out = judge(d["kp2d"],d["conf"],float(d["fps"]),"E4")
    assert out["quality"]["checks"]["knee_drive"]["status"] == "unknown"
    assert out["metrics"]["thigh_vertical_observed"] > THRESHOLDS["knee_parallel"]["value"]
    assert out["metrics"]["thigh_candidate_hip_reversal"] > THRESHOLDS["low_margin"]["value"]
