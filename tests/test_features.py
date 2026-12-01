import pytest
import numpy as np
from src import features as F


def test_angle_right_angle():
    a, b, c = np.array([[1., 0]]), np.array([[0., 0]]), np.array([[0., 1]])
    assert F.angle(a, b, c)[0] == pytest.approx(90, abs=1e-6)


def test_joint_angles_straight_limbs(skeleton):
    ang = F.joint_angles(skeleton)
    assert set(ang) >= {"knee_l", "hip_r", "elbow_l", "shoulder_r", "wrist_l"}
    assert np.allclose(ang["knee_l"], 180, atol=2)       # straight leg
    assert np.allclose(ang["hip_l"], 180, atol=6)


def test_torso_and_trunk_lean(skeleton):
    assert np.allclose(F.torso_length(skeleton), 1.0, atol=0.02)
    assert abs(F.trunk_lean(skeleton).mean()) < 1
    from tests.conftest import make_skeleton
    assert F.trunk_lean(make_skeleton(lean=0.5)).mean() == pytest.approx(26.6, abs=1.5)


def test_head_pitch_sign(skeleton):
    assert F.head_pitch(skeleton).mean() < 0 + 90        # finite
    down = skeleton.copy()
    down[:, 0, 1] += 0.5                                  # nose lower -> looking down
    assert F.head_pitch(down).mean() > F.head_pitch(skeleton).mean()


def test_hip_oscillation_scales_with_squat():
    from tests.conftest import make_skeleton
    small, big = make_skeleton(squat=0.02), make_skeleton(squat=0.2)
    assert F.hip_oscillation(big) > 5 * F.hip_oscillation(small)
    assert F.hip_oscillation(big) == pytest.approx(0.2 / np.sqrt(2), rel=0.15)


def test_symmetry_and_velocity(skeleton):
    ang = F.joint_angles(skeleton)
    assert F.symmetry(ang["knee_l"], ang["knee_r"]) < 0.02
    assert F.symmetry(np.full(10, 90.), np.full(10, 180.)) > 0.5
    v = F.normalised_speed(skeleton, F.L_WR, 30.0)
    assert v.shape == (len(skeleton),) and (v >= 0).all()
    assert F.velocity(np.arange(10.), 10.)[5] == pytest.approx(10.0)


def test_coco17_matches_mediapipe_features(skeleton):
    coco = np.zeros((len(skeleton), 17, 2))
    for name, idx in F.COCO17_INDEX.items():
        if idx is not None:
            coco[:, idx] = skeleton[:, F.MEDIAPIPE_INDEX[name]]
    for feature in (F.torso_length, F.trunk_lean, F.head_pitch,
                    F.hip_height, F.hip_oscillation):
        np.testing.assert_allclose(feature(coco), feature(skeleton))
        np.testing.assert_allclose(feature(coco, index_map=F.COCO17_INDEX), feature(skeleton))
    expected, actual = F.joint_angles(skeleton), F.joint_angles(coco)
    assert actual.keys() == expected.keys()
    for name in actual:
        if name.startswith("wrist"):
            assert np.isnan(actual[name]).all()
        else:
            np.testing.assert_allclose(actual[name], expected[name])
    np.testing.assert_allclose(F.normalised_speed(coco, "r_wr", 30),
                               F.normalised_speed(skeleton, F.R_WR, 30))


def test_unknown_skeleton_requires_index_map():
    with pytest.raises(ValueError, match="index_map"):
        F.torso_length(np.zeros((10, 18, 2)))


