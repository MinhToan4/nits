"""Sensitivity on real correct exemplars, NOT classification accuracy.

Pytest prints the nine-clip sanity table (no network/model required).
"""
import json
from pathlib import Path

import numpy as np
import pytest

from src.rules.verdict import LIMIT as POLICY_LIMIT

from src.rules import judge
from src.rules.judge import CORE_CHECKS, LIMIT, THRESHOLDS


DATA = Path(__file__).resolve().parents[1] / "data/open/plos"
ACTIONS = {1: "E2", 2: "E9", 3: "E4", 4: "E_TIP_IN", 5: "E_DUNK",
           6: "E4", 7: "E9", 8: "E4", 9: "E3"}


def load(name):
    with np.load(DATA / f"{name}_pose.npz", allow_pickle=False) as data:
        return data["kp2d"].copy(), data["conf"].copy(), float(data["fps"])


@pytest.fixture(params=["s001", "s009"])
def clip(request):
    return load(request.param)


def changed(clip, kind):
    p, c, fps = clip
    p = p.copy()
    c = c.copy()
    base = judge(p, c, fps, "E3")
    scale = base["metrics"]["torso_px"]
    release = base["metrics"]["release_frame"]
    if kind == "low_elbow":
        elbow = 7 if base["metrics"]["shooting_arm"] == "left" else 8
        shoulder = elbow - 2
        # Lower the shooting elbow throughout preparation, preserve wrist/head.
        p[:release + 1, elbow, 1] = p[:release + 1, shoulder, 1] + scale
    elif kind == "dropped_wrist":
        # Severe bilateral dropped follow-through; keep right wrist distinguishable.
        # Both wrists change so arm selection cannot silently switch to guide hand.
        p[:, 9, 1] = np.maximum(p[:, 9, 1], p[:, 0, 1] + 0.7 * scale)
        p[:, 10, 1] = np.maximum(p[:, 10, 1], p[:, 0, 1] + 0.3 * scale)
    elif kind == "delay_arm":
        delay = round(0.4 * fps)
        source = np.maximum(0, np.arange(len(p)) - delay)
        # Delay both distal-arm trajectories, leaving the jump unchanged.
        for shoulder, elbow, wrist in ((5, 7, 9), (6, 8, 10)):
            for joint in (elbow, wrist):
                p[:, joint] = p[source, joint]
                c[:, joint] = c[source, joint]
    elif kind == "drift":
        # Translate every joint together: this preserves all internal angles.
        t = np.arange(len(p))
        begin = base["metrics"]["jump_start_frame"]
        drift = np.clip((t - begin) / max(1, release - begin), 0, 1) * 2.0 * scale
        p[:, :, 0] += drift[:, None]
    return p, c, fps


@pytest.mark.parametrize("action,name", [("E2", "s001"), ("E3", "s009")])
def test_real_exemplars_are_honest_and_serializable(action, name):
    p, c, fps = load(name)
    original = p.copy()
    result = judge(p, c, fps, action)
    assert result["verdict"] != "SAI"
    assert result["errors"] == []
    assert "wrist_flexion_ball" in result["quality"]["unknown"]
    assert 0 <= result["coverage"] <= 1
    assert result["quality"]["core_total"] == len(CORE_CHECKS[action])
    assert {item["rule"] for item in result["unchecked"]} == set(result["quality"]["unknown"])
    assert all(item["reason"] for item in result["unchecked"])
    assert "not full certainty" in result["quality"]["verdict_scope"]
    assert result["metrics"]["shooting_arm"] in ("left", "right")
    np.testing.assert_array_equal(p, original)
    json.dumps(result, allow_nan=False)


@pytest.mark.parametrize("kind,action,code,rule", [
    ("low_elbow", "E2", "E2b", "elbow_height"),

])
def test_synthetic_sensitivity(kind, action, code, rule):
    clip = load("s001")
    p, c, fps = clip
    assert judge(p, c, fps, action)["verdict"] != "SAI"
    p, c, fps = changed(clip, kind)
    result = judge(p, c, fps, action)
    assert result["verdict"] == "SAI", result
    assert any(e["code"] == code and e["evidence"]["rule"] == rule
               for e in result["errors"]), result


def test_missing_and_degenerate_data_abstain(clip):
    p, c, fps = clip
    for bad_p, bad_c in [(p, np.zeros_like(c)), (np.zeros_like(p), c),
                          (p[:2], c[:2]), (p * np.nan, c)]:
        r = judge(bad_p, bad_c, fps, "E2")
        assert r["verdict"] == "KHONG_DU_DU_LIEU" and not r["errors"]
        assert r["coverage"] == 0.0 and r["unchecked"]
        json.dumps(r, allow_nan=False)


def test_occlusion_at_release_abstains(clip):
    p, c, fps = clip
    r = judge(p, c, fps, "E2")
    release = r["metrics"]["release_frame"]
    c[max(0, release - 12):release + 12, [7, 8, 9, 10]] = 0
    r = judge(p, c, fps, "E2")
    assert r["verdict"] == "KHONG_DU_DU_LIEU" and not r["errors"]


def test_unobserved_other_arm_cannot_be_assumed_to_be_guide_hand(clip):
    p, c, fps = changed(clip, "low_elbow")
    base = judge(*clip[:2], fps, "E2")
    other = [8, 10] if base["metrics"]["shooting_arm"] == "left" else [7, 9]
    c = c.copy()
    c[:, other] = 0
    result = judge(p, c, fps, "E2")
    assert result["verdict"] == "KHONG_DU_DU_LIEU"
    assert "shooting_arm" in result["quality"]["unknown"]


def test_threshold_provenance():
    for entry in THRESHOLDS.values():
        assert set(entry) == {"value", "unit", "source"}
        assert entry["source"].startswith(("textbook: ", "heuristic - needs calibration"))


def test_partial_coverage_below_threshold_abstains(clip):
    p, c, fps = clip
    release = judge(p, c, fps, "E2")["metrics"]["release_frame"]
    c = c.copy()
    # No forehead during preparation; follow-through remains measurable.
    c[:release, 0] = 0
    c[:, [15, 16]] = 0
    # Preparation tuck is unavailable if the guide elbow is foreshortened.
    p = p.copy()
    p[:, 7] = p[:, 5]
    result = judge(p, c, fps, "E2")
    assert result["coverage"] < POLICY_LIMIT["coverage_P_threshold"]
    assert 0 < result["coverage"] < LIMIT["coverage_threshold"]
    assert result["verdict"] == "KHONG_DU_DU_LIEU"
    assert not result["errors"]
    assert "elbow_height" in {item["rule"] for item in result["unchecked"]}


def test_threshold_boundary_and_failure_precedence(monkeypatch):
    clip = load("s001")
    base = judge(*clip, "E2")
    monkeypatch.setitem(POLICY_LIMIT, "coverage_P_threshold", base["coverage"])
    assert judge(*clip, "E2")["verdict"] == "DUNG"
    monkeypatch.setitem(POLICY_LIMIT, "coverage_P_threshold", 1.0)
    assert judge(*clip, "E2")["verdict"] == "KHONG_DU_DU_LIEU"
    assert judge(*changed(clip, "low_elbow"), "E2")["verdict"] == "SAI"


@pytest.mark.parametrize("name,action,segment,frame,value", [
    ("s001", "E2", "6-8", 58, "0.15267"),

])
def test_real_chain_unknown_is_projected_arm_not_missing_legs(name, action, segment, frame, value):
    p, c, fps = load(name)
    result = judge(p, c, fps, action)
    start, release = (result["metrics"][key] for key in ("event_start_frame", "release_frame"))
    assert c[start:release + 1, 11:17].min() >= LIMIT["confidence"]
    reason = result["quality"]["checks"]["kinetic_chain"]["reason"]
    assert f"segment {segment}" in reason and f"frame {frame}" in reason and value in reason
    assert "Missing/low-confidence leg" not in reason
    if action == "E2":
        direction = result["quality"]["stance_direction"]
        assert direction["shoulder_width_torso"] == pytest.approx(0.56205, abs=1e-5)
        assert abs(direction["nose_offset_torso"]) < LIMIT["profile_nose_offset"]
        assert "No reliable profile direction" in result["quality"]["checks"]["stance"]["reason"]


def test_scale_translation_invariance(clip):
    p, c, fps = clip
    base = judge(p, c, fps, "E3")
    transformed = judge(p * 2.5 + [150, 80], c, fps, "E3")
    assert transformed["verdict"] == base["verdict"]
    assert transformed["metrics"]["release_frame"] == base["metrics"]["release_frame"]
    assert transformed["quality"]["unknown"] == base["quality"]["unknown"]
    assert transformed["metrics"]["hip_dx_torso"] == pytest.approx(base["metrics"]["hip_dx_torso"])


def test_bad_inputs():
    with pytest.raises(ValueError):
        judge(np.zeros((10, 33, 2)), np.ones((10, 33)), 30, "E2")
    with pytest.raises(ValueError):
        judge(np.zeros((10, 17, 2)), np.ones((10, 17)), 0, "E2")


def sanity_table():
    rows = []
    for number, action in ACTIONS.items():
        p, c, fps = load(f"s{number:03}")
        result = judge(p, c, fps, action)
        assert result["verdict"] == ("DUNG" if action in ("E2", "E3") else "KHONG_DU_DU_LIEU")
        if action not in ("E2", "E3"):
            assert result["unchecked"] == []
            assert result["quality"]["unsupported_action"] == "action not implemented"
        rows.append((f"s{number:03}", action, result["verdict"],
                     ",".join(e["code"] for e in result["errors"]) or "-",
                     f'{result["quality"]["valid_frac"]:.3f}',
                     f'{result["coverage"]:.3f}',
                     "; ".join(f'{item["rule"]}: {item["reason"]}' for item in result["unchecked"])))
    return rows


def test_all_nine_sanity(capsys):
    rows = sanity_table()
    assert len(rows) == 9
    with capsys.disabled():
        print("\nNine-clip sanity check - NOT an accuracy claim")
        print("clip | action | verdict | errors | valid_frac | coverage | unchecked")
        for row in rows:
            print(" | ".join(row))




@pytest.mark.parametrize("kind", ["dropped_wrist", "delay_arm", "drift"])
def test_sensor_limited_errors_are_never_invented(clip, kind):
    p, c, fps = changed(clip, kind)
    r = judge(p, c, fps, "E3" if kind != "dropped_wrist" else "E2")
    assert not {e["code"] for e in r["errors"]} & {"E2c", "E3a", "E3c"}
    assert r["quality"]["checks"]["wrist_flexion_ball"]["tier"] == "H"
    if kind != "dropped_wrist":
        assert r["quality"]["checks"]["apex_timing"]["status"] == "unknown"
        assert r["quality"]["checks"]["apex_timing"]["tier"] == "B"
        assert r["quality"]["checks"]["drift"]["tier"] == "R"


@pytest.mark.parametrize("sign", [-1, 1])
def test_translation_does_not_become_forward_lunge(sign):
    p, c, fps = load("s009")
    p[:, :, 0] += sign * np.linspace(0, 400, len(p))[:, None]
    r = judge(p, c, fps, "E3")
    assert not any(e["code"] == "E3c" for e in r["errors"])
    assert r["quality"]["checks"]["drift"]["status"] == "unknown"


@pytest.mark.parametrize("action,name", [("E2", "s001"), ("E3", "s009")])
def test_each_check_and_error_has_readable_source_lines(action, name):
    p, c, fps = changed(load(name), "low_elbow")
    r = judge(p, c, fps, action)
    source = (Path(__file__).resolve().parents[1] / "docs/source_text/giao_trinh_bong_ro.txt").read_bytes().decode("utf-8").split("\n")
    for item in list(r["quality"]["checks"].values()) + r["errors"] + r["unchecked"]:
        if item.get("status") in ("pass", "fail") or "code" in item: assert item["textbook_lines"]
        assert all(source[n - 1].strip() for n in item["textbook_lines"])
    assert "wrist_above_head" not in r["quality"]["checks"]
    if action == "E3":
        assert "release_extension" not in r["quality"]["checks"]


@pytest.mark.parametrize("delay_seconds", [-0.4, 0.4])
def test_early_and_late_arm_motion_are_not_true_release(delay_seconds):
    p, c, fps = load("s009")
    source = np.clip(np.arange(len(p)) - round(delay_seconds * fps), 0, len(p) - 1)
    p[:, [7, 8, 9, 10]] = p[source][:, [7, 8, 9, 10]]
    c[:, [7, 8, 9, 10]] = c[source][:, [7, 8, 9, 10]]
    r = judge(p, c, fps, "E3")
    assert not any(e["code"] == "E3a" for e in r["errors"])
    timing = r["quality"]["checks"]["apex_timing"]
    assert timing["status"] == "unknown" and "late only" in timing["reason"]
    if "wrist_event_apex_lag_s" in r["metrics"]:
        assert r["metrics"]["wrist_event_after_apex_tolerance"] == (r["metrics"]["wrist_event_apex_lag_s"] > LIMIT["apex_lag"])


def test_source_line_convention_matches_the_actual_subject():
    lines = (Path(__file__).resolve().parents[1] / "docs/source_text/giao_trinh_bong_ro.txt").read_bytes().decode("utf-8").split("\n")
    assert "Không gập được cổ tay" in lines[470]
    assert "thường muộn" in lines[495]
    assert "nghiêng thân người ra sau" in lines[502]
    assert "không cần duỗi tay" in lines[501]


def jump_skeleton(profile):
    t = np.arange(100)
    rise = np.exp(-((t - 50) / 10) ** 2)
    jump = 0.9 * np.exp(-((t - 50) / 4) ** 2)
    p = np.zeros((len(t), 17, 2))
    p[:, 0] = [0, 0.6]
    width = 0.1 if profile else 0.3
    for side, s, e, w, h, k, a in ((-1, 5, 7, 9, 11, 13, 15), (1, 6, 8, 10, 12, 14, 16)):
        p[:, s] = [side * width, 1]
        p[:, e, 0] = side * (width + 0.05 + 0.35 * rise)
        p[:, e, 1] = 1.6 - 0.95 * rise
        p[:, w, 0] = side * (0.2 + (width + 0.6) * rise)
        p[:, w, 1] = 1.3 - 1.1 * rise
        p[:, h] = [side * width, 2]
        p[:, k, 0] = side * width + (0.6 * (1 - rise) if profile else 0)
        p[:, k, 1] = 3
        p[:, a] = [side * width, 4]
    p[:, 9, 1] += 0.3
    p[:, :, 1] -= jump[:, None]
    return p * 100, np.ones((len(t), 17)), 30.0


@pytest.mark.parametrize("profile,rule", [(True, "prep_knees"), (False, "stance_width")])
def test_new_e3_preparation_checks_detect_the_right_direction(profile, rule):
    p, c, fps = jump_skeleton(profile)
    base = judge(p, c, fps, "E3")
    assert base["verdict"] == "DUNG", base
    if profile:
        p[:, 13, 0], p[:, 14, 0] = p[:, 11, 0], p[:, 12, 0]
    else:
        p[:, 15, 0], p[:, 16, 0] = -120, 120
    r = judge(p, c, fps, "E3")
    assert r["verdict"] == "SAI", r
    assert any(e["code"] == "E3_preparation" and e["evidence"]["rule"] == rule for e in r["errors"])


def test_e2_extension_has_its_own_code_not_a_wrist_code():
    p, c, fps = load("s001")
    base = judge(p, c, fps, "E2")
    event = base["metrics"]["release_frame"]
    scale = base["metrics"]["torso_px"]
    p[event - 4:event + 8, 8, 1] = p[event - 4:event + 8, 6, 1] + 0.4 * scale
    r = judge(p, c, fps, "E2")
    assert r["verdict"] == "SAI", r
    assert any(e["code"] == "E2_extension" for e in r["errors"]), r
    assert not any(e["code"] == "E2c" for e in r["errors"])
