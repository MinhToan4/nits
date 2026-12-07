"""Rubric score `nits-weighted-v1`: pure computation on a judge_action() result dict.

Design (docs/20_cham_diem_va_day_hoc.md section 3):
  * One criterion = one core check. pass -> s=1, fail -> s=0 (binary until checks record
    their limit AND bad direction; then graded bands can replace s without changing this API).
  * Unobserved (status unknown) criteria are DROPPED from numerator and denominator of the
    headline - never counted as 0 and never as full marks - and are shown through coverage
    and a [low, high] range (low: unknown=0, high: unknown=1).
  * Consistency with the verdict: SAI caps at 6.9, KHONG_DU_DU_LIEU withholds the score.
  * The score is labelled provisional: thresholds are mostly heuristic and uncalibrated.
No file/network access; weights come from score_weights.yaml (or an explicit mapping).
"""
import math
from pathlib import Path

import yaml

SCHEMA_VERSION = "1.2"   # 1.2: criteria status "near_threshold" (+ near_threshold details)
SCHEME = "nits-weighted-v1"
_WEIGHTS = yaml.safe_load(Path(__file__).with_name("rules").joinpath(
    "score_weights.yaml").read_text(encoding="utf-8"))
BANDS = tuple((b["min"], b["band"], b["label_vi"]) for b in _WEIGHTS["bands"]["value"])


def band(score):
    for lower, name, label in BANDS:
        if score >= lower:
            return name, label
    return BANDS[-1][1], BANDS[-1][2]


def _weight(key, weights):
    table = weights if weights is not None else _WEIGHTS["weights"]["value"]
    return float(table.get(key, _WEIGHTS["default_core_weight"]["value"]))


def score_result(result, weights=None):
    """Add `score`, `criteria` and `schema_version` to a result (in place) and return it."""
    checks = result.get("quality", {}).get("checks", {})
    cap = _WEIGHTS["sai_cap"]["value"]
    criteria = []
    for key, item in checks.items():
        if not item.get("core"):
            continue                                     # diagnostics never enter the score
        status = item.get("status")
        s = 1.0 if status == "pass" else 0.0 if status == "fail" else None
        near = item.get("near_threshold") if s is None else None
        criteria.append(dict(
            id=key, tier=item.get("tier", "P"), core=True, weight=_weight(key, weights),
            status=("pass" if s == 1.0 else "fail" if s == 0.0 else
                    "near_threshold" if near else "not_observable"),
            near_threshold=near,
            s=s, value=item.get("value"), frame=item.get("frame"),
            reason_not_observed=item.get("reason") if s is None else None,
            textbook_lines=item.get("textbook_lines")))
    seen = [c for c in criteria if c["s"] is not None]
    w_all = sum(c["weight"] for c in criteria)
    w_seen = sum(c["weight"] for c in seen)
    gained = sum(c["weight"] * c["s"] for c in seen)
    verdict = result.get("verdict")
    score = dict(scheme=SCHEME, status="provisional_uncalibrated",
                 label_vi="Điểm khung xương (số tiêu chí đo được / tổng)",
                 n_evaluated=len(seen), n_total=len(criteria),
                 coverage_weight=(w_seen / w_all) if w_all else 0.0,
                 value_10=None, range_10=None, band=None, band_vi=None,
                 display="withheld", withheld_reason=None, cap_applied=None)
    if verdict == "KHONG_DU_DU_LIEU" or not seen or not w_all:
        score["withheld_reason"] = ("Chưa đủ tiêu chí đo được để chấm điểm"
                                    if verdict == "KHONG_DU_DU_LIEU" else "Không có tiêu chí nào đo được")
    else:
        value = 10.0 * gained / w_seen
        if verdict == "SAI" and value > cap:
            score["cap_applied"], value = f"SAI: tối đa {cap}", float(cap)
        low = 10.0 * gained / w_all
        high = 10.0 * (gained + (w_all - w_seen)) / w_all
        if verdict == "SAI":
            low, high = min(low, cap), min(high, cap)
        rounded = round(value * 2) / 2                       # nearest 0.5: pose error does not justify more
        if verdict == "SAI":
            rounded = min(rounded, math.floor(cap * 2) / 2)  # rounding must never lift a capped score over the cap
        name, label = band(rounded)                          # band always matches the displayed value
        score.update(value_raw=value, range_10=[round(low, 1), round(high, 1)])
        enough = score["coverage_weight"] >= _WEIGHTS["min_coverage_for_value"]["value"]
        if not enough:
            # Too little was measurable to grade honestly: show only what was measured and the range.
            score.update(display="coverage_low", partial_value_10=rounded,
                         withheld_reason="Mới đo được một phần tiêu chí; chưa xếp loại")
        else:
            wide = (high - low) > _WEIGHTS["max_range_for_value"]["value"]
            score.update(value_10=rounded, band=name, band_vi=label,
                         display="band_only" if wide else "value")
    score["summary_vi"] = (
        f"Đạt {sum(c['s'] == 1.0 for c in seen)}/{len(seen)} tiêu chí đã đo "
        f"({len(seen)}/{len(criteria)} tiêu chí có thể kiểm tra)" if seen else
        "Chưa có tiêu chí nào đo được")
    result["score"] = score
    result["criteria"] = criteria
    result["schema_version"] = SCHEMA_VERSION
    return result
