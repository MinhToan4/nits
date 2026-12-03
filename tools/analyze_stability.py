"""Summarise data/pose2/stability_out.json (made by tools/colab_run_stability.py).

Questions answered, per degradation versus the original clip:
  * does the verdict change?            * does a criterion flip pass<->fail?
  * does a criterion become unobservable (or newly observable)?   * how far does the score move?
A criterion that flips often under mild degradation is not reliable enough to grade on.
Usage: python tools/analyze_stability.py [path/to/stability_out.json] [--md out.md]
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    runs = json.loads(Path(path).read_text(encoding="utf-8"))
    by_clip = defaultdict(dict)
    for key, run in runs.items():
        clip, variant = key.rsplit("|", 1)
        by_clip[clip][variant] = run
    return by_clip


def analyse(by_clip):
    per_variant = defaultdict(lambda: dict(clips=0, verdict_same=0, score_diffs=[], lost=0, gained=0, flips=0, compared=0))
    per_check = defaultdict(lambda: defaultdict(lambda: dict(compared=0, flips=0, lost=0)))
    failed = []
    for clip, runs in by_clip.items():
        ref = runs.get("orig")
        if not ref or "error" in ref:
            failed.append((clip, "orig"))
            continue
        for variant, run in runs.items():
            if variant == "orig":
                continue
            if "error" in run:
                failed.append((clip, variant))
                continue
            v = per_variant[variant]
            v["clips"] += 1
            v["verdict_same"] += run["verdict"] == ref["verdict"]
            a, b = ref["score"].get("value"), run["score"].get("value")
            if a is not None and b is not None:
                v["score_diffs"].append(abs(a - b))
            for check, status in ref["criteria"].items():
                other = run["criteria"].get(check)
                stat = per_check[check][variant]
                if status in ("pass", "fail"):
                    if other in ("pass", "fail"):
                        stat["compared"] += 1; v["compared"] += 1
                        if other != status:
                            stat["flips"] += 1; v["flips"] += 1
                    else:
                        stat["lost"] += 1; v["lost"] += 1
                elif other in ("pass", "fail"):
                    v["gained"] += 1
    return per_variant, per_check, failed


def report(by_clip):
    per_variant, per_check, failed = analyse(by_clip)
    lines = ["| Biến đổi | Clip | Giữ nguyên kết luận | Tiêu chí đổi đạt/không đạt | Tiêu chí mất khả năng đo | Điểm lệch TB (điểm) |",
             "|---|---|---|---|---|---|"]
    for name, v in per_variant.items():
        diff = sum(v["score_diffs"]) / len(v["score_diffs"]) if v["score_diffs"] else float("nan")
        lines.append(f"| {name} | {v['clips']} | {v['verdict_same']}/{v['clips']} | {v['flips']}/{v['compared']} | {v['lost']} | {diff:.2f} |")
    lines += ["", "Tiêu chí không ổn định (đổi đạt↔không đạt ở ít nhất một biến đổi nhẹ: 720p, 15 fps, tối):", "",
              "| Tiêu chí | Đổi / so sánh được (mọi biến đổi) | Mất khả năng đo |", "|---|---|---|"]
    rows = []
    for check, variants in per_check.items():
        flips = sum(s["flips"] for s in variants.values())
        compared = sum(s["compared"] for s in variants.values())
        lost = sum(s["lost"] for s in variants.values())
        if flips or lost:
            rows.append((flips / max(1, compared), check, flips, compared, lost))
    for _, check, flips, compared, lost in sorted(rows, reverse=True)[:25]:
        lines.append(f"| {check} | {flips}/{compared} | {lost} |")
    if failed:
        lines += ["", "Chạy lỗi: " + ", ".join(f"{c}|{v}" for c, v in failed)]
    return "\n".join(lines)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--md"]
    path = args[0] if args else ROOT / "data/pose2/stability_out.json"
    text = report(load(path))
    print(text)
    if "--md" in sys.argv and len(args) > 1:
        Path(args[1]).write_text(text + "\n", encoding="utf-8")
