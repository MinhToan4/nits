import numpy as np
import pytest

# Empty scratch directory from the ball-cache test; Windows managed sandbox
# denied both access and cleanup. No test source exists in this directory.
collect_ignore = ["ball_track_4gsrsz2g"]


def make_skeleton(T=150, fps=30.0, reps=5, squat=0.1, lean=0.0, seed=0):
    """Fake standing figure (T,33,2), image coords (y down), torso length 1.0.
    Hips bob sinusoidally (`reps` cycles), right wrist rises and falls with them."""
    rng = np.random.default_rng(seed)
    kp = np.zeros((T, 33, 2))
    ph = np.sin(2 * np.pi * reps * np.arange(T) / T)           # +1 = standing tall
    hip_y = 2.0 - squat * ph
    pts = {  # name -> (dx from hip-mid, dy from hip-mid), y down
        0: (0.05, -1.35), 7: (-0.05, -1.3), 8: (0.0, -1.3),
        11: (-0.2, -1), 12: (0.2, -1), 13: (-0.25, -0.5), 14: (0.25, -0.5),
        15: (-0.25, 0.0), 16: (0.25, 0.0), 19: (-0.25, 0.1), 20: (0.25, 0.1),
        23: (-0.15, 0), 24: (0.15, 0), 25: (-0.15, 0.9), 26: (0.15, 0.9),
        27: (-0.15, 1.8), 28: (0.15, 1.8)}
    for i, (dx, dy) in pts.items():
        kp[:, i, 0] = dx + lean * (-dy)
        kp[:, i, 1] = hip_y + dy
    kp[:, 16, 1] -= 0.4 * ph[:] + 0.4                          # wrist swings with the reps
    return kp + rng.normal(0, 0.002, kp.shape)


@pytest.fixture
def skeleton():
    return make_skeleton()
