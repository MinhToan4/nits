"""Pose-only action segmentation, before rule quality gates.

An interior hip rise/fall selects a dominant jump. Standing shots can instead
use an interior wrist-elevation peak relative to the shoulders. Missing runs
are never bridged, equally prominent actions are ambiguous, and no candidate
means retain the full clip and let the owning checks explain the abstention.
Segmentation does not establish ball release, possession or physical contacts.
"""
from functools import wraps
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks, savgol_filter
import yaml

THRESHOLDS = yaml.safe_load((Path(__file__).parent / "rules/action_window_thresholds.yaml").read_text(encoding="utf-8"))
L = {k: v["value"] for k, v in THRESHOLDS.items()}


def _runs(mask):
    edges = np.diff(np.r_[False, mask, False].astype(int))
    return zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1))


def select_action_window(kp, conf, fps, action):
    """Return JSON-safe half-open bounds in original video frames."""
    p, c = np.asarray(kp, float), np.asarray(conf, float)
    if p.ndim != 3 or p.shape[1:] != (17, 2) or c.shape != p.shape[:2]:
        raise ValueError("Expected kp2d [T,17,2] and conf [T,17]")
    if not np.isfinite(fps) or fps <= 0:
        raise ValueError("fps must be finite and positive")
    n = len(p)
    out = dict(start_frame=0, end_frame=n, anchor_frame=None, method="full_clip",
               reason="No supported interior action apex; original quality gates retained",
               input_frames=n, bounds="half-open", is_proxy=True)
    if n < np.ceil(fps * L["min_duration"]):
        return out
    good = np.isfinite(p).all(2) & np.isfinite(c) & (c >= L["confidence"])
    torso = good[:, [5, 6, 11, 12]].all(1)
    if not torso.any():
        return out
    scale = float(np.median(np.linalg.norm(p[torso][:, [5, 6]].mean(1) - p[torso][:, [11, 12]].mean(1), axis=1)))
    if not np.isfinite(scale) or scale < L["min_torso"]:
        return out
    ps = p.copy()
    ps[~good] = np.nan
    window = max(L["smooth_order"] + 2, round(fps * L["smooth_window"]))
    window += 1 - window % 2
    for j in range(17):
        for a, b in _runs(good[:, j]):
            w = min(window, b-a if (b-a) % 2 else b-a-1)
            if w > L["smooth_order"]:
                ps[a:b, j] = savgol_filter(ps[a:b, j], w, L["smooth_order"], axis=0)

    def candidates(signal, supported):
        result = []
        radius = max(1, round(fps * L["search_radius"]))
        for a, b in _runs(supported):
            peaks, _ = find_peaks(-signal[a:b], prominence=L["min_excursion"])
            for peak in peaks + a:
                lo, hi = max(a, peak-radius), min(b, peak+radius+1)
                prominence = min(np.max(signal[lo:peak])-signal[peak],
                                 np.max(signal[peak+1:hi])-signal[peak])
                if prominence >= L["min_excursion"]:
                    result.append((float(prominence), int(peak)))
        return sorted(result, reverse=True)

    hip = ps[:, [11, 12], 1].mean(1) / scale
    choices = candidates(hip, torso)
    method = "primary_hip_apex"
    if not choices and action == "E2":
        # The lower image y of either *observed* wrist; a missing opposite
        # wrist is not evidence for hand identity. The judge still decides that.
        wrist = np.where(good[:, [9, 10]], ps[:, [9, 10], 1], np.inf).min(1)
        signal = (wrist - ps[:, [5, 6], 1].mean(1)) / scale
        choices = candidates(signal, torso & np.isfinite(signal))
        method = "relative_wrist_apex"
    out["candidates"] = [dict(prominence_torso=value, frame=frame) for value, frame in choices]
    if not choices:
        return out
    if len(choices) > 1 and choices[0][0] - choices[1][0] < L["ambiguity_margin"]:
        out["reason"] = "Multiple similarly prominent action apices; automatic window ambiguous"
        return out
    anchor = choices[0][1]
    lo = max(0, anchor-round(fps * L["pre_window"]))
    hi = min(n, anchor+round(fps * L["post_window"])+1)
    if hi-lo < np.ceil(fps * L["min_duration"]):
        return out
    out.update(start_frame=int(lo), end_frame=int(hi), anchor_frame=anchor,
               method=method, reason="Dominant supported interior rise/fall; timing proxy only")
    return out


def action_windowed(function):
    """Select the window before quality gates, preserving original frame IDs.

    Full arrays and independent extras stay aligned. Each owning rule scopes
    its prerequisites to the selected interval; no clip-relative event is ever
    silently rebased, truncated or promoted to an observed release.
    """
    @wraps(function)
    def wrapped(kp2d, conf, fps, action, **kwargs):
        if action not in ("E2", "E3", "E4"):
            return function(kp2d, conf, fps, action, **kwargs)
        window = select_action_window(kp2d, conf, fps, action)
        result = function(kp2d, conf, fps, action, _action_window=window, **kwargs)
        result["metrics"]["action_window"] = window
        return result
    return wrapped
