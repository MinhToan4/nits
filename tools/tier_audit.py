r"""Mechanically correct an audit CSV using the tiers the CODE itself declares.

For every supported action we call judge_action on an all-NaN clip: the shared policy still reports every
check key with its tier (P pose-observable, B ball, H hand, R contact/timing/context).
A row claiming PROXY/IMPLEMENTED on a key whose code tier is not P is downgraded to UNKNOWN_<tier>
(the code cannot actually evaluate it from COCO-17 pose). Also reports rows whose key the code does not
declare for that action.
Usage: python tools/tier_audit.py docs/12_traceability_v2.csv [out.csv]
"""
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.rules.registry import judge_action, supported  # noqa: E402


def tier_map():
    nan = np.full((60, 17, 2), np.nan)
    conf = np.zeros((60, 17))
    out = {}
    for a in supported():
        try:
            res = judge_action(a, nan, conf, 30.0)
        except Exception as e:  # report, do not hide
            print(f"  tier_map: {a} raised {type(e).__name__}: {e}")
            continue
        tiers = {k: v.get("tier") for k, v in res.get("quality", {}).get("checks", {}).items()}
        for item in res.get("unchecked", []):
            key = item.get("check", item.get("rule"))
            if key and item.get("tier"):
                tiers.setdefault(key, item["tier"])
        out[a] = tiers
    return out


def main(path, out_path=None):
    tm = tier_map()
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    fields = list(rows[0].keys()) + ["code_tier", "corrected_status", "corrected_faithful"]
    changed = Counter()
    for r in rows:
        key, act = r["impl_key"].strip(), r["action"].strip()
        tiers = tm.get(act) or {}
        if not tiers:  # action alias such as I1 variants: fall back to any action sharing the key
            tiers = next((t for t in tm.values() if key in t), {})
        r["code_tier"] = tiers.get(key, "") if key else ""
        st, fa = r["status"], r["faithful"].strip().lower()
        if st in {"PROXY", "IMPLEMENTED"}:
            if not r["code_tier"]:
                st, fa = "UNKNOWN_R", "na"; changed["key not declared for action -> UNKNOWN_R"] += 1
            elif r["code_tier"] != "P":
                st, fa = "UNKNOWN_" + r["code_tier"], "na"; changed[f"tier {r['code_tier']} -> UNKNOWN_{r['code_tier']}"] += 1
        r["corrected_status"], r["corrected_faithful"] = st, fa
    obs = [r for r in rows if r["observable"].strip().lower() == "yes"]
    good = [r for r in obs if r["corrected_status"] in {"IMPLEMENTED", "PROXY"} and r["corrected_faithful"] == "yes"]
    print("downgrades:", dict(changed))
    print("corrected status:", dict(Counter(r["corrected_status"] for r in rows)))
    print(f"observable={len(obs)} faithful-after-tier-correction={len(good)} FIDELITY={100 * len(good) / max(1, len(obs)):.1f}%")
    per = {}
    for r in obs:
        g = per.setdefault(r["action"][:1], [0, 0]); g[1] += 1; g[0] += r in good
    print("by group:", {k: f"{a}/{b}" for k, (a, b) in sorted(per.items())})
    if out_path:
        with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
