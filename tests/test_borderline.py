"""Near-threshold band: angles inside the 2D measurement-error band are neither pass nor fail."""
from pathlib import Path

import numpy as np
import yaml

from src.feedback import build_feedback
from src.rules.borderline import BANDS, EXCLUDED, STRAIGHT_CEILING, near_threshold
from src.rules import judge
from src.scoring import score_result

RULES = Path(__file__).resolve().parents[1] / "src/rules"
DATA = Path(__file__).resolve().parents[1] / "data/open/plos"


def degree_thresholds(node, path=""):
    if isinstance(node, dict):
        if node.get("unit") == "degree" and "value" in node:
            yield path.split("/")[-1]
        for k, v in node.items():
            yield from degree_thresholds(v, f"{path}/{k}")


def test_every_absolute_angle_threshold_has_a_band_or_is_excluded():
    files = ["thresholds.yaml", "layup_thresholds.yaml", "dribble_move_thresholds.yaml",
             "chest_shot_thresholds.yaml", "passing_thresholds.yaml", "defense_thresholds.yaml"]
    names = {n for f in files for n in degree_thresholds(yaml.safe_load((RULES / f).read_text(encoding="utf-8")))}
    assert names, "no degree thresholds found: the scan is broken"
    assert names - set(BANDS) - EXCLUDED == set()


def test_band_edges_and_straight_ceiling():
    assert near_threshold(140.0, "release_angle", 145.0)["band"] == 10.0
    assert near_threshold(134.9, "release_angle", 145.0) is None
    assert near_threshold(168.0, "prep_knee_max", 170.0) is not None
    assert near_threshold(STRAIGHT_CEILING, "knee_high", 175.0) is None      # locked-straight knee stays gradable
    assert near_threshold(20.0, "stance_width_tolerance", 20.0) is None      # non-angle thresholds: no band


def test_judge_marks_release_extension_near_threshold(monkeypatch):
    with np.load(DATA / "s001_pose.npz") as d:
        p, c, fps = d["kp2d"].copy(), d["conf"].copy(), float(d["fps"])
    base = judge(p, c, fps, "E2")["quality"]["checks"]["release_extension"]
    assert base["status"] == "pass"
    # The real clip is fully extended (~179 deg, graded normally above the straight ceiling); lift the ceiling
    # and move the limit next to the measured value to exercise the band through the real rule path.
    monkeypatch.setattr("src.rules.borderline.STRAIGHT_CEILING", 999.0)
    import importlib
    jm = importlib.import_module("src.rules.judge")      # the module (src.rules.judge is also a function name)
    old = jm.LIMIT["release_angle"], jm.THRESHOLDS["release_angle"]["value"]
    try:
        jm.LIMIT["release_angle"] = jm.THRESHOLDS["release_angle"]["value"] = base["value"] + 3.0
        r = judge(p, c, fps, "E2")
    finally:
        jm.LIMIT["release_angle"], jm.THRESHOLDS["release_angle"]["value"] = old
    item = r["quality"]["checks"]["release_extension"]
    assert item["status"] == "unknown" and item["near_threshold"]["band"] == 10.0
    assert not any(e["evidence"]["rule"] == "release_extension" for e in r["errors"])


def test_score_and_feedback_treat_near_threshold_honestly():
    near = dict(value=168.0, threshold=170.0, band=7.0, unit="degree", threshold_name="prep_knee_max")
    result = dict(action="E3", verdict="DUNG", errors=[], quality=dict(checks=dict(
        prep_knees=dict(status="unknown", core=True, tier="P", value=168.0, frame=12, near_threshold=near,
                        reason="Near threshold"),
        stance_width=dict(status="pass", core=True, tier="P", value=1.0, frame=3))))
    score_result(result)
    crit = {c["id"]: c for c in result["criteria"]}
    assert crit["prep_knees"]["status"] == "near_threshold" and crit["prep_knees"]["s"] is None
    assert result["score"]["n_evaluated"] == 1
    fb = build_feedback(result)
    assert fb["primary"] is None
    assert len(fb["near_threshold"]) == 1 and "168°" in fb["near_threshold"][0]["text_vi"]
    assert not any("Quay" in t for t in fb["recapture_tips"])     # measured: not a re-record problem


def test_fully_extended_arm_is_still_graded():
    with np.load(DATA / "s001_pose.npz") as d:
        r = judge(d["kp2d"], d["conf"], float(d["fps"]), "E2")
    item = r["quality"]["checks"]["release_extension"]
    assert item["value"] >= STRAIGHT_CEILING and item["status"] == "pass"
