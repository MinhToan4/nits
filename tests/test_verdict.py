"""Decision semantics, fixed tier denominators and public judge integration."""
import importlib
import json
from pathlib import Path

import numpy as np
import pytest

from src.rules.verdict import THRESHOLDS, apply_verdict


def result(statuses):
    return dict(action="TEST", verdict="KHONG_DU_DU_LIEU", errors=[], metrics={},
                quality=dict(valid_frac=1.0, checks={
                    key: dict(status=status, **({"reason": "Missing input"} if status == "unknown" else {}))
                    for key, status in statuses.items()}))


def test_ball_hand_and_context_unknown_do_not_block_verdict_but_cap_evidence():
    tiers = dict(a="P", b="P", ball="B", hand="H", timing="R")
    out = apply_verdict(result(dict(a="pass", b="pass")), tiers, quality_ok=True)
    assert out["verdict"] == "DUNG"          # unknown B/H/R checks do not force abstention
    assert out["coverage"] == out["coverage_P"] == 1.0
    assert out["coverage_all"] == 2 / 5
    assert out["evidence_level"] == "thap"   # but 2 of 5 checks must never read as high evidence
    assert {item["tier"] for item in out["unchecked"]} == {"B", "H", "R"}
    assert "bóng" in out["message_vi"] and "bàn tay" in out["evidence_note_vi"]
    assert "2/2" in out["message_vi"]
    assert out["quality"]["core_total"] == 5


@pytest.mark.parametrize("tier", ["P", "B", "H", "R"])
def test_any_evaluated_core_failure_beats_quality_and_missing_pose(tier):
    out = apply_verdict(result(dict(fault="fail")), dict(fault=tier, missing="P"),
                        quality_ok=False, quality_reason="Unusable event")
    assert out["verdict"] == "SAI"


def test_quality_gate_and_minimum_are_independent_of_coverage():
    out = apply_verdict(result(dict(a="pass", b="pass")), dict(a="P", b="P"),
                        quality_ok=False, quality_reason="No supported action event")
    assert out["verdict"] == "KHONG_DU_DU_LIEU" and out["coverage_P"] == 1
    out = apply_verdict(result(dict(a="pass")), dict(a="P"), quality_ok=True)
    assert out["verdict"] == "KHONG_DU_DU_LIEU" and out["coverage_P"] == 1


def test_per_action_override_is_explicit_and_has_provenance():
    override = dict(min_evaluable_P=dict(value=1, unit="checks", source="heuristic - needs calibration"))
    out = apply_verdict(result(dict(a="pass")), dict(a="P"), quality_ok=True, overrides=override)
    assert out["verdict"] == "DUNG" and out["quality"]["min_evaluable_P"] == 1


@pytest.mark.parametrize("evaluated,total,verdict,level", [
    (0, 0, "KHONG_DU_DU_LIEU", "thap"),
    (0, 4, "KHONG_DU_DU_LIEU", "thap"),
    (2, 5, "KHONG_DU_DU_LIEU", "thap"),
    (2, 4, "DUNG", "thap"),
    (3, 5, "DUNG", "trung_binh"),
    (17, 20, "DUNG", "cao"),
])
def test_policy_boundaries_and_fixed_denominators(evaluated, total, verdict, level):
    tiers = {str(i): "P" for i in range(total)}
    out = apply_verdict(result({str(i): "pass" for i in range(evaluated)}), tiers, quality_ok=True)
    assert out["verdict"] == verdict
    assert out["evidence_level"] == level
    assert out["quality"]["total_P"] == total
    assert out["quality"]["evaluable_P"] == evaluated
    json.dumps(out, allow_nan=False)


def test_noncore_diagnostic_does_not_change_verdict_or_denominators():
    out = apply_verdict(result(dict(a="pass", b="pass", diagnostic="fail")),
                        dict(a="P", b="P"), quality_ok=True)
    assert out["verdict"] == "DUNG"
    assert out["quality"]["core_total"] == 2


@pytest.mark.parametrize("module,entry,action", [
    ("judge", "judge_e2_e3", "E2"), ("defense", "judge_defense", "G3"),
    ("dribble_move", "judge_dribble_move", "D1"),
    ("passing", "judge_passing", "C1"), ("layup", "judge_layup", "E4"),
])
@pytest.mark.parametrize("length", [0, 1, 2, 30])
def test_all_public_modules_return_shared_schema_on_nan_and_short_input(module, entry, action, length):
    mod = importlib.import_module("src.rules." + module)
    assert action in mod.SUPPORTED
    out = getattr(mod, entry)(np.full((length, 17, 2), np.nan), np.ones((length, 17)), 30, action)
    assert out["verdict"] == "KHONG_DU_DU_LIEU"
    assert out["coverage"] == out["coverage_P"] == out["coverage_all"] == 0
    assert all(item["tier"] in ("P", "B", "R", "H") and item["reason"] for item in out["unchecked"])
    assert out["quality"]["total_P"] > 0
    assert out["message_vi"] and out["evidence_note_vi"]
    json.dumps(out, allow_nan=False)


def test_shared_threshold_provenance():
    for entry in THRESHOLDS.values():
        assert set(entry) == {"value", "unit", "source"}
        assert entry["source"] == "heuristic - needs calibration"


@pytest.mark.parametrize("name", ["s003", "s006", "s008"])
def test_real_layups_have_useful_pose_coverage_without_invented_release(name):
    from src.rules.layup import judge_layup

    path = Path(__file__).resolve().parents[1] / "data/open/plos" / f"{name}_pose.npz"
    if not path.exists():
        pytest.skip("Optional local real pose fixture unavailable")
    with np.load(path, allow_pickle=False) as data:
        out = judge_layup(data["kp2d"], data["conf"], float(data["fps"]), "E4")
    assert out["verdict"] == "DUNG", out
    # Coordination with actual release needs ball evidence, not a pose prior.
    assert out["quality"]["total_P"] == 5
    assert out["quality"]["checks"]["thigh_lowering"]["tier"] == "B"
    assert out["quality"]["checks"]["thigh_lowering"]["status"] == "unknown"
    assert out["quality"]["evaluable_P"] >= 3
    assert out["coverage_P"] >= out["quality"]["coverage_P_threshold"]
    assert out["coverage_all"] < out["coverage_P"]
    checks = out["quality"]["checks"]
    assert all(checks[k]["status"] == "pass" for k in ("hang_time", "arm_raise", "landing"))
    assert checks["apex_timing"]["status"] == "unknown"
    assert checks["lean"]["status"] == "unknown"
    assert "release_frame" not in out["metrics"]
    assert checks["step_count"]["status"] == "unknown" and checks["step_count"]["tier"] == "B"
    assert {"B", "H", "R"} <= {item["tier"] for item in out["unchecked"]}
    assert out["errors"] == []
    json.dumps(out, allow_nan=False)


def test_real_layup_lowered_arm_fails_observable_apex_posture():
    from src.rules.layup import judge_layup

    path = Path(__file__).resolve().parents[1] / "data/open/plos/s003_pose.npz"
    if not path.exists():
        pytest.skip("Optional local real pose fixture unavailable")
    with np.load(path, allow_pickle=False) as data:
        p, c, fps = data["kp2d"].copy(), data["conf"].copy(), float(data["fps"])
    base = judge_layup(p, c, fps, "E4")
    assert base["verdict"] == "DUNG"
    apex = base["metrics"]["hip_apex_frame"]
    # The old test guessed release from a wrist peak and inferred a lean direction.
    # Lower both elbows/wrists over the apex neighbourhood, preserving the torso.
    a, b = max(0, apex - 10), min(len(p), apex + 11)
    for sh, el, wr in ((5,7,9),(6,8,10)):
        p[a:b, el, 1] = p[a:b, sh, 1] + 100
        p[a:b, wr, 1] = p[a:b, sh, 1] + 150
        c[a:b, [sh, el, wr]] = 1
    out = judge_layup(p, c, fps, "E4")
    assert out["verdict"] == "SAI", out
    assert any(error["code"] == "E4b" and error["evidence"]["rule"] == "arm_raise"
               for error in out["errors"])
