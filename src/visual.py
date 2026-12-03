"""Key-frame overlay data for the app: the learner's skeleton on the frame being discussed.

Pure computation. Coordinates are fractions of the frame (x/width, y/height) so the client can draw on
any display size. A joint that is unobserved or low-confidence is null, never guessed.
The reference (expert example) skeletons are static data in rules/reference_poses.yaml.
"""
from pathlib import Path

import numpy as np
import yaml

MIN_CONFIDENCE = 0.3
MIN_JOINTS = 6
_REFERENCE = None


def frame_overlay(kp17, conf17, frame, fps, width, height):
    """Overlay for one frame, or None if the frame/size is not usable."""
    if frame is None or not width or not height:
        return None
    frame = int(frame)
    if not 0 <= frame < len(kp17):
        return None
    joints = []
    for p, c in zip(np.asarray(kp17[frame], float), np.asarray(conf17[frame], float)):
        ok = np.isfinite(p).all() and np.isfinite(c) and c >= MIN_CONFIDENCE
        joints.append([round(float(p[0] / width), 4), round(float(p[1] / height), 4)] if ok else None)
    if sum(j is not None for j in joints) < MIN_JOINTS:
        return None
    return dict(frame=frame, t_seconds=round(frame / fps, 3) if fps else None, skeleton=joints)


def reference():
    """Expert example skeletons (loaded once)."""
    global _REFERENCE
    if _REFERENCE is None:
        _REFERENCE = yaml.safe_load(Path(__file__).with_name("rules").joinpath(
            "reference_poses.yaml").read_text(encoding="utf-8"))
    return _REFERENCE


def reference_for(action):
    """Reference block for an action ({} if none): attribution + the example clips and phases."""
    ref = reference()
    entries = ref["actions"].get(action)
    if not entries:
        return {}
    return dict(action=action, source=ref["source"], license=ref["license"], note_vi=ref["note_vi"],
                joints=ref["joints"], unit=ref["unit"], examples=entries)


def attach_overlays(result, kp17, conf17, fps, width, height):
    """Add `visual` to each feedback item that has a frame (in place)."""
    fb = result.get("feedback") or {}
    for item in [fb.get("primary"), *fb.get("secondary", []), fb.get("positive")]:
        if item and item.get("frame") is not None:
            item["visual"] = frame_overlay(kp17, conf17, item["frame"], fps, width, height)
    return result
