"""Permanent citation contract. Count LF bytes, preserving embedded standalone CRs."""
import re
import unicodedata
from pathlib import Path

import numpy as np
import pytest

from src.rules.registry import _MODULES

SOURCE = (Path(__file__).resolve().parents[1] / "docs/source_text/giao_trinh_bong_ro.txt").read_bytes().decode("utf-8").split("\n")
RANGES = dict(A=(99,161), B=(163,204), C=(205,352), D=(353,411), E=(412,592),
              F=(593,623), G=(624,662), H=(663,697), I=(698,753))


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower().replace(chr(273), "d"))
                   if unicodedata.category(c) != "Mn")


def substantive(line):
    # Some LF lines contain a caption/table heading AND technical clauses separated
    # by CR. Reject heading-only lines, not the substantive clauses on such lines.
    for part in line.split("\r"):
        part = fold(part.strip())
        if not part:
            continue
        if part in {"dac diem di chuyen", "toc do bay cua bong", "huong bong den",
                    "huong di chuyen cua dong doi", "cu ly den", "huong toi ro", "cung huong di chuyen"}:
            continue
        raw_part = next((x.strip() for x in line.split("\r") if fold(x.strip()) == part), "")
        if any(c.isalpha() for c in raw_part) and raw_part.isupper():
            continue
        if re.match(r"^(hinh \d|cau hoi|nhung sai lam|phuong phap sua chua|\*|[ivx]+\.|\d+(?:\.\s*\d+)+\.?\s)", part):
            continue
        if len(part.split()) >= 4:
            return True
    return False


def validate_lines(action, key, lines):
    lo, hi = RANGES[action[0]]
    for n in lines:
        assert isinstance(n, int) and not isinstance(n, bool), (action, key, n)
        assert lo <= n <= hi or (action.startswith("I") and 624 <= n <= 662), (action, key, n)
        assert SOURCE[n-1].strip() and substantive(SOURCE[n-1]), (action, key, n, SOURCE[n-1])


@pytest.mark.parametrize("module,entry", _MODULES, ids=lambda x: getattr(x, "__name__", str(x)))
def test_static_citation_manifest(module, entry):
    assert isinstance(module.TEXTBOOK_LINES, dict)
    assert set(module.TEXTBOOK_LINES) == set(module.SUPPORTED)
    for action, checks in module.TEXTBOOK_LINES.items():
        for key, lines in checks.items():
            assert isinstance(lines, list)
            validate_lines(action, key, lines)


def assert_result(module, result):
    action = result["action"]
    table = module.TEXTBOOK_LINES[action]
    for key, item in result["quality"]["checks"].items():
        lines = item.get("textbook_lines", [])
        if item["status"] in ("pass", "fail"):
            assert lines, (module.__name__, action, key)
            assert key in table and lines == table[key], (action, key, lines)
        validate_lines(action, key, lines)
    for error in result["errors"]:
        key = error["evidence"].get("rule", error["evidence"].get("check"))
        assert error["textbook_lines"] == error["evidence"]["textbook_lines"] == table[key]
        assert error["textbook_lines"]


@pytest.mark.parametrize("module,entry", _MODULES, ids=lambda x: getattr(x, "__name__", str(x)))
def test_runtime_checks_cannot_escape_manifest(module, entry):
    # Both frontal/profile geometry and temporal motion, plus failures and missing
    # input. Real fixtures exercise action/event segmentation in addition to this.
    n = 90
    p = np.zeros((n,17,2))
    p[:] = [[0,160],[-10,155],[10,155],[-20,170],[20,170],[-20,200],[20,200],
            [-30,250],[30,140],[-20,270],[40,100],[-15,300],[15,300],[-15,370],[15,370],[0,450],[30,450]]
    p[:,:,1] -= (np.maximum(0, 1 - np.abs(np.arange(n)-45)/15)*60)[:,None]
    variants = [p, p*np.array([3,1]), p.copy(), p[:0], np.full_like(p,np.nan)]
    variants[2][:,7:11,1] += 250
    for action in module.SUPPORTED:
        for pose in variants:
            assert_result(module, entry(pose, np.ones(pose.shape[:2]), 30, action))
    for name in ("s001","s003","s006","s008"):
        path = Path(__file__).resolve().parents[1] / "data/open/plos" / (name+"_pose.npz")
        if path.exists():
            with np.load(path, allow_pickle=False) as d:
                for action in module.SUPPORTED:
                    assert_result(module, entry(d["kp2d"], d["conf"], float(d["fps"]), action))


# Read and verified against the actual clauses, not merely their line ranges.
SPOT_CHECKS = [
 ("A0","knee_flexion","goi"), ("A2","initial_steps","buoc"),
 ("A4","foot_direction","mui chan"), ("A6","arm_swing","vung"),
 ("A10","bobbing","nhap nho"), ("B1","stance_width","bang vai"),
 ("B2","give_and_pull","hoan xung"), ("C1","arm_extension","duoi"),
 ("C2","bounce_location","2/3"), ("C3","elbows_tucked","nach"),
 ("C4","stance_width","hon vai"), ("C5","rotation_toward_target","xoay"),
 ("C6","arm_extension","thang"), ("C8","wrist_snap","co tay"),
 ("C9","behind_back_variant","sau lung"), ("E1","final_body","vuon thang"),
 ("E2","early_forearm","qua som"), ("E3","drift","nghieng than nguoi ra sau"),
 ("E4","knee_drive","dui"), ("E6","takeoff_foot","buoc chan"),
 ("F1","pivot_release","chan tru"), ("G2","width","hon vai"),
 ("H3","reach","tay duoi thang"), ("I1_MEDIUM","knee","goi khuyu"),
 ("I3","hands","hai tay dang ngang"),
]


@pytest.mark.parametrize("action,key,keyword", SPOT_CHECKS)
def test_verified_topic_spot_checks(action, key, keyword):
    module = next(m for m, _ in _MODULES if action in m.SUPPORTED)
    lines = module.TEXTBOOK_LINES[action][key]
    assert any(keyword in fold(SOURCE[n-1]) for n in lines), (action,key,lines,keyword)


def test_guard_rejects_reported_e4_regression_and_heading_only_lines():
    for n in (756,757,759,782,878):
        with pytest.raises(AssertionError):
            validate_lines("E4", "knee_drive", [n])
    assert not substantive("* Phan tich ky thuat")
    assert not substantive("2.4.4. Di dong 2 buoc nem ro 1 tay tren cao")
    assert not substantive("Cau hoi on tap")


@pytest.mark.parametrize("action,line", [("A0",99),("B1",163),("B1",172),("C1",205),
    ("D1",353),("E4",506),("F1",593),("G1",624),("H1",663),("I1",698)])
def test_guard_rejects_in_group_headings(action,line):
    with pytest.raises(AssertionError): validate_lines(action,"fault",[line])
