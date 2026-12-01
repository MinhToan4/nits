r"""Referee: on public demonstration clips (assumed technically fine) how often does the judge report errors?
Not a coach-verified accuracy: clips are demonstrations/game footage. Reads cached pose NPZ only (no pose inference)."""
import csv, json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(r"D:\NITS"); sys.path.insert(0, str(ROOT))
from src.judge_video import judge_video
rows = list(csv.DictReader(open(ROOT / "data/open/clips/MANIFEST.csv", encoding="utf-8")))
seen = set(); tot = Counter(); errc = Counter(); out = []
for r in rows:
    if r["file"] in seen: continue
    seen.add(r["file"]); tag = "clips_" + r["file"].replace("/", "_")
    p = ROOT / "data/pose2" / f"{tag}.pose2.npz"
    if not p.exists(): continue
    res = judge_video(str(p), r["action_code"], no_ball=True)
    codes = [e["code"] for e in res.get("errors", [])]
    tot[res["verdict"]] += 1; errc.update(codes)
    out.append((r["file"], r["action_code"], res["verdict"], res.get("evidence_level"), codes))
    print(f"{r['file']:50s} {r['action_code']} {res['verdict']:18s} ev={res.get('evidence_level')} err={codes}")
print("\nverdicts:", dict(tot)); print("error codes:", dict(errc.most_common()))
