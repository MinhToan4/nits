r"""Mechanical verifier for a fidelity-audit CSV (do NOT trust an auditor's prose).

CSV columns: id,action,kind,line,quote,impl_file,impl_key,status,observable,faithful,note
  kind: criterion|error
  status: IMPLEMENTED|PROXY|UNKNOWN_B|UNKNOWN_H|UNKNOWN_R|MISSING|NOT_IN_TEXTBOOK
  observable: yes|no   (is the item observable from a video at all? 'no' = advice, psychology, equipment, etc.)
  faithful: yes|no|na  (PROXY rows only: does the proxy measure what the textbook says?)

Checks (each failing row is listed; the report only counts rows that pass):
  1. line is an int inside Chapter 2 (98..771) in the LF-only convention (tools/textbook_line.py)
  2. quote (>= 15 chars) appears in that line (accent/case/whitespace-insensitive)
  3. IMPLEMENTED/PROXY/UNKNOWN_*: impl_file exists in src/rules and impl_key string occurs in it
Usage: python tools/verify_traceability.py docs/12_traceability_v2.csv
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from textbook_line import fold, line  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {"IMPLEMENTED", "PROXY", "UNKNOWN_B", "UNKNOWN_H", "UNKNOWN_R", "MISSING", "NOT_IN_TEXTBOOK"}


def norm(s):
    return re.sub(r"\s+", " ", fold(s)).strip()


def main(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    bad, ok = [], []
    for r in rows:
        why = []
        try:
            n = int(r["line"])
        except ValueError:
            n = -1
        if r["status"] not in STATUSES:
            why.append(f"bad status {r['status']!r}")
        if r["status"] != "NOT_IN_TEXTBOOK":
            if not 98 <= n <= 771:
                why.append(f"line {r['line']} outside 98..771")
            else:
                q = norm(r["quote"])
                if len(q) < 15:
                    why.append("quote shorter than 15 chars")
                elif q not in norm(line(n)):
                    why.append(f"quote not found in line {n}")
        if r["status"] in {"IMPLEMENTED", "PROXY", "UNKNOWN_B", "UNKNOWN_H", "UNKNOWN_R"}:
            f = ROOT / "src" / "rules" / r["impl_file"].strip()
            if not f.is_file():
                why.append(f"impl_file {r['impl_file']!r} missing")
            elif r["impl_key"].strip() not in f.read_text(encoding="utf-8"):
                why.append(f"impl_key {r['impl_key']!r} not in {r['impl_file']}")
        (bad if why else ok).append((r, why))
    print(f"rows={len(rows)} verified={len(ok)} rejected={len(bad)}")
    for r, why in bad[:40]:
        print(f"  REJECT {r['id']} {r['action']} line {r['line']}: {'; '.join(why)}")
    st = Counter(r["status"] for r, _ in ok)
    print("status (verified rows only):", dict(st))
    obs = [r for r, _ in ok if r["observable"].strip().lower() == "yes"]
    good = [r for r in obs if r["status"] == "IMPLEMENTED" or (r["status"] == "PROXY" and r["faithful"].strip().lower() == "yes")]
    print(f"observable verified rows={len(obs)}  faithful(IMPLEMENTED+faithful PROXY)={len(good)}  "
          f"FIDELITY={100 * len(good) / max(1, len(obs)):.1f}%")
    per = {}
    for r in obs:
        g = per.setdefault(r["action"][:1], [0, 0])
        g[1] += 1
        g[0] += r in good
    print("by group:", {k: f"{a}/{b}" for k, (a, b) in sorted(per.items())})
    print(f"rejected-row share = {100 * len(bad) / max(1, len(rows)):.1f}% (auditor reliability)")


if __name__ == "__main__":
    main(sys.argv[1])
