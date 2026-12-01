"""A declared shooting hand resolves the ambiguous-wrist abstention (E2/E3); an undeclared run is unchanged."""
from pathlib import Path

import pytest

from src.judge_video import judge_video

NPZ = Path(__file__).resolve().parents[1] / "data/pose2_balanced/clips_E2_plos_pone_s001_set_shot.ogv.pose2.npz"


@pytest.mark.skipif(not NPZ.exists(), reason="pose cache not present")
def test_declared_hand_changes_arm_resolution_only():
    free = judge_video(str(NPZ), "E2", no_ball=True)
    assert free["verdict"] == "KHONG_DU_DU_LIEU"
    declared = judge_video(str(NPZ), "E2", no_ball=True, shooting_hand="right")
    assert declared["metrics"]["shooting_arm"] == "right"
    assert declared["coverage_P"] > 0
    assert declared["coverage_all"] < 0.5  # ball/hand/event checks remain unknown: evidence stays capped


HEAVY = Path(__file__).resolve().parents[1] / "data/pose2/clips_E3_plos_pone_s009_jump_shot.ogv.pose2.npz"


@pytest.mark.skipif(not HEAVY.exists(), reason="pose cache not present")
def test_heavy_pose_cache_gives_evaluable_jump_shot():
    """With RTMPose-x poses (data/pose2) the jump shot has observed wrists; balanced cache abstained."""
    res = judge_video(str(HEAVY), "E3", no_ball=True, shooting_hand="right")
    assert res["coverage_P"] > 0
