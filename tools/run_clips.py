"""Sanity run: judge every clip in data/open/clips/MANIFEST.csv with its action code (pose cached as .npz)."""
import csv, sys, numpy as np
sys.path.insert(0, r"D:\NITS")
from pathlib import Path
from src.judge_video import extract_coco17
from src.rules.registry import judge_action, supported
root = Path(r"D:\NITS\data\open\clips")
rows = list(csv.DictReader(open(root/"MANIFEST.csv", encoding="utf-8")))
for r in rows:
    f = root/r["file"]; c = f.with_suffix(".pose.npz")
    if c.exists():
        d = np.load(c); kp, conf, fps = d["kp"], d["conf"], float(d["fps"])
    else:
        kp, conf, fps = extract_coco17(str(f)); np.savez(c, kp=kp, conf=conf, fps=fps)
    codes = [r["action_code"]] + (["E3"] if r["action_code"] == "E2" else [])
    for a in codes:
        if a not in supported(): continue
        try:
            res = judge_action(a, kp, conf, fps)
            errs = ",".join(e["code"] for e in res["errors"]) or "-"
            print(f'{r["file"]:42s} {a:3s} {res["verdict"]:17s} cov={res.get("coverage",0):.2f} err={errs} single={r["single_player"]}', flush=True)
        except Exception as e:
            print(f'{r["file"]:42s} {a:3s} CRASH {type(e).__name__}: {e}', flush=True)
