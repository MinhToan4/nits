"""Window/gate regressions; synthetic sensitivity is not technique accuracy."""
import json
from pathlib import Path

import numpy as np
import pytest

from src.action_window import THRESHOLDS, select_action_window
from src.events import foot_events, foot_events_in_window
from src.rules.judge import judge as judge_shot
from src.rules.layup import judge as judge_layup
from tests.test_events import jump_scene
from tests.test_rules_e2 import jump_skeleton, load


def pad_pose(p, c, count):
    return (np.pad(p, ((count, count), (0, 0), (0, 0)), constant_values=np.nan),
            np.pad(c, ((count, count), (0, 0))))


def test_window_is_scale_translation_invariant_and_does_not_mutate():
    p, c, fps = jump_skeleton(False)
    before = p.copy()
    window = select_action_window(p, c, fps, "E3")
    other = select_action_window(p * 3 + [120, 80], c, fps, "E3")
    assert window["method"] == "primary_hip_apex"
    assert window["start_frame"] < window["anchor_frame"] < window["end_frame"]
    for key in ("start_frame", "anchor_frame", "end_frame", "method"):
        assert window[key] == other[key]
    np.testing.assert_array_equal(p, before)
    json.dumps(window, allow_nan=False)


@pytest.mark.parametrize("action", ["E2", "E3"])
def test_missing_clip_edges_do_not_gate_a_complete_shot(action):
    p, c, fps = jump_skeleton(False)
    baseline = judge_shot(p, c, fps, action, extras={"shooting_hand": "right"})
    pp, cc = pad_pose(p, c, 100)
    out = judge_shot(pp, cc, fps, action, extras={"shooting_hand": "right"})
    assert out["quality"]["quality_gate_passed"]
    assert out["verdict"] == baseline["verdict"]
    assert out["coverage_P"] == baseline["coverage_P"]
    assert out["metrics"]["release_frame"] == baseline["metrics"]["release_frame"] + 100
    assert out["quality"]["action_torso_valid_frac"] == 1
    assert out["metrics"]["torso_px"] == pytest.approx(100)
    json.dumps(out, allow_nan=False)


def test_guide_wrist_is_only_required_for_checks_that_use_it():
    p, c, fps = load("s001")
    c[:, 9] = 0
    out = judge_shot(p, c, fps, "E2", extras={"shooting_hand": "right"})
    checks = out["quality"]["checks"]
    assert checks["elbow_height"]["status"] == "pass"
    assert checks["release_extension"]["status"] == "pass"
    assert checks["prep_elbows"]["status"] == "unknown"
    assert "shot_window" not in checks
    assert judge_shot(p, c, fps, "E2")["verdict"] == "KHONG_DU_DU_LIEU"
    # A visible low shooting elbow remains an error with the guide wrist lost.
    p[:out["metrics"]["release_frame"]+1, 8, 1] = p[:out["metrics"]["release_frame"]+1, 6, 1] + 100
    bad = judge_shot(p, c, fps, "E2", extras={"shooting_hand": "right"})
    assert any(e["code"] == "E2b" and e["evidence"]["rule"] == "elbow_height" for e in bad["errors"])


def test_preparation_gap_does_not_discard_observed_extension():
    p, c, fps = load("s001")
    base = judge_shot(p, c, fps, "E2", extras={"shooting_hand": "right"})
    start = base["metrics"]["event_start_frame"]
    c[start:start+7, 10] = 0
    out = judge_shot(p, c, fps, "E2", extras={"shooting_hand": "right"})
    assert out["quality"]["checks"]["release_extension"]["status"] == "pass"
    assert out["quality"]["checks"]["elbow_height"]["status"] == "unknown"
    assert out["quality"]["checks"]["kinetic_chain"]["status"] == "unknown"
    assert not out["errors"]


def test_body_descent_uses_action_window_beyond_arm_followthrough():
    p, c, fps = jump_skeleton(False)
    # A broad body jump has barely descended during the arm follow-through.
    t = np.arange(len(p))
    narrow = .9 * np.exp(-((t - 50) / 4) ** 2)
    broad = .9 * np.exp(-((t - 50) / 11) ** 2)
    p[:, :, 1] += (narrow-broad)[:, None] * 100
    out = judge_shot(p, c, fps, "E3")
    assert out["verdict"] == "DUNG"
    assert out["metrics"]["jump_height_torso"] > .8
    assert out["quality"]["checks"]["apex_timing"]["status"] == "unknown"
    assert out["quality"]["checks"]["apex_timing"]["tier"] == "B"


def test_standing_shot_can_use_relative_wrist_apex():
    p, c, fps = jump_skeleton(False)
    t = np.arange(len(p))
    p[:, :, 1] += (.9 * np.exp(-((t - 50) / 4) ** 2))[:, None] * 100
    window = select_action_window(p, c, fps, "E2")
    assert window["method"] == "relative_wrist_apex"
    assert window["anchor_frame"] == 50
    # A standing movement never becomes evidence for an E3 jump.
    assert select_action_window(p, c, fps, "E3")["anchor_frame"] is None


def test_multiple_equal_actions_are_ambiguous():
    p, c, fps = jump_skeleton(False)
    pp, cc = np.concatenate([p, p]), np.concatenate([c, c])
    out = judge_shot(pp, cc, fps, "E3")
    assert out["verdict"] == "KHONG_DU_DU_LIEU"
    assert "Multiple similarly prominent" in out["metrics"]["action_window"]["reason"]
    assert out["coverage_P"] == 0


def test_local_event_normalization_and_original_frame_ids():
    p, c, feet, fc, fps = jump_scene(foot="left")
    baseline = foot_events(p, c, feet, fc, fps)
    pp, cc = pad_pose(p, c, 120)
    ff, fcc = pad_pose(feet, fc, 120)
    assert "torso" in foot_events(pp, cc, ff, fcc, fps)["reason"]
    window = select_action_window(pp, cc, fps, "E4")
    ev = foot_events_in_window(pp, cc, ff, fcc, fps, window)
    assert ev["primary_jump"]["takeoff_foot"] == "left"
    assert ev["primary_jump"]["hip_apex_frame"] == baseline["primary_jump"]["hip_apex_frame"] + 120
    assert ev["normalization_window"] == dict(start_frame=120, end_frame=240)
    assert np.isnan(ev["contacts"][:120]).all() and np.isnan(ev["contacts"][240:]).all()
    np.testing.assert_allclose(ev["contacts"][120:240], baseline["contacts"], equal_nan=True)
    out = judge_layup(pp, cc, fps, "E4", extras=dict(feet=ff, feet_conf=fcc, shooting_hand="right"))
    assert out["quality"]["quality_gate_passed"]
    assert out["quality"]["checks"]["takeoff_foot"]["status"] == "pass"
    assert "Insufficient confident torso" not in str(out["unchecked"])
    json.dumps(out, allow_nan=False)


def test_declared_layup_hand_reaches_pose_checks():
    p, c, _, _, fps = jump_scene(foot="left")
    out = judge_layup(p, c, fps, "E4", extras={"shooting_hand": "right"})
    assert out["metrics"]["shooting_hand"] == "right"
    assert out["quality"]["checks"]["arm_raise"]["status"] == "pass"


@pytest.mark.parametrize("kind", ["short", "nan", "zero_confidence", "occluded_apex"])
def test_unusable_pose_remains_unknown(kind):
    p, c, fps = jump_skeleton(False)
    if kind == "short":
        p, c = p[:2], c[:2]
    elif kind == "nan":
        p[:] = np.nan
    elif kind == "zero_confidence":
        c[:] = 0
    else:
        p[35:65] = np.nan
    out = judge_shot(p, c, fps, "E3")
    assert out["verdict"] == "KHONG_DU_DU_LIEU" and not out["errors"]
    json.dumps(out, allow_nan=False)


def test_cached_mural_pose_does_not_become_a_shooting_error():
    path = Path(__file__).resolve().parents[1] / "data/pose2_balanced/clips_E3_plos_pone_s009_jump_shot.ogv.pose2.npz"
    if not path.exists():
        pytest.skip("Optional cached public pose unavailable")
    with np.load(path, allow_pickle=False) as d:
        out = judge_shot(d["kp17"], d["conf17"], float(d["fps"]), "E3", extras={"shooting_hand": "right"})
    assert out["verdict"] == "KHONG_DU_DU_LIEU" and not out["errors"]
    assert "clip edge" in out["quality"]["checks"]["release"]["reason"]


def test_segmentation_threshold_provenance():
    for item in THRESHOLDS.values():
        assert set(item) == {"value", "unit", "source"}
        assert item["source"] == "heuristic - needs calibration"


def test_cached_layup_foot_abstention_reports_the_actual_cue_disagreement():
    path = Path(__file__).resolve().parents[1] / "data/pose2_balanced/clips_E4_plos_pone_s008_layup_run.ogv.pose2.npz"
    if not path.exists():
        pytest.skip("Optional cached public pose unavailable")
    with np.load(path, allow_pickle=False) as d:
        out = judge_layup(d["kp17"], d["conf17"], float(d["fps"]), "E4",
                          extras={k: d[k] for k in ("feet", "feet_conf")})
    ev = out["metrics"]["foot_events"]
    assert ev["boundary_max_disagreement_s"] > ev["boundary_tolerance_s"]
    assert out["quality"]["checks"]["takeoff_foot"]["status"] == "unknown"
    assert "Independent ball" in out["quality"]["checks"]["thigh_lowering"]["reason"]
    assert not out["errors"]
