"""Pose features from MediaPipe-33 or COCO-17 keypoints, image coords (y down).

Pure numpy. Lengths are normalised by torso length; angles are in degrees."""
import numpy as np

# MediaPipe landmark indices
NOSE, L_EAR, R_EAR = 0, 7, 8
L_SH, R_SH, L_EL, R_EL, L_WR, R_WR = 11, 12, 13, 14, 15, 16
L_IDX, R_IDX = 19, 20
L_HIP, R_HIP, L_KNEE, R_KNEE, L_ANK, R_ANK = 23, 24, 25, 26, 27, 28


MEDIAPIPE_INDEX = dict(nose=NOSE, l_ear=L_EAR, r_ear=R_EAR,
    l_sh=L_SH, r_sh=R_SH, l_el=L_EL, r_el=R_EL, l_wr=L_WR, r_wr=R_WR,
    l_idx=L_IDX, r_idx=R_IDX, l_hip=L_HIP, r_hip=R_HIP,
    l_knee=L_KNEE, r_knee=R_KNEE, l_ank=L_ANK, r_ank=R_ANK)
COCO17_INDEX = dict(nose=0, l_ear=3, r_ear=4, l_sh=5, r_sh=6,
    l_el=7, r_el=8, l_wr=9, r_wr=10, l_hip=11, r_hip=12,
    l_knee=13, r_knee=14, l_ank=15, r_ank=16, l_idx=None, r_idx=None)


def _index_map(kp, index_map):
    """Infer from landmark count, or accept an explicit name-to-index dictionary."""
    if index_map is not None:
        return index_map
    if kp.shape[1] == 17:
        return COCO17_INDEX
    if kp.shape[1] == 33:
        return MEDIAPIPE_INDEX
    raise ValueError("expected 17 COCO or 33 MediaPipe landmarks; supply index_map")


def angle(a, b, c):
    """Angle ABC at vertex b in degrees (0..180). a, b, c: (..., 2 or 3)."""
    u, v = a - b, c - b
    cos = (u * v).sum(-1) / (np.linalg.norm(u, axis=-1) * np.linalg.norm(v, axis=-1) + 1e-9)
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))


def torso_length(kp, index_map=None):
    """Per-frame distance from mid-shoulder to mid-hip, shape (T,)."""
    m = _index_map(kp, index_map)
    return np.linalg.norm(kp[:, [m["l_sh"], m["r_sh"]]].mean(1)
                          - kp[:, [m["l_hip"], m["r_hip"]]].mean(1), axis=-1)


def joint_angles(kp, index_map=None):
    """Angle series for each side; COCO wrist angles are NaN (no fingers)."""
    out = {}
    m = _index_map(kp, index_map)
    for s in ("l", "r"):
        sh, el, wr, ix, hip, kn, an = (
            m.get(f"{s}_{name}") for name in ("sh", "el", "wr", "idx", "hip", "knee", "ank"))
        out[f"knee_{s}"] = angle(kp[:, hip], kp[:, kn], kp[:, an])
        out[f"hip_{s}"] = angle(kp[:, sh], kp[:, hip], kp[:, kn])
        out[f"elbow_{s}"] = angle(kp[:, sh], kp[:, el], kp[:, wr])
        out[f"shoulder_{s}"] = angle(kp[:, hip], kp[:, sh], kp[:, el])
        out[f"wrist_{s}"] = (angle(kp[:, el], kp[:, wr], kp[:, ix]) if ix is not None
                              else np.full(len(kp), np.nan))
    return out


def trunk_lean(kp, index_map=None):
    """Signed trunk angle from vertical (deg): hip-mid -> shoulder-mid; + = leaning to +x."""
    m = _index_map(kp, index_map)
    d = kp[:, [m["l_sh"], m["r_sh"]]].mean(1) - kp[:, [m["l_hip"], m["r_hip"]]].mean(1)
    return np.degrees(np.arctan2(d[:, 0], -d[:, 1]))


def head_pitch(kp, index_map=None):
    """Head pitch (deg) from mid-ear to nose; + = nose below ears (looking down)."""
    m = _index_map(kp, index_map)
    d = kp[:, m["nose"]] - kp[:, [m["l_ear"], m["r_ear"]]].mean(1)
    return np.degrees(np.arctan2(d[:, 1], np.abs(d[:, 0])))


def hip_height(kp, index_map=None):
    """Mid-hip height (up positive), centred on its mean, in torso lengths. Shape (T,)."""
    m = _index_map(kp, index_map)
    h = -kp[:, [m["l_hip"], m["r_hip"]]].mean(1)[:, 1] / np.median(torso_length(kp, m))
    return h - h.mean()


def hip_oscillation(kp, index_map=None):
    """Std of the linearly detrended hip height (torso lengths): bobbing amplitude."""
    h = hip_height(kp, index_map)
    t = np.arange(len(h))
    return float((h - np.polyval(np.polyfit(t, h, 1), t)).std())


def symmetry(left, right):
    """Left/right asymmetry of two series: mean |l-r| / mean(|l|+|r|)/2 (0 = symmetric)."""
    return float(np.abs(left - right).mean() / ((np.abs(left) + np.abs(right)).mean() / 2 + 1e-9))


def velocity(x, fps):
    """Time derivative along axis 0 (units/s); for keypoints divide by torso first."""
    return np.gradient(x, 1.0 / fps, axis=0)


def normalised_speed(kp, joint, fps, index_map=None):
    """Speed in torso lengths/s; joint is a native index or a name like 'l_wr'."""
    m = _index_map(kp, index_map)
    if isinstance(joint, str):
        joint = m[joint]
    if joint is None:
        return np.full(len(kp), np.nan)
    p = kp[:, joint] / np.median(torso_length(kp, m))
    return np.linalg.norm(velocity(p, fps), axis=-1)
