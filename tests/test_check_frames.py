"""Every evaluated (pass/fail) check carries the frame it was measured at.

Without it, feedback ordering and the skeleton overlay (src/visual.py) silently do nothing.
"""
from pathlib import Path

import numpy as np
import pytest

from src.rules import judge
from src.rules import dribble_move, layup

DATA = Path(__file__).resolve().parents[1] / "data/open/plos"


def load(name):
    with np.load(DATA / f"{name}_pose.npz", allow_pickle=False) as data:
        return data["kp2d"].copy(), data["conf"].copy(), float(data["fps"])


def evaluated(result):
    return {k: v for k, v in result["quality"]["checks"].items() if v.get("status") in ("pass", "fail")}


def assert_frames(result, n):
    checks = evaluated(result)
    assert checks, "fixture evaluates nothing; the test would be vacuous"
    for key, item in checks.items():
        assert isinstance(item.get("frame"), int), key
        assert 0 <= item["frame"] < n, key


@pytest.mark.parametrize("name, action", [("s001", "E2"), ("s009", "E3")])
def test_shot_checks_have_frames(name, action):
    p, c, fps = load(name)
    assert_frames(judge(p, c, fps, action), len(p))


def test_layup_checks_have_frames():
    p, c, fps = load("s003")
    assert_frames(layup.judge(p, c, fps, "E4"), len(p))


def test_dribble_checks_have_frames():
    from tests.test_rules_dribble_move import dribble
    p, c, fps = dribble()
    assert_frames(dribble_move.judge(p, c, fps, "D1"), len(p))
