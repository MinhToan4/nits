"""Software sensitivity tests only; no real passing/catching clips available."""
import json
from pathlib import Path

import numpy as np
import pytest

from src.rules.passing import SPECS, SUPPORTED, THRESHOLDS, judge_passing


def synthetic(action="C1", fps=30):
    n = 90
    p = np.zeros((n, 17, 2), dtype=float)
    points = {0:(0,-.4), 5:(-.3,0), 6:(.3,0), 11:(-.2,1), 12:(.2,1),
              13:(-.5,1.8), 14:(.5,1.8), 15:(-.3,2.6), 16:(.3,2.6)}
    for j, xy in points.items():
        p[:, j] = xy
    if action == "C4":
        p[:, 15, 0] = -.5
        p[:, 16, 0] = .5
    # A smooth arm unfold with a small recovery gives an interior event.
    t = np.arange(n) / fps
    u = np.clip((t-.4)/.7, 0, 1)
    u = u*u*(3-2*u)
    u -= .04*np.clip((t-2)/.3, 0, 1)
    for s,e,w,sign in ((5,7,9,-1),(6,8,10,1)):
        active = action not in ("C5", "C6", "C7", "C8", "B2") or s == 6
        theta = np.deg2rad(70 - (65*u if active else np.zeros_like(u)))
        # Upper/forearm lengths .7, bent down then straight sideways.
        p[:, e] = p[:, s] + np.stack([sign*.7*np.cos(theta), .7*np.sin(theta)], axis=1)
        p[:, w] = p[:, e] + np.stack([sign*.7*np.cos(theta), -.7*np.sin(theta)], axis=1)
    if action == "C3":
        a = np.deg2rad(90*u)
        for s,e,w in ((5,7,9),(6,8,10)):
            p[:,e] = p[:,s] + [0,-.7]
            p[:,w] = p[:,e] + np.stack([.7*np.cos(a),-.7*np.sin(a)],axis=1)
    return p*100+[250,100], np.ones((n,17)), fps


def profile(p):
    """Narrow projected torso; maintain all arm vectors for profile knee tests."""
    p=p.copy()
    for ids,dx in (([5,7,9],20),([6,8,10],-20)):
        p[:,ids,0]+=dx
    return p


@pytest.mark.parametrize("action", list(SUPPORTED))
def test_base_does_not_fail(action):
    p,c,fps=synthetic(action)
    original=p.copy()
    out=judge_passing(p,c,fps,action)
    assert out["verdict"] != "SAI", out
    assert out["quality"]["validation"] == "synthetic only; no real passing clip"
    np.testing.assert_array_equal(original,p)
    json.dumps(out,allow_nan=False)


@pytest.mark.parametrize("action", ["B1","B2","C1","C6","C7"])
def test_straight_knees_flip_with_traceable_error(action):
    p,c,fps=synthetic(action)
    p=profile(p)
    assert judge_passing(p,c,fps,action)["verdict"] != "SAI"
    for h,k,a in ((11,13,15),(12,14,16)):
        p[:,k]=(p[:,h]+p[:,a])/2
    out=judge_passing(p,c,fps,action)
    assert out["verdict"] == "SAI"
    err=next(e for e in out["errors"] if e["code"]==action+"_knees_flexed_proxy")
    assert err["textbook_lines"] == SPECS[action]["knees_flexed"]["textbook_lines"]
    assert err["value"]>err["threshold"]["value"]


def test_bent_arm_flip():
    p,c,fps=synthetic()
    base=judge_passing(p,c,fps,"C1")
    assert base["quality"]["checks"]["arm_extension"]["status"]=="pass"
    # Same limb lengths, real unfolding motion, but final elbow stays bent.
    t=np.arange(len(p))/fps
    u=np.clip((t-.4)/.7,0,1); u=u*u*(3-2*u)
    u-=.04*np.clip((t-2)/.3,0,1)
    theta=np.deg2rad(70-25*u)
    for s,e,w,sign in ((5,7,9,-1),(6,8,10,1)):
        p[:,e]=p[:,s]+100*np.stack([sign*.7*np.cos(theta), .7*np.sin(theta)],axis=1)
        p[:,w]=p[:,e]+100*np.stack([sign*.7*np.cos(theta),-.7*np.sin(theta)],axis=1)
    out=judge_passing(p,c,fps,"C1")
    assert any(e["code"]=="C1_arm_extension_proxy" for e in out["errors"]),out


def test_no_rotation_penalty_or_invented_finish_step_chain():
    p,c,fps=synthetic("C5")
    # Shoulder-versus-hip line angle changes by a large projected amount.
    p[:,5,1]-=np.linspace(0,40,len(p))
    out=judge_passing(p,c,fps,"C5")
    assert not any(e["code"]=="C5b" for e in out["errors"])
    assert out["quality"]["checks"]["awkward_twist"]["status"]=="unknown"
    for action in ("C1","C3","C5","C6","C7"):
        out=judge_passing(*synthetic(action),action)
        assert not {"finish_position","step_in","kinetic_chain","trunk_twist"} & out["quality"]["checks"].keys()


@pytest.mark.parametrize("action,code",[("B1","B1a"),("B1","B1b"),("B2","B2a"),("B2","B2b")])
def test_catch_codes_are_sensor_unknown(action,code):
    out=judge_passing(*synthetic(action),action)
    item=next(v for v in out["quality"]["checks"].values() if v.get("code")==code)
    assert item["status"]=="unknown"
    assert item["tier"] in ("B","H")
    assert not any(e["code"]==code for e in out["errors"])


@pytest.mark.parametrize("action",list(SUPPORTED))
@pytest.mark.parametrize("mode",["nan","short","empty","low","missing_legs"])
def test_missing_data_and_low_coverage(action,mode):
    p,c,fps=synthetic(action)
    if mode=="nan": p[:]=np.nan
    elif mode=="low": c[:]=0
    elif mode=="short": p,c=p[:2],c[:2]
    elif mode=="empty": p,c=p[:0],c[:0]
    else: c[:,[7,8,9,10,13,14,15,16]]=0
    out=judge_passing(p,c,fps,action)
    assert out["verdict"]=="KHONG_DU_DU_LIEU",out
    json.dumps(out,allow_nan=False)


@pytest.mark.parametrize("action",list(SUPPORTED))
def test_all_checks_cite_real_read_source_lines(action):
    out=judge_passing(*synthetic(action),action)
    text=Path("docs/source_text/giao_trinh_bong_ro.txt").read_bytes().decode("utf-8").split("\n")
    for item in list(out["quality"]["checks"].values())+out["errors"]+out["unchecked"]:
        assert item["textbook_lines"]
        assert all(text[n-1].strip() for n in item["textbook_lines"])


def test_threshold_metadata_and_units():
    assert all(set(v)=={"value","unit","source"} for v in THRESHOLDS.values())
    assert all(v["source"]=="heuristic - needs calibration" for v in THRESHOLDS.values())


def test_elbows_tucked_and_unobservable_5cm():
    p,c,fps=synthetic("C3")
    # Fixed upper arms vertical; forearms unfold from horizontal to upward.
    t=np.arange(len(p))/fps
    u=np.clip((t-.4)/.7,0,1); u-=.04*np.clip((t-2)/.3,0,1)
    a=np.deg2rad(90*u)
    for s,e,w in ((5,7,9),(6,8,10)):
        p[:,e]=p[:,s]+[0,-70]
        p[:,w]=p[:,e]+np.stack([70*np.cos(a),-70*np.sin(a)],axis=1)
    out=judge_passing(p,c,fps,"C3")
    assert out["verdict"]!="SAI",out
    assert out["quality"]["checks"]["elbows_tucked"]["status"]=="pass"
    assert out["quality"]["checks"]["overhead_ball"]["status"]=="unknown"
    # Both upper arms remain long but project well away from armpits.
    p[:,7,0]+=60; p[:,9,0]+=60
    p[:,8,0]+=60; p[:,10,0]+=60
    out=judge_passing(p,c,fps,"C3")
    assert any(e["code"]=="C3_elbows_tucked_proxy" for e in out["errors"])


def test_scale_translation_mirror_and_partial_occlusion():
    p,c,fps=synthetic()
    base=judge_passing(p,c,fps,"C1")
    for transform in (p*2+[30,50],p*np.array([-1,1])):
        out=judge_passing(transform,c,fps,"C1")
        assert out["verdict"]==base["verdict"]
    c[20,9]=0
    out=judge_passing(p,c,fps,"C1")
    assert out["quality"]["checks"]["arm_extension"]["status"]=="unknown"


def test_failure_precedes_insufficient_coverage():
    p,c,fps=synthetic("C1")
    p=profile(p)
    for h,k,a in ((11,13,15),(12,14,16)): p[:,k]=(p[:,h]+p[:,a])/2
    c[:,[7,8,9,10]]=0
    out=judge_passing(p,c,fps,"C1")
    assert out["verdict"]=="SAI"


def test_frontal_straight_legs_are_not_assumed_unflexed():
    p,c,fps=synthetic()
    for h,k,a in ((11,13,15),(12,14,16)): p[:,k]=(p[:,h]+p[:,a])/2
    out=judge_passing(p,c,fps,"C1")
    assert out["quality"]["checks"]["knees_flexed"]["status"]=="unknown"
    assert "sagittal" in out["quality"]["checks"]["knees_flexed"]["reason"]
    assert not any(e["code"]=="C1_knees_flexed_proxy" for e in out["errors"])
