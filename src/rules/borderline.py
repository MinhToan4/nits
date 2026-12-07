"""Near-threshold band for 2D joint-angle criteria (src/rules/borderline_thresholds.yaml).

A value within +-band of its threshold is inside the published measurement error of single-camera 2D
pose, so it is neither a pass nor a fail: the check is reported `unknown` with `near_threshold` details,
the score leaves it out, and feedback says so (and suggests repeating the attempt).
"""
from pathlib import Path

import yaml

_SPEC = yaml.safe_load(Path(__file__).with_name("borderline_thresholds.yaml").read_text(encoding="utf-8"))
BANDS = {name: float(group["band"]["value"])
         for key, group in _SPEC.items() if isinstance(group, dict) and "thresholds" in group
         for name in group["thresholds"]}
STRAIGHT_CEILING = float(_SPEC["straight_ceiling"]["value"])
EXCLUDED = set(_SPEC.get("excluded", []))


def near_threshold(value, threshold_name, limit_value):
    """Return the near_threshold record if value is inside the band around limit_value, else None."""
    band = BANDS.get(threshold_name)
    try:
        value, limit_value = float(value), float(limit_value)
    except (TypeError, ValueError):
        return None
    if not band or value != value or abs(value - limit_value) >= band or value >= STRAIGHT_CEILING:
        return None
    return dict(value=value, threshold=limit_value, band=band, unit="degree", threshold_name=threshold_name)


def reason(record):
    return ("Near threshold: measured %.1f deg vs threshold %.1f +- %.1f deg (2D angle measurement error); "
            "not graded" % (record["value"], record["threshold"], record["band"]))
