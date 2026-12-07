r"""Compare pose caches produced by tools/colab_run_posecmp.py (light: reads .npz only, runs the rule engine).

Usage: python tools/compare_pose_variants.py data/posecmp            (expects <dir>/<variant>/*.pose2.npz)
Reference for agreement is data/pose2x (the production heavy cache); 'base' re-runs it in the same harness.
Metrics per variant (no keypoint ground truth exists, so these are proxies, read them as such):
  valid     share of frames with the selected subject
  conf>=.6  share of subject frames where the arm/leg joint is above the rule gate (0.6) -- score scales
            differ between models, so also compare the median score
  jitter    median |second difference| of wrists/elbows/knees/ankles, in torso lengths (lower = steadier)
  agree     median joint distance to data/pose2x in torso lengths; > 0.5 on a clip = different person
  criteria  number of core criteria evaluated (pass/fail) by the rule engine, and the verdict
Events vs the user's labels: run tools/eval_events.py <dir>/<variant> .pose2.npz separately.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.judge_video import judge_video  # noqa: E402

LIMBS = [7, 8, 9, 10, 13, 14, 15, 16]
PLOS = {"s001": "E2", "s002": "E9", "s003": "E4", "s004": "E_TIP_IN", "s005": "E_DUNK",
        "s006": "E4", "s007": "E9", "s008": "E4", "s009": "E3"}


def action_of(name):
    if name.startswith("clips_"):
        return name.split("_")[1]
    return PLOS.get(name.split("_")[1].split(".")[0])


def torso(k):
    return np.linalg.norm(k[:, [5, 6]].mean(1) - k[:, [11, 12]].mean(1), axis=1)


def stats(path, ref):
    d = np.load(path, allow_pickle=False)
    k, c = d["kp17"], d["conf17"]
    obs = np.isfinite(k[:, [5, 6, 11, 12]]).all(axis=(1, 2))
    tl = np.nanmedian(torso(k)) if obs.any() else np.nan
    sub = c[obs][:, LIMBS]
    out = dict(valid=float(obs.mean()), conf06=float((sub >= 0.6).mean()) if obs.any() else 0.0,
               conf_med=float(np.median(sub)) if obs.any() else 0.0)
    acc = np.diff(k[:, LIMBS], n=2, axis=0)
    good = np.isfinite(acc).all(axis=2)
    out["jitter"] = float(np.median(np.linalg.norm(acc, axis=2)[good]) / tl) if good.any() else np.nan
    if ref is not None and ref.shape == k.shape:
        dist = np.linalg.norm(k - ref, axis=2)
        out["agree"] = float(np.nanmedian(dist) / tl) if np.isfinite(dist).any() else np.nan
    else:
        out["agree"] = np.nan
    if "hands_conf" in d.files:
        hc = d["hands_conf"][obs]
        out["hand_conf_med"] = float(np.median(hc.reshape(len(hc), 2, 21).mean(2).max(1))) if len(hc) else 0.0
        hk = d["hands"][obs].reshape(-1, 2, 21, 2)
        span = np.nanmax(hk, axis=2) - np.nanmin(hk, axis=2)
        out["hand_px"] = float(np.nanmedian(np.nanmax(span, axis=2))) if len(hk) else np.nan
    action = action_of(path.name)
    if action:
        try:
            r = judge_video(str(path), action, shooting_hand="right")
            crit = [x for x in r.get("criteria", []) if x["status"] != "not_observable"]
            out.update(action=action, verdict=r["verdict"], n_crit=len(crit),
                       fails=[x["id"] for x in crit if x["status"] == "fail"])
        except Exception as e:  # report, do not hide
            out.update(action=action, verdict="ERROR " + repr(e)[:60], n_crit=0, fails=[])
    return out


def main(root):
    root = Path(root)
    variants = sorted(p.name for p in root.iterdir() if p.is_dir())
    rows = {}
    for v in variants:
        for path in sorted((root / v).glob("*.pose2.npz")):
            refp = ROOT / "data/pose2x" / path.name
            ref = np.load(refp)["kp17"] if refp.exists() else None
            rows.setdefault(path.name, {})[v] = stats(path, ref)
    keys = ["valid", "conf06", "conf_med", "jitter", "agree"]
    print("clip".ljust(46) + "".join(f"| {v:^44s}" for v in variants))
    print(" " * 46 + "".join("| valid conf.6 cmed  jit   agree  crit verdict " for _ in variants))
    for name, per in rows.items():
        line = name[:45].ljust(46)
        for v in variants:
            s = per.get(v)
            if not s:
                line += "| " + "-".center(44); continue
            line += "| " + " ".join(f"{s[k]:5.2f}" for k in keys) + f" {s.get('n_crit', 0):3d} {str(s.get('verdict', ''))[:8]:8s}"
        print(line)
    print("\nTOTALS (median over clips; criteria = sum; switched = clips with agree > 0.5)")
    for v in variants:
        ss = [p[v] for p in rows.values() if v in p]
        med = {k: np.nanmedian([s[k] for s in ss]) for k in keys}
        extra = ""
        if any("hand_conf_med" in s for s in ss):
            extra = "  hand conf med %.2f  hand span px %.0f" % (np.nanmedian([s["hand_conf_med"] for s in ss]),
                                                                np.nanmedian([s["hand_px"] for s in ss]))
        print(f"  {v:8s} " + " ".join(f"{k}={med[k]:.3f}" for k in keys) +
              f"  criteria={sum(s.get('n_crit', 0) for s in ss)}  switched={sum(1 for s in ss if s['agree'] > 0.5)}"
              f"  verdicts={json.dumps({x: sum(1 for s in ss if s.get('verdict') == x) for x in ('DUNG', 'SAI', 'KHONG_DU_DU_LIEU')})}"
              + extra)
    for v in variants:
        diff = [(n, p[v].get("verdict"), p.get("base", {}).get("verdict"), p[v].get("fails"))
                for n, p in rows.items() if v in p and p[v].get("verdict") != p.get("base", {}).get("verdict")]
        if v != "base" and diff:
            print(f"  verdict changes {v} vs base:", diff)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data/posecmp")
