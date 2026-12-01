"""Offline per-clip gate audit; includes declared-hand trials for E2/E3."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.judge_video import judge_video
from src.rules.judge import LIMIT as SHOT_LIMIT


def audit():
    rows, seen = [], set()
    with (ROOT / "data/open/clips/MANIFEST.csv").open(encoding="utf-8") as stream:
        manifest = list(csv.DictReader(stream))
    for item in manifest:
        clip, action = item["file"], item["action_code"]
        path = ROOT / "data/pose2" / ("clips_" + clip.replace("/", "_") + ".pose2.npz")
        if clip in seen or not path.exists():
            continue
        seen.add(clip)
        for hand in (None, "left", "right") if action in ("E2", "E3") else (None,):
            result = judge_video(str(path), action, no_ball=True, shooting_hand=hand)
            with np.load(path, allow_pickle=False) as pose:
                p, c = pose["kp17"], pose["conf17"]
                torso = (np.isfinite(p).all(2) & np.isfinite(c) & (c >= SHOT_LIMIT["confidence"]))[:, [5, 6, 11, 12]].all(1)
            row = dict(clip=clip, hand=hand or "auto", frames=len(p), torso_valid_frac=float(torso.mean()), **result)
            rows.append(row)
            counts = {s: sum(v["status"] == s for v in result["quality"]["checks"].values())
                      for s in ("pass", "fail", "unknown")}
            print(clip, row["hand"], result["verdict"], round(result["coverage_P"], 4),
                  round(result["coverage_all"], 4), counts, flush=True)
    return rows


if __name__ == "__main__":
    output = Path(sys.argv[1])
    output.write_text(json.dumps(audit(), ensure_ascii=False, indent=2, allow_nan=False,
                                default=lambda v: v.item() if isinstance(v, np.generic) else v.tolist()), encoding="utf-8")
