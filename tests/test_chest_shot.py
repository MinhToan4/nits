"""E1 synthetic geometry sensitivity, not real-world accuracy validation."""
import json
from pathlib import Path

import numpy as np
import pytest

from src.rules.chest_shot import judge_chest_shot, THRESHOLDS


def base(profile=False):
    t = np.arange(100)
    rise = np.exp(-((t - 50) / 10) ** 2)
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
    return p * 100, np.ones((len(t), 17)), 30.0


@pytest.mark.parametrize("profile", [False, True])
def test_base_correct_is_not_sai(profile):
    p, c, fps = base(profile)
    before = p.copy()
    r = judge_chest_shot(p, c, fps, "E1")
    assert r["verdict"] == "DUNG", r
    assert not r["errors"]
    assert r["quality"]["checks"]["low_trajectory"]["tier"] == "B"
    assert r["quality"]["checks"]["wrist_fingers"]["tier"] == "H"
    assert r["coverage_all"] < r["coverage_P"]
    np.testing.assert_array_equal(p, before)
    json.dumps(r, allow_nan=False)


@pytest.mark.parametrize("kind,key", [("elbows", "prep_elbows"), ("stance", "stance_width"),
                                      ("extension", "release_extension"), ("knees", "prep_knees")])
def test_perturbation_flips_to_right_criterion(kind, key):
    p, c, fps = base(profile=kind == "knees")
    assert judge_chest_shot(p, c, fps)["verdict"] == "DUNG"
    if kind == "elbows":
        p[:38, 7, 0], p[:38, 8, 0] = -120, 120
    elif kind == "stance":
        p[:, 15, 0], p[:, 16, 0] = -120, 120
    elif kind == "extension":
        p[42:62, 7, 1], p[42:62, 8, 1] = 160, 160
    else:
        p[:, 13, 0], p[:, 14, 0] = p[:, 11, 0], p[:, 12, 0]
    r = judge_chest_shot(p, c, fps)
    assert r["verdict"] == "SAI", r
    assert any(e["code"] == "E1_" + key for e in r["errors"]), r
    assert not {e["code"] for e in r["errors"]} & {"E1a", "E1b", "E1c"}


@pytest.mark.parametrize("length", [0, 1, 2, 30, 100])
def test_nan_short_empty_never_crash(length):
    r = judge_chest_shot(np.full((length, 17, 2), np.nan), np.ones((length, 17)), 30)
    assert r["verdict"] == "KHONG_DU_DU_LIEU"
    assert r["coverage"] == 0
    json.dumps(r, allow_nan=False)


def test_low_coverage_missing_other_arm_and_foreshortening():
    p, c, fps = base()
    c[:, 8] = 0
    assert judge_chest_shot(p, c, fps)["verdict"] == "KHONG_DU_DU_LIEU"
    p, c, fps = base()
    c[:, [15, 16]] = 0
    p[:, 7], p[:, 8] = p[:, 5], p[:, 6]
    r = judge_chest_shot(p, c, fps)
    assert r["verdict"] == "KHONG_DU_DU_LIEU"
    assert r["coverage"] < r["quality"]["coverage_threshold"]
    assert not r["errors"]


def test_motion_scale_invariance_and_long_occlusion():
    p, c, fps = base()
    original = judge_chest_shot(p, c, fps)
    r = judge_chest_shot(p * 2.5 + [200, 300], c, fps)
    assert r["verdict"] == original["verdict"]
    assert r["coverage"] == original["coverage"]
    c[38:65, [7, 8, 9, 10]] = 0
    assert judge_chest_shot(p, c, fps)["verdict"] == "KHONG_DU_DU_LIEU"


def test_sources_and_thresholds():
    r = judge_chest_shot(*base())
    source = (Path(__file__).resolve().parents[1] / "docs/source_text/giao_trinh_bong_ro.txt").read_bytes().decode("utf-8").split("\n")
    for item in list(r["quality"]["checks"].values()) + r["unchecked"]:
        assert item["textbook_lines"]
        assert all(source[n - 1].strip() for n in item["textbook_lines"])
    for entry in THRESHOLDS.values():
        assert set(entry) == {"value", "unit", "source"}
        assert entry["source"] == "heuristic - needs calibration"
