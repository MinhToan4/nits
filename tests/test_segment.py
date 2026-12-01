import numpy as np
from src import features as F
from src.segment import phases, segment_reps
from tests.conftest import make_skeleton


def test_counts_reps_from_wrist(skeleton):
    wrist_height = -skeleton[:, F.R_WR, 1]
    peaks, reps = segment_reps(wrist_height, fps=30.0)
    assert len(peaks) == 5 and len(reps) == 5
    assert all(a < b for a, b in reps)


def test_counts_reps_from_hip():
    kp = make_skeleton(reps=3, squat=0.15)
    peaks, reps = segment_reps(F.hip_height(kp), fps=30.0)
    assert len(peaks) == 3


def test_flat_signal_has_no_reps():
    peaks, reps = segment_reps(np.zeros(100), fps=30.0)
    assert len(peaks) == 0 and reps == []


def test_phases_split_at_peak():
    s = np.sin(np.linspace(0, np.pi, 31))
    rise, fall = phases(s, (0, 30))
    assert rise == (0, 15) and fall == (15, 30)
