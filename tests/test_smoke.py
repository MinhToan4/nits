"""End-to-end smoke tests with no real video."""
import numpy as np
from src import features as F
from src.pose_extract import fill_missing, smooth
from src.segment import segment_reps


def test_features_to_reps_pipeline(skeleton):
    ang = F.joint_angles(skeleton)
    feats = np.stack(list(ang.values()), 1)
    assert feats.shape == (len(skeleton), 10) and np.isfinite(feats).all()
    peaks, _ = segment_reps(-skeleton[:, F.R_WR, 1], 30.0)
    assert len(peaks) == 5


def test_fill_and_smooth_handle_missing(skeleton):
    valid = np.ones(len(skeleton), bool)
    valid[40:50] = False
    bad = skeleton.copy()
    bad[~valid] = np.nan
    fixed = smooth(fill_missing(bad, valid))
    assert np.isfinite(fixed).all()
    assert np.abs(fixed - skeleton).max() < 0.1

