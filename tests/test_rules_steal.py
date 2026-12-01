"""Synthetic-only action clips; no measured real-video accuracy."""
import json
from pathlib import Path
import numpy as np
import pytest
from src.rules.steal import SUPPORTED, THRESHOLDS, judge_steal
from tests.test_rules_defense import make_slide


def action_clip(action='H2', T=120):
    p,c,fps=make_slide(T=T,profile=True)
    # Remove the helper's global translation; start from a static body.
    p[:,:,0]-=(np.arange(T)/fps*.6*100)[:,None]
    if not T:
        return p,c,fps
    phase=np.sin(np.linspace(0,np.pi,T))
    advance=60*phase
    p[:,:,0]+=advance[:,None]
    if action=='H2':
        p[:,[9,10],0]+=(50*phase)[:,None]
    if action=='H3':
        # Front-facing reach is allowed, with a straight left elbow.
        p[:,10]=p[:,12]
        p[:,9,0]=p[:,5,0]+80
        p[:,9,1]=p[:,5,1]
        p[:,7]=(p[:,5]+p[:,9])/2
    return p,c,fps


@pytest.mark.parametrize('action',SUPPORTED)
def test_base_not_sai_and_traceability(action):
    p,c,fps=action_clip(action)
    r=judge_steal(p,c,fps,action)
    assert r['verdict']!='SAI',r
    json.dumps(r,allow_nan=False)
    lines=Path('docs/source_text/giao_trinh_bong_ro.txt').read_bytes().decode('utf-8').split('\n')
    for item in list(r['quality']['checks'].values())+r['unchecked']+r['errors']:
        assert item['textbook_lines']
        assert all(lines[n-1].strip() for n in item['textbook_lines'])


@pytest.mark.parametrize('action,perturb,code',[
 ('H2','step','H2_step'),('H2','reach','H2_reach'),('H2','lunge','H2_lunge'),
 ('H3','elbow','H3_reach'),('H3','knee','H3_knee'),('H3','return','H3_return')])
def test_pose_perturbations(action,perturb,code):
    p,c,fps=action_clip(action)
    assert judge_steal(p,c,fps,action)['verdict']=='DUNG'
    if perturb=='step':
        p[:,[15,16],0]=p[0,[15,16],0]
    elif perturb=='reach':
        p[:,[9,10]]=p[0,[9,10]]
    elif perturb=='lunge':
        shift=p[:,[11,12],0].mean(axis=1)-p[0,[11,12],0].mean()
        p[:,:15,0]-=shift[:,None]
    elif perturb=='elbow':
        p[:,7]=(p[:,5]+p[:,9])/2+np.array([0,60])
    elif perturb=='knee':
        p[:,13]=(p[:,11]+p[:,15])/2
        p[:,14]=(p[:,12]+p[:,16])/2
    else:
        p[-30:,[15,16],0]+=60
    r=judge_steal(p,c,fps,action)
    assert r['verdict']=='SAI',r
    assert code in {e['code'] for e in r['errors']}
    assert all(e['textbook_lines']==e['evidence']['textbook_lines'] for e in r['errors'])


@pytest.mark.parametrize('action',SUPPORTED)
@pytest.mark.parametrize('T',[0,1,2,5,120])
def test_nan_short_low_coverage(action,T):
    p,c,fps=action_clip(action,T=T)
    p[:]=np.nan
    r=judge_steal(p,c,fps,action)
    assert r['verdict']=='KHONG_DU_DU_LIEU'
    assert r['coverage']==0
    assert r['unchecked']
    json.dumps(r,allow_nan=False)


@pytest.mark.parametrize('action',SUPPORTED)
def test_low_confidence_and_nonfinite(action):
    p,c,fps=action_clip(action)
    c[:]=0
    assert judge_steal(p,c,fps,action)['verdict']=='KHONG_DU_DU_LIEU'
    c[:]=np.nan
    assert judge_steal(p,c,fps,action)['verdict']=='KHONG_DU_DU_LIEU'


def test_missing_wrist_or_gap_does_not_imply_incorrect_arm():
    p,c,fps=action_clip()
    p[40:50,9]=np.nan
    r=judge_steal(p,c,fps,'H2')
    assert r['quality']['checks']['reach']['status']=='unknown'
    assert r['verdict']!='SAI'


@pytest.mark.parametrize('action',['H4','H5','H6'])
def test_no_unrelated_arm_rule_or_fake_opponent_distance(action):
    p,c,fps=action_clip(action)
    p[:,[9,10]]=p[:,[11,12]]
    r=judge_steal(p,c,fps,action)
    assert r['verdict']=='KHONG_DU_DU_LIEU'
    assert not r['errors']
    assert all(x['tier'] in ('B','H','R') for x in r['unchecked'])


def test_view_turn_scale_gaps_abstain():
    p,c,fps=make_slide(raised=False)
    assert judge_steal(p,c,fps,'H2')['verdict']=='KHONG_DU_DU_LIEU'
    p,c,fps=action_clip()
    p[60:,0,0]-=70
    assert judge_steal(p,c,fps,'H2')['verdict']=='KHONG_DU_DU_LIEU'
    p,c,fps=action_clip()
    p*=np.linspace(.7,1.4,len(p))[:,None,None]
    assert judge_steal(p,c,fps,'H2')['verdict']=='KHONG_DU_DU_LIEU'


def test_h1_visible_turn_is_positive_only_and_never_claims_timing():
    p,c,fps=make_slide()
    factor=np.linspace(1,.1,len(p))
    for ids in ([5,6],[11,12]):
        mid=p[:,ids,0].mean(axis=1)
        for j in ids:
            p[:,j,0]=mid+(p[:,j,0]-mid)*factor
    r=judge_steal(p,c,fps,'H1')
    assert r['quality']['checks']['body_turn']['status']=='pass'
    assert r['quality']['checks']['turn_timing']['status']=='unknown'
    assert r['verdict']=='KHONG_DU_DU_LIEU'  # only one P check; shared minimum unchanged
    p,c,fps=make_slide()
    r=judge_steal(p,c,fps,'H1')
    assert r['quality']['checks']['body_turn']['status']=='unknown'
    assert not r['errors']


def test_invariance_no_mutation_and_configuration():
    p,c,fps=action_clip()
    original=p.copy()
    a=judge_steal(p,c,fps,'H2')
    b=judge_steal(p*2+np.array([80,170]),c,fps,'H2')
    assert a['verdict']==b['verdict']
    np.testing.assert_array_equal(p,original)
    for entry in THRESHOLDS.values():
        assert set(entry)=={'value','unit','source'}
        assert entry['source']=='heuristic - needs calibration'
    with pytest.raises(ValueError):
        judge_steal(p,c,0,'H2')
    with pytest.raises(ValueError):
        judge_steal(p[:,:16],c,fps,'H2')
