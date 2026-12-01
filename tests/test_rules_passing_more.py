"""Synthetic-only coverage for added passing actions; no accuracy claim."""
import json
from pathlib import Path

import numpy as np
import pytest

from tests.test_rules_passing import synthetic, profile
from src.rules.passing_more import SPECS, SUPPORTED, THRESHOLDS, judge_passing_more


@pytest.mark.parametrize("action",list(SUPPORTED))
def test_base_and_traceability(action):
    out=judge_passing_more(*synthetic(action),action)
    assert out["verdict"]!="SAI",out
    assert out["errors"]==[]
    text=Path("docs/source_text/giao_trinh_bong_ro.txt").read_bytes().decode("utf-8").split("\n")
    for item in list(out["quality"]["checks"].values())+out["unchecked"]:
        assert item["textbook_lines"]
        assert all(text[n-1].strip() for n in item["textbook_lines"])
    json.dumps(out,allow_nan=False)


@pytest.mark.parametrize("action",["C2","C4"])
def test_knee_perturbation(action):
    p,c,fps=synthetic(action)
    p=profile(p)
    for h,k,a in ((11,13,15),(12,14,16)): p[:,k]=(p[:,h]+p[:,a])/2
    out=judge_passing_more(p,c,fps,action)
    assert out["verdict"]=="SAI"
    assert any(e["code"]==action+"_knees_flexed_proxy" for e in out["errors"])


def test_distinct_shoulder_width_vs_wider_than_shoulders():
    p,c,fps=synthetic("C2")
    assert judge_passing_more(p,c,fps,"C2")["quality"]["checks"]["stance_width"]["status"]=="pass"
    out=judge_passing_more(p,c,fps,"C4")
    assert any(e["code"]=="C4_stance_width_proxy" for e in out["errors"])
    p,c,fps=synthetic("C4")
    assert judge_passing_more(p,c,fps,"C4")["verdict"]!="SAI"
    # More than shoulder width has no invented maximum-width failure.
    p[:,15,0]-=100; p[:,16,0]+=100
    assert judge_passing_more(p,c,fps,"C4")["quality"]["checks"]["stance_width"]["status"]=="pass"


def test_c2_copy_paste_is_hand_unknown_not_catch_or_symmetry_proxy():
    out=judge_passing_more(*synthetic("C2"),"C2")
    check=out["quality"]["checks"]["even_force_wrist_fingers"]
    assert check["code"]=="C2b" and check["tier"]=="H" and check["status"]=="unknown"
    assert check["textbook_lines"]==[256,260,261]
    assert "force" in check["reason"]


@pytest.mark.parametrize("action",list(SUPPORTED))
@pytest.mark.parametrize("mode",["nan","short","empty","low","foreshortened"])
def test_abstains_for_missing_data(action,mode):
    p,c,fps=synthetic(action)
    if mode=="nan": p[:]=np.nan
    elif mode=="short": p,c=p[:2],c[:2]
    elif mode=="empty": p,c=p[:0],c[:0]
    elif mode=="low": c[:]=0
    else:
        # All segment lengths collapse below visibility guard.
        p[:]=p[:,11,None,:]
    out=judge_passing_more(p,c,fps,action)
    assert out["verdict"]=="KHONG_DU_DU_LIEU",out
    json.dumps(out,allow_nan=False)


def test_c9_all_variants_require_other_sensors():
    out=judge_passing_more(*synthetic("C9"),"C9")
    assert out["verdict"]=="KHONG_DU_DU_LIEU"
    assert {"underhand_variant","behind_back_variant","over_shoulder_variant"} <= out["quality"]["checks"].keys()
    assert all(c["status"]=="unknown" for c in out["quality"]["checks"].values())
    assert all(c["tier"] in ("B","H","R") for c in out["unchecked"])


def test_c8_stance_error_is_measurable_but_wrist_errors_are_not():
    p,c,fps=synthetic("C8")
    p[:,15,0]-=50; p[:,16,0]+=50
    out=judge_passing_more(p,c,fps,"C8")
    assert out["verdict"]=="SAI"
    assert any(e["code"]=="C8_stance_width_proxy" for e in out["errors"])
    assert out["quality"]["checks"]["wrist_snap"]["status"]=="unknown"


def test_thresholds_have_provenance():
    assert all(set(v)=={"value","unit","source"} for v in THRESHOLDS.values())

