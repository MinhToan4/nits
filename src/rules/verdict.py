"""Shared evidence policy. DUNG means only that evaluated core proxies passed.

Core tiers describe the *whole prerequisite*, not just the final measurement:
P = COCO-17 pose, B = ball, R = external context/events, H = hand landmarks.
Coverage denominators stay fixed, including on early exits and missing data.
"""
from pathlib import Path

import yaml


THRESHOLDS = yaml.safe_load(Path(__file__).with_name(
    "verdict_thresholds.yaml").read_text(encoding="utf-8"))
LIMIT = {key: item["value"] for key, item in THRESHOLDS.items()}
TIERS = frozenset(("P", "B", "R", "H"))


def apply_verdict(out, core_tiers, *, quality_ok, quality_reason="",
                  check_tiers=None, overrides=None):
    """Finalize an existing result in place, retaining legacy fields.

    ``core_tiers`` is a fixed per-action {check: tier} mapping. Noncore
    diagnostics never change coverage or verdict. Overrides, if used, contain
    YAML entries with value/unit/source for this action's policy thresholds.
    The module supplies its existing prerequisite/event quality gate explicitly.
    """
    limits = dict(LIMIT)
    if overrides:
        limits.update({key: entry["value"] for key, entry in overrides.items()})
    tiers = dict(check_tiers or {})
    tiers.update(core_tiers)
    if any(tier not in TIERS for tier in tiers.values()):
        raise ValueError("Check tiers must be P, B, R or H")
    q = out["quality"]
    checks = q["checks"]
    for key in core_tiers:
        checks.setdefault(key, dict(status="unknown", reason=quality_reason or
                                   "Required event or supported pose unavailable"))
    for key, item in checks.items():
        item["tier"] = tiers.get(key, item.get("tier", "P"))
        item["core"] = key in core_tiers
        if item["tier"] not in TIERS:
            raise ValueError("Check tiers must be P, B, R or H")
    for error in out["errors"]:
        evidence = error.get("evidence", {})
        key = evidence.get("rule", evidence.get("check"))
        if key in checks:
            evidence["tier"] = checks[key]["tier"]
    evaluated = [key for key in core_tiers if checks[key]["status"] in ("pass", "fail")]
    pose = [key for key, tier in core_tiers.items() if tier == "P"]
    evaluated_pose = [key for key in evaluated if core_tiers[key] == "P"]
    coverage_p = len(evaluated_pose) / len(pose) if pose else 0.0
    coverage_all = len(evaluated) / len(core_tiers) if core_tiers else 0.0
    q["unknown"] = [key for key, item in checks.items() if item["status"] == "unknown"]
    # Both historical spellings are retained for consumers of different modules.
    out["unchecked"] = [dict(check=key, rule=key, tier=checks[key]["tier"],
                             reason=checks[key]["reason"]) for key in q["unknown"]]
    q.update(core_evaluated=len(evaluated), core_total=len(core_tiers),
             evaluable_P=len(evaluated_pose), total_P=len(pose),
             min_evaluable_P=limits["min_evaluable_P"],
             coverage_threshold=limits["coverage_P_threshold"],
             coverage_P_threshold=limits["coverage_P_threshold"],
             quality_gate_passed=bool(quality_ok), quality_gate_reason=quality_reason,
             verdict_scope="Evaluated 2D proxies only; DUNG is not full certainty")
    q["policy_thresholds"] = {key: dict(entry) for key, entry in THRESHOLDS.items()}
    if overrides:
        q["policy_thresholds"].update({key: dict(entry) for key, entry in overrides.items()})
    out.update(coverage=coverage_p, coverage_P=coverage_p, coverage_all=coverage_all)
    failed = [key for key in evaluated if checks[key]["status"] == "fail"]
    if failed:
        verdict = "SAI"
    elif (not quality_ok or not core_tiers or
          len(evaluated_pose) < limits["min_evaluable_P"] or
          coverage_p < limits["coverage_P_threshold"]):
        verdict = "KHONG_DU_DU_LIEU"
    else:
        verdict = "DUNG"
    out["verdict"] = verdict
    # Evidence is capped by the WEAKEST coverage: a clip judged on 2 of 11 checks
    # (ball/hand/event checks unknown) must not be labelled high evidence.
    evidence_cov = min(coverage_p, coverage_all)
    out["evidence_level"] = ("thap" if evidence_cov < limits["evidence_medium"] else
                             "trung_binh" if evidence_cov < limits["evidence_high"] else "cao")
    labels = {"P": "khung xương hoặc góc nhìn", "B": "bóng",
              "R": "bối cảnh hoặc thời điểm sự kiện", "H": "bàn tay/ngón tay"}
    unknown_tiers = {checks[key]["tier"] for key in q["unknown"]}
    missing = ", ".join(labels[tier] for tier in ("P", "B", "H", "R") if tier in unknown_tiers)
    unverified = ", ".join(labels[tier] for tier in ("B", "H", "R") if tier in unknown_tiers)
    out["evidence_note_vi"] = ("Chưa kiểm tra: " + unverified +
                               "; mức bằng chứng chỉ mô tả độ phủ của pose." if unverified else
                               "Mức bằng chứng chỉ mô tả độ phủ của pose, không phải độ chắc chắn.")
    count = f"{len(evaluated_pose)}/{len(pose)} tiêu chí đo được bằng khung xương"
    if verdict == "DUNG":
        message = f"ĐÚNG theo {count} đã đánh giá, chưa bảo đảm toàn bộ kỹ thuật"
    elif verdict == "SAI":
        names = [error["name_vi"] for error in out["errors"]
                 if error.get("evidence", {}).get("rule", error.get("evidence", {}).get("check")) in failed]
        message = f"SAI ở tiêu chí đã đo ({', '.join(names or failed)}), với {count} đã đánh giá"
    else:
        message = f"CHƯA ĐỦ DỮ LIỆU với {count} đã đánh giá"
        if not quality_ok:
            message += " vì chất lượng hoặc sự kiện hành động chưa đủ tin cậy"
    out["message_vi"] = message + ("; chưa kiểm tra: " + missing if missing else "") + "."
    return out
