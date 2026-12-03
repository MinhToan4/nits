"""Advisories about the recorded video itself (resolution, frame rate). Pure computation.

Evidence (docs/19 section 11): the criteria that ARE measured do not flip under degradation, but several
become unobservable below 720p, and one SAI verdict disappeared at every degradation. So low-quality input
is reported to the user as "quay lại" advice, never silently as a technique error.
"""
from pathlib import Path

import yaml

LIMIT = {k: v["value"] for k, v in yaml.safe_load(
    Path(__file__).with_name("rules").joinpath("input_quality_thresholds.yaml").read_text(encoding="utf-8")).items()}


def assess(width, height, fps):
    """Return dict(width, height, fps, advisories_vi[]) for the recorded video."""
    advisories = []
    short_side = min(width, height) if width and height else 0
    if short_side and short_side < LIMIT["min_height_px"]:
        advisories.append(f"Video chỉ {int(width)}×{int(height)}; hãy quay từ {LIMIT['min_height_px']}p trở lên "
                          "để đo được nhiều tiêu chí hơn.")
    if fps and fps < LIMIT["min_fps"]:
        advisories.append(f"Tốc độ khung chỉ {fps:.0f}/giây; hãy quay từ {LIMIT['min_fps']} khung/giây "
                          f"(tốt nhất {LIMIT['recommended_fps']}).")
    return dict(width=int(width or 0), height=int(height or 0), fps=float(fps or 0), advisories_vi=advisories)
