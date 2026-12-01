"""Repetition / phase segmentation from a 1-D signal (wrist or hip height)."""
import numpy as np
from scipy.signal import find_peaks, savgol_filter


def segment_reps(signal, fps, min_period=0.4, prominence=None):
    """Split a quasi-periodic signal into repetitions.

    Peaks are the repetition anchors (min spacing min_period s, prominence defaults to
    0.5 * std). Returns (peaks, reps) where reps is a list of (start, end) frame pairs
    taken at the minima between consecutive peaks (clip edges bound the first/last rep)."""
    x = np.asarray(signal, float)
    if len(x) >= 7:
        x = savgol_filter(x, 7, 2)
    if prominence is None:
        prominence = 0.5 * x.std()
    peaks, _ = find_peaks(x, distance=max(1, int(min_period * fps)), prominence=prominence)
    troughs = [a + int(np.argmin(x[a:b + 1])) for a, b in zip(peaks[:-1], peaks[1:])]
    bounds = [0] + troughs + [len(x) - 1]
    return peaks, (list(zip(bounds[:-1], bounds[1:])) if len(peaks) else [])


def phases(signal, rep):
    """Split one rep (start, end) at its maximum into (rise, fall) frame ranges."""
    a, b = rep
    m = a + int(np.argmax(np.asarray(signal)[a:b + 1]))
    return (a, m), (m, b)


