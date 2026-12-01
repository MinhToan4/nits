"""Pose-proxy sensitivity tests; real exemplars are not an accuracy dataset."""
import json
from pathlib import Path

import numpy as np
import pytest

from src.rules.verdict import LIMIT as POLICY_LIMIT

from src.rules.dribble_move import CORE_CHECKS, LIMIT, THRESHOLDS, judge


def pose(n=90):
    # L=100 pixels, a profile head, bent knees, an outward bent free arm.
    joints = np.array([[25, -135], [20, -140], [30, -140], [0, -150], [0, -150],
                       [-15, -100], [15, -100], [-45, -60], [35, -50],
                       [-70, -20], [45, 0], [-15, 0], [15, 0],
                       [-45, 55], [45, 55], [-15, 110], [15, 110]], float)
    return np.tile(joints, (n, 1, 1)), np.ones((n, 17)), 30.


def dribble(*, moving=False, high=True):
    p, c, fps = pose()
    t = np.arange(len(p)) / fps
    p[:, 10, 1] = (-25 if high else 35) + 25*np.sin(2*np.pi*2*t)
    if moving:
        p[:, :, 0] += (100*t)[:, None]
    return p, c, fps


def running(backward=False, frontal=False):
    p, c, fps = pose()
    t = np.arange(len(p))/fps
    p[:, :, 0] += ((-100 if backward else 100)*t)[:, None]
    for j, sign in ((15, 1), (16, -1)):
        p[:, j, 0] += sign*30*np.sin(2*np.pi*2*t)
    for sh, el, wr in ((5, 7, 9), (6, 8, 10)):
        p[:, el] = p[:, sh] + [-30, 40]
        p[:, wr] = p[:, sh] + [10, 20]
    if frontal:
        mid = p[:, [5, 6]].mean(1)
        p[:, 5] = mid+[-40, 0]
        p[:, 6] = mid+[40, 0]
    return p, c, fps


def stopping(jump=False):
    p, c, fps = pose(120)
    t = np.arange(len(p))
    # Steady approach followed by a stable stop.
    dx = np.minimum(t, 60)*3.
    p[:, :, 0] += dx[:, None]
    if jump:
        lift = np.where((t >= 42) & (t <= 60), 35*np.sin(np.pi*np.clip((t-42)/18, 0, 1)), 0)
        p[:, :, 1] -= lift[:, None]
    else:
        # The left ankle settles ahead of the trailing foot and torso.
        p[:, 15, 0] = -15 + np.minimum(t, 48)*3.
    return p, c, fps


def pivot():
    p, c, fps = pose()
    t = np.linspace(0, 1, len(p))
    theta = t*np.pi/3
    for j, sign in ((5, -1), (6, 1)):
        p[:, j, 0] = sign*20*np.cos(theta)
        p[:, j, 1] = -100+sign*20*np.sin(theta)
    p[:, 16, 0] += 50*t
    return p, c, fps


@pytest.mark.parametrize("moving", [False, True])
@pytest.mark.parametrize("high", [False, True])
def test_dribble_variants(moving, high):
    r = judge(*dribble(moving=moving, high=high), "D1")
    assert r["verdict"] == "DUNG", r
    assert r["metrics"]["movement_proxy"] == ("moving" if moving else "in_place")
    assert r["metrics"]["height_proxy"] == ("high" if high else "low")
    assert {"ball_position", "wrist_stiffness", "ball_control"} <= set(r["quality"]["unknown"])


@pytest.mark.parametrize("kind,code", [("knees", "D1_knee_flexion"), ("free_arm", "D1e")])
def test_dribble_faults(kind, code):
    p, c, fps = dribble()
    assert judge(p, c, fps, "D1")["verdict"] == "DUNG"
    if kind == "head":
        p[:, 0, 1] = -115
    elif kind == "knees":
        p[:, 13] = (p[:, 11]+p[:, 15])/2
        p[:, 14] = (p[:, 12]+p[:, 16])/2
    else:
        p[:, 7] = [-15, -50]
        p[:, 9] = [-15, 0]
    r = judge(p, c, fps, "D1")
    assert r["verdict"] == "SAI", r
    assert code in [e["code"] for e in r["errors"]]


def test_d2_crossing_is_candidate_and_depth_stays_unknown():
    p, c, fps = dribble()
    t = np.arange(len(p))/fps
    p[:, 9, 1] = -25+25*np.sin(2*np.pi*2*t+np.pi)
    p[:, 9, 0] = 45*np.cos(2*np.pi*t)
    p[:, 10, 0] = -45*np.cos(2*np.pi*t)
    r = judge(p, c, fps, "D2")
    assert r["verdict"] == "DUNG", r
    assert r["quality"]["checks"]["hand_change"]["status"] == "pass"
    assert "change_subtype" in r["quality"]["unknown"]
    p[:, 9, 0], p[:, 10, 0] = -45, 45
    assert judge(p, c, fps, "D2")["verdict"] == "KHONG_DU_DU_LIEU"


@pytest.mark.parametrize("action,kwargs", [("A1", {}), ("A3", {"backward": True}),
                                            ("A4", {"frontal": True})])
def test_running_actions(action, kwargs):
    r = judge(*running(**kwargs), action)
    assert r["verdict"] == "DUNG", r
    if action == "A4":
        assert "foot_direction" in r["quality"]["unknown"]


@pytest.mark.parametrize("kind,code", [("shoulders", "A1a")])
def test_run_faults(kind, code):
    p, c, fps = running()
    if kind == "head":
        p[:, 0, 1] = -115
    else:
        p[:, [3, 4], 1] = -110
        p[:, 3, 0] = p[:, 5, 0]
        p[:, 4, 0] = p[:, 6, 0]
        p[:, 0, 1] = -120
    r = judge(p, c, fps, "A1")
    assert code in [e["code"] for e in r["errors"]], r


def test_backward_requires_facing_evidence():
    p, c, fps = running()
    assert judge(p, c, fps, "A3")["verdict"] == "KHONG_DU_DU_LIEU"
    p, c, fps = running(backward=True)
    c[:, [0, 3, 4]] = 0
    assert judge(p, c, fps, "A3")["verdict"] == "KHONG_DU_DU_LIEU"


def test_direction_change_and_straight_run_abstention():
    p, c, fps = pose(120)
    t = np.arange(len(p))/fps
    p[:, :, 0] += (70*(t-2)**2)[:, None]
    r = judge(p, c, fps, "A5")
    assert r["verdict"] == "DUNG", r
    assert abs(r["metrics"]["turn_frame"]-60) <= 2
    assert judge(*running(), "A5")["verdict"] == "KHONG_DU_DU_LIEU"


def test_turn_without_slowing_flags_rhythm():
    p, c, fps = pose(120)
    theta = np.linspace(0, np.pi, len(p))
    # Constant-speed image-plane semicircle: x reverses without slowing.
    p[:, :, 0] += (200*np.sin(theta))[:, None]
    p[:, :, 1] += (200*np.cos(theta))[:, None]
    r = judge(p, c, fps, "A5")
    assert any(e["code"] == "A5a" for e in r["errors"]), r


@pytest.mark.parametrize("action,factory", [("A1", running), ("A3", lambda: running(backward=True)),
                                            ("A4", lambda: running(frontal=True)),
                                            ("A8", stopping), ("A9", lambda: stopping(True)),
                                            ("A10", pivot), ("D1", dribble)])
def test_all_positive_outputs_are_json_and_inputs_unchanged(action, factory):
    p, c, fps = factory()
    original, scores = p.copy(), c.copy()
    r = judge(p, c, fps, action)
    json.dumps(r, allow_nan=False)
    np.testing.assert_array_equal(p, original)
    np.testing.assert_array_equal(c, scores)
    assert r["verdict"] == "DUNG", r


def test_stop_events_cannot_be_interchanged():
    assert judge(*stopping(), "A9")["verdict"] == "KHONG_DU_DU_LIEU"
    assert judge(*stopping(True), "A8")["verdict"] == "KHONG_DU_DU_LIEU"


@pytest.mark.parametrize("action,jump", [("A8", False), ("A9", True)])
def test_stops_and_high_stance(action, jump):
    p, c, fps = stopping(jump)
    r = judge(p, c, fps, action)
    assert r["verdict"] == "DUNG", r
    assert "travelling" in r["quality"]["unknown"]
    for h, k, a in ((11, 13, 15), (12, 14, 16)):
        p[:, k] = (p[:, h]+p[:, a])/2
    r = judge(p, c, fps, action)
    assert r["verdict"] == "SAI", r
    assert any(e["evidence"]["rule"] == "knee_flexion" for e in r["errors"])


@pytest.mark.parametrize("action,jump", [("A8", False), ("A9", True)])
def test_stop_balance_fault(action, jump):
    p, c, fps = stopping(jump)
    p[:, 15:17, 0] -= 150
    r = judge(p, c, fps, action)
    assert r["verdict"] == "SAI", r
    assert any(e["evidence"]["rule"] == "balance" for e in r["errors"])


def test_pivot_bobbing_and_drift_tiers():
    p, c, fps = pivot()
    base = judge(p, c, fps, "A10")
    assert base["verdict"] == "DUNG", base
    assert "pivot_foot_drift" in base["quality"]["unknown"]
    t = np.linspace(0, 1, len(p))
    p[:, 11:13, 1] += (40*np.sin(2*np.pi*t))[:, None]
    r = judge(p, c, fps, "A10")
    assert any(e["evidence"]["rule"] == "bobbing" for e in r["errors"])
    p, c, fps = pivot()
    p[:, 15, 0] += 30*t
    assert "pivot_foot_drift" in judge(p, c, fps, "A10")["quality"]["unknown"]
    r = judge(p, c, fps, "A10", tier="R", pivot_foot="left")
    assert any(e["code"] == "A10a" for e in r["errors"])


@pytest.mark.parametrize("action", list(CORE_CHECKS))
def test_static_and_missing_data_never_pass(action):
    p, c, fps = pose()
    for bp, bc in [(p, c), (p, c*0), (p*0, c), (p*np.nan, c), (p[:2], c[:2])]:
        r = judge(bp, bc, fps, action)
        assert r["verdict"] == "KHONG_DU_DU_LIEU", r
        assert not r["errors"]
        json.dumps(r, allow_nan=False)


def test_long_gaps_abstain_short_gaps_interpolate():
    p, c, fps = running()
    c[40:42, [11, 12]] = 0
    assert judge(p, c, fps, "A1")["verdict"] == "DUNG"
    c[30:60, [11, 12]] = 0
    r = judge(p, c, fps, "A1")
    assert r["verdict"] == "KHONG_DU_DU_LIEU"


def test_real_dribble_segment_and_runups(capsys):
    data = Path(__file__).resolve().parents[1]/"data/open/plos"
    rows = []
    for name, action, segment in [("s009", "D1", None), ("s009", "D1", (18, 65)),
                                  ("s003", "A1", (10, 60)), ("s006", "A1", (0, 40)),
                                  ("s008", "A1", (5, 40))]:
        with np.load(data/f"{name}_pose.npz", allow_pickle=False) as d:
            p, c, fps = d["kp2d"].copy(), d["conf"].copy(), float(d["fps"])
        original = p.copy()
        r = judge(p, c, fps, action, segment=segment)
        np.testing.assert_array_equal(p, original)
        json.dumps(r, allow_nan=False)
        assert not r["errors"], r
        if name == "s009":
            assert r["verdict"] != "SAI"
            assert r["metrics"]["segment_frames"][1] <= 81
            assert max(r["metrics"]["wrist_cycle_frames"]) < 65
        rows.append((name, segment, r["verdict"], r["coverage"], r["quality"]["unknown"]))
    with capsys.disabled():
        print("\nReal dribble/run-up sanity (not classification accuracy):", rows)


def test_invariance_and_original_frame_evidence():
    p, c, fps = dribble(moving=True)
    p[:, 13] = (p[:, 11] + p[:, 15]) / 2
    p[:, 14] = (p[:, 12] + p[:, 16]) / 2
    r = judge(p, c, fps, "D1", segment=(10, 80))
    transformed = judge(p*2.5+[200, 90], c, fps, "D1", segment=(10, 80))
    assert r["verdict"] == transformed["verdict"] == "SAI"
    for name, check in r["quality"]["checks"].items():
        other = transformed["quality"]["checks"][name]
        assert check["status"] == other["status"]
        if "value" in check:
            assert check["value"] == pytest.approx(other["value"])
    assert all(10 <= e["frame"] < 80 for e in r["errors"])


def test_thresholds_coverage_and_validation(monkeypatch):
    for entry in THRESHOLDS.values():
        assert set(entry) == {"value", "unit", "source"}
        assert entry["source"].startswith(("heuristic - needs calibration", "textbook: "))
    p, c, fps = dribble()
    base = judge(p, c, fps, "D1")
    monkeypatch.setitem(POLICY_LIMIT, "coverage_P_threshold", base["coverage"])
    assert judge(p, c, fps, "D1")["verdict"] == "DUNG"
    monkeypatch.setitem(POLICY_LIMIT, "coverage_P_threshold", 1.1)
    assert judge(p, c, fps, "D1")["verdict"] == "KHONG_DU_DU_LIEU"
    p[:, 7] = [-15, -50]
    p[:, 9] = [-15, 0]
    assert judge(p, c, fps, "D1")["verdict"] == "SAI"
    for bad_fps in (0, -1, np.nan, np.inf):
        with pytest.raises(ValueError):
            judge(p, c, bad_fps, "D1")
    for segment in ((-1, 20), (0, 1000), (10, 10), (1.5, 20)):
        with pytest.raises(ValueError):
            judge(p, c, fps, "D1", segment=segment)
    with pytest.raises(ValueError):
        judge(p[:, :16], c[:, :16], fps, "D1")
    assert judge(p, c, fps, "E9")["coverage"] == 0


@pytest.mark.parametrize("action", ["A0", "A2", "A6", "A7", "D3"])
def test_new_actions_insufficient_data(action):
    for n in (0, 1, 3, 90):
        p, c, fps = pose(n)
        p[:] = np.nan
        out = judge(p, c, fps, action)
        assert out["verdict"] == "KHONG_DU_DU_LIEU"
        json.dumps(out, allow_nan=False)


def jump_motion(action="A6"):
    p, c, fps = pose()
    contacts = np.ones((len(p), 2))
    contacts[30:55] = 0
    if action == "A7": contacts[25:30, 1] = 0
    t = np.arange(len(p))
    rise = np.where((t >= 30) & (t <= 55), 45*np.sin(np.pi*np.clip((t-30)/25, 0, 1)), 0)
    p[:, :, 1] -= rise[:, None]
    arm = np.clip((t-20)/15, 0, 1) * 120
    p[:, [9, 10], 1] -= arm[:, None]
    if action == "A7": p[30:55, 14, 1] -= 40
    return p, c, fps, dict(foot_contacts=contacts, foot_contacts_reliable=True)


@pytest.mark.parametrize("action", ["A6", "A7"])
def test_jump_base_and_faults(action):
    p, c, fps, ev = jump_motion(action)
    out = judge(p, c, fps, action, events=ev)
    assert out["verdict"] != "SAI", out
    assert out["quality"]["checks"]["arm_swing"]["status"] == "pass"
    p[:, [9, 10], 1] += (np.clip((np.arange(len(p))-20)/15, 0, 1)*120)[:, None]
    out = judge(p, c, fps, action, events=ev)
    assert out["verdict"] == "SAI"
    assert any(e["code"] == action + "_arm_swing" for e in out["errors"])
    p, c, fps, ev = jump_motion(action)
    for h, k, ankle in ((11, 13, 15), (12, 14, 16)):
        p[55:, k] = (p[55:, h] + p[55:, ankle])/2
    out = judge(p, c, fps, action, events=ev)
    assert out["verdict"] == "SAI"
    assert any(e["evidence"]["rule"] == "landing_flexion" for e in out["errors"])
    assert judge(p, c, fps, action)["verdict"] == "KHONG_DU_DU_LIEU"


def test_walking_knees_and_speed_change():
    p, c, fps = running()
    assert judge(p, c, fps, "A0")["verdict"] != "SAI"
    for h, k, ankle in ((11, 13, 15), (12, 14, 16)):
        p[:, k] = (p[:, h]+p[:, ankle])/2
    out = judge(p, c, fps, "A0")
    assert out["verdict"] == "SAI"
    assert any(e["code"] == "A0_knee_flexion" for e in out["errors"])
    p, c, fps = running()
    t = np.arange(len(p))/fps
    p[:, :, 0] += (50*t*t)[:, None]
    for action in ("A2", "D3"):
        out = judge(p, c, fps, action)
        assert out["verdict"] != "SAI", out
        assert out["quality"]["checks"]["speed_change"]["status"] == "pass"
    assert judge(p, c, fps, "D3")["quality"]["checks"]["bounce_speed_relation"]["status"] == "unknown"


def test_d1_elbow_pivot_requires_independent_hand_and_gaze_is_unknown():
    p, c, fps = dribble()
    p[:, 0, 1] = -115
    out = judge(p, c, fps, "D1")
    assert out["quality"]["checks"]["head_pitch"]["status"] == "unknown"
    assert out["quality"]["checks"]["elbow_pivot"]["status"] == "unknown"
    p[:, 8, 0] += np.linspace(0, 160, len(p))
    out = judge(p, c, fps, "D1", events={"dribbling_hand": "right"})
    assert any(e["code"] == "D1_elbow_pivot" for e in out["errors"])


@pytest.mark.parametrize("action", list(CORE_CHECKS))
def test_all_checks_trace_to_current_textbook(action):
    p, c, fps = running()
    out = judge(p, c, fps, action)
    for item in out["quality"]["checks"].values():
        assert "textbook_lines" in item
        if item["status"] != "unknown": assert item["textbook_lines"]
    for error in out["errors"]:
        assert error["textbook_lines"] == error["evidence"]["textbook_lines"]



def test_a2_slowing_lean_direction_and_d3_ball_abstention():
    p, c, fps = running()
    t = np.arange(len(p))/fps
    # Slow along positive image x; a backward lean is correct for this phase.
    p[:, :, 0] += (150*t - 35*t*t)[:, None]
    p[:, [5, 6], 0] -= 15
    out = judge(p, c, fps, "A2")
    assert out["verdict"] != "SAI", out
    assert out["quality"]["checks"]["deceleration_lean"]["status"] == "pass"
    p[:, [5, 6], 0] += 50
    out = judge(p, c, fps, "A2")
    assert out["verdict"] == "SAI"
    assert any(e["code"] == "A2b" for e in out["errors"])
    out = judge(p, c, fps, "D3")
    assert out["verdict"] == "KHONG_DU_DU_LIEU"
    assert any(x["check"] == "bounce_speed_relation" and x["tier"] == "B" for x in out["unchecked"])


def test_a2_first_acceleration_steps_with_external_contacts():
    p, c, fps = running()
    contacts = np.zeros((len(p), 2))
    frames = [5, 20, 30, 38, 46, 54, 62]
    for i, t in enumerate(frames):
        side = i % 2
        contacts[t:t+3, side] = 1
        p[max(0,t-2):t+3, 15+side, 0] = (0 if i == 0 else 200 + (i-1)*100)
    ev = dict(foot_contacts=contacts, foot_contacts_reliable=True, speed_change_frame=30)
    out = judge(p, c, fps, "A2", events=ev)
    assert out["quality"]["checks"]["initial_steps"]["status"] == "pass", out
    p[36:41, 16, 0] += 500
    out = judge(p, c, fps, "A2", events=ev)
    assert out["verdict"] == "SAI"
    assert any(e["code"] == "A2a" for e in out["errors"])
