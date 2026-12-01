"""Event timing and controlled fault sensitivity; no accuracy claims."""
import json
from pathlib import Path

import numpy as np
import pytest

from src.events import C, THRESHOLDS, FOOT_IDS, foot_events, release_proxy
from src.rules.registry import judge_action, supported


def scene(n=120, *, frontal=False):
    p = np.tile(np.array([[35,150],[30,145],[40,145],[0,150],[0,150],
                         [-15,200],[15,200],[-40,250],[35,155],[-40,280],[45,110],
                         [-15,300],[15,300],[-100,370],[100,370],[-60,450],[60,450]],float),(n,1,1))
    if frontal:
        p[:,5,0],p[:,6,0] = -40,40
        p[:,9] = [-100,270]; p[:,10] = [100,270]
    f = np.empty((n,6,2))
    for s,ids in enumerate(FOOT_IDS):
        for j in ids:
            f[:,j] = p[:,15+s] + [25 if j < 4 else 0,10]
    return p,np.ones((n,17)),f,np.ones((n,6)),30.


def jump_scene(*, foot='both', landing_delay=0):
    p,c,f,fc,fps = scene()
    t=np.arange(len(p))
    height=np.maximum(0,1-np.abs(t-60)/20)*100
    p[:,:,1] -= height[:,None]
    # Distinct shooting wrist maximum near apex; other wrist stays low.
    p[:,9,1] = 280-height
    p[:,10,1] = 100-height-np.maximum(0,1-np.abs(t-60)/12)*30
    # Raised right swing thigh, then visible lowering at the wrist peak.
    p[45:61,14] = p[45:61,12]+[70,0]
    for s,ids in enumerate(FOOT_IDS):
        onset = 40 if foot=='both' or ('left','right')[s]==foot else 30
        lift=np.interp(t,[0,onset,60,80,len(t)-1],[0,0,100,0,0])
        if landing_delay and s==1:
            lift=np.interp(t,[0,onset,60,80+landing_delay,len(t)-1],[0,0,100,0,0])
        f[:,ids,1] -= lift[:,None]
    return p,c,f,fc,fps


def extras(f,fc,**kwargs):
    return dict(feet=f,feet_conf=fc,**kwargs)


def test_jump_contacts_takeoff_landing_and_proxy():
    p,c,f,fc,fps=jump_scene()
    e=foot_events(p,c,f,fc,fps)
    assert len(e['airborne'])==1,e
    j=e['primary_jump']
    assert j['takeoff_foot']=='both'
    assert abs(j['hip_apex_frame']-60)<=1
    assert j['landing_together'] is True
    assert all(e['feet'][s]['toe_off'] and e['feet'][s]['heel_strike'] for s in ('left','right'))
    r=release_proxy(p,c,fps,apex_frame=j['hip_apex_frame'])
    assert r['frame']==60 and r['shooting_hand']=='right' and r['is_proxy']


@pytest.mark.parametrize('foot',['left','right'])
def test_last_grounded_foot(foot):
    p,c,f,fc,fps=jump_scene(foot=foot)
    e=foot_events(p,c,f,fc,fps)
    assert e['primary_jump']['takeoff_foot']==foot,e


def test_walk_has_alternating_contacts_without_bilateral_flight():
    p,c,f,fc,fps=scene()
    for s,ids in enumerate(FOOT_IDS):
        for a in range(10+s*20,100,40):
            f[a:a+15,ids,1] -= (np.sin(np.linspace(0,np.pi,15))*60)[:,None]
    e=foot_events(p,c,f,fc,fps)
    assert not e['airborne']
    assert all(len(e['feet'][s]['heel_strike'])>=2 for s in ('left','right'))


def test_camera_shake_abstains_before_smoothing():
    p,c,f,fc,fps=jump_scene()
    shake=np.where(np.arange(len(p))%2,40.,-40.)
    p[:,:,1]+=shake[:,None];f[:,:,1]+=shake[:,None]
    e=foot_events(p,c,f,fc,fps)
    assert e['primary_jump'] is None and e['reliability']==0
    assert 'camera' in e['reason']
    assert np.isnan(e['contacts']).all()


def test_confidence_gap_cannot_be_an_airborne_event():
    p,c,f,fc,fps=jump_scene()
    fc[35:85] = 0
    e=foot_events(p,c,f,fc,fps)
    assert e['primary_jump'] is None
    assert np.isnan(e['contacts'][35:85]).all()


@pytest.mark.parametrize('n',[0,1,2,5,15])
def test_nan_short_and_all_registry_routes(n):
    p=np.full((n,17,2),np.nan);c=np.zeros((n,17))
    f=np.full((n,6,2),np.nan);fc=np.zeros((n,6))
    e=foot_events(p,c,f,fc,30)
    assert e['primary_jump'] is None and e['reason']
    for action in supported():
        out=judge_action(action,p,c,30,extras=extras(f,fc))
        assert out['verdict']=='KHONG_DU_DU_LIEU',(action,out)
        json.dumps(out,allow_nan=False)


def test_e3_two_foot_takeoff_fault_and_citations():
    p,c,f,fc,fps=jump_scene()
    base=judge_action('E3',p,c,fps,extras=extras(f,fc))
    assert base['quality']['checks']['takeoff_both']['status']=='pass'
    assert base['verdict']!='SAI',base
    p,c,f,fc,fps=jump_scene(foot='right')
    bad=judge_action('E3',p,c,fps,extras=extras(f,fc))
    assert bad['verdict']=='SAI',bad
    assert any(e['code']=='E3b' and e['textbook_lines']==[488] for e in bad['errors'])
    assert bad['quality']['checks']['apex_timing']['status']=='unknown'


def test_layup_opposite_takeoff_and_delayed_landing():
    p,c,f,fc,fps=jump_scene(foot='left')
    base=judge_action('E4',p,c,fps,extras=extras(f,fc,shooting_hand='right'))
    assert base['verdict']!='SAI',base
    assert base['quality']['checks']['takeoff_foot']['status']=='pass'
    assert base['quality']['checks']['gather_airborne']['tier']=='B'
    p,c,f,fc,fps=jump_scene(foot='right')
    bad=judge_action('E4',p,c,fps,extras=extras(f,fc,shooting_hand='right'))
    assert bad['verdict']=='SAI',bad
    assert any(e['code']=='E4a' and e['evidence']['rule']=='takeoff_foot' for e in bad['errors'])
    p,c,f,fc,fps=jump_scene(landing_delay=12)
    bad=judge_action('E4',p,c,fps,extras=extras(f,fc,shooting_hand='right'))
    assert any(e['evidence']['rule']=='landing' for e in bad['errors']),bad


def test_crossing_steps_flip_defense_code():
    p,c,f,fc,fps=scene(frontal=True)
    base=judge_action('G3',p,c,fps,extras=extras(f,fc))
    assert base['verdict']!='SAI',base
    p[35:65,15,0],p[35:65,16,0] = 90,-90
    for s,ids in enumerate(FOOT_IDS):
        f[35:65,ids,0] = p[35:65,15+s,0,None]
    bad=judge_action('G3',p,c,fps,extras=extras(f,fc))
    assert bad['verdict']=='SAI',bad
    assert any(e['code']=='G3a' and e['evidence']['rule']=='feet_crossing' for e in bad['errors'])


def test_missing_feet_keeps_declared_tier_and_precise_reason():
    p,c,_,_,fps=scene()
    out=judge_action('E3',p,c,fps)
    item=out['quality']['checks']['takeoff_both']
    assert item['tier']=='P' and item['status']=='unknown'
    assert item['reason']=='feet keypoints not supplied'


def stop_scene(simultaneous=False):
    p,c,f,fc,fps=scene()
    t=np.arange(len(p))
    p[:,:,0]+=np.minimum(t,60)[:,None]*2
    f[:,:,0]+=np.minimum(t,60)[:,None]*2
    for s,ids in enumerate(FOOT_IDS):
        a,b=(30,60) if simultaneous else ((20,40) if s==0 else (40,60))
        lift=np.interp(t,[0,a,(a+b)//2,b,len(t)-1],[0,0,80,0,0])
        f[:,ids,1]-=lift[:,None]
    return p,c,f,fc,fps


def test_two_step_stop_contacts_flip_with_simultaneous_stop():
    p,c,f,fc,fps=stop_scene()
    base=judge_action('A8',p,c,fps,extras=extras(f,fc))
    assert base['quality']['checks']['two_step_stop']['status']=='pass',base
    assert base['verdict']!='SAI',base
    p,c,f,fc,fps=stop_scene(simultaneous=True)
    bad=judge_action('A8',p,c,fps,extras=extras(f,fc))
    assert bad['verdict']=='SAI',bad
    assert any(e['code']=='A8a' and e['textbook_lines'] for e in bad['errors'])


@pytest.mark.parametrize('landing_delay',[0,8])
def test_jump_stop_allows_sequential_as_well_as_simultaneous_landing(landing_delay):
    p,c,f,fc,fps=jump_scene(foot='left',landing_delay=landing_delay)
    t=np.arange(len(p));shift=np.minimum(t,80+landing_delay)*2
    p[:,:,0]+=shift[:,None];f[:,:,0]+=shift[:,None]
    out=judge_action('A9',p,c,fps,extras=extras(f,fc))
    assert out['quality']['checks']['jump_stop']['status']=='pass',out
    assert not any(e['evidence']['rule']=='jump_stop' for e in out['errors'])


def test_extras_errors_pass_the_citation_guard():
    from tests.test_textbook_citations import assert_result
    from src.rules.registry import _MODULES
    p,c,f,fc,fps=jump_scene(foot='right',landing_delay=12)
    for module,entry in _MODULES:
        for action in module.SUPPORTED:
            result=entry(p,c,fps,action,extras=extras(f,fc,shooting_hand='right'))
            assert_result(module,result)
            json.dumps(result,allow_nan=False)


def test_pivot_forefoot_drift_ignores_heel_rotation():
    p,c,f,fc,fps=scene()
    base=judge_action('A10',p,c,fps,extras=extras(f,fc,pivot_foot='left'))
    assert base['verdict']!='SAI',base
    assert base['quality']['checks']['pivot_foot_drift']['status']=='pass'
    f[:,4,0] += np.sin(np.arange(len(p))/20)*15  # heel rotates around fixed toes
    rotate=judge_action('A10',p,c,fps,extras=extras(f,fc,pivot_foot='left'))
    assert rotate['quality']['checks']['pivot_foot_drift']['status']=='pass'
    f[60:, [0,2], 0]+=35
    bad=judge_action('A10',p,c,fps,extras=extras(f,fc,pivot_foot='left'))
    assert bad['verdict']=='SAI',bad
    assert any(e['code']=='A10a' and e['evidence']['rule']=='pivot_foot_drift' for e in bad['errors'])


def test_side_running_toes_face_motion_and_reverse_fault():
    p,c,f,fc,fps=scene(frontal=True)
    shift=np.arange(len(p))*2
    p[:,:,0]+=shift[:,None];f[:,:,0]+=shift[:,None]
    base=judge_action('A4',p,c,fps,extras=extras(f,fc))
    assert base['verdict']!='SAI',base
    assert base['quality']['checks']['foot_direction']['status']=='pass'
    for ids in FOOT_IDS:
        f[:,ids[:2],0]=f[:,ids[2],0,None]-25
    bad=judge_action('A4',p,c,fps,extras=extras(f,fc))
    assert bad['verdict']=='SAI',bad
    assert any(e['code']=='A4a' and e['evidence']['rule']=='foot_direction' for e in bad['errors'])


def test_thigh_lowering_requires_independent_ball_release():
    p,c,f,fc,fps=jump_scene(foot='left')
    proxy_only=judge_action('E4',p,c,fps,extras=extras(f,fc,shooting_hand='right'))
    assert proxy_only['quality']['checks']['thigh_lowering']['status']=='unknown'
    assert proxy_only['quality']['checks']['thigh_lowering']['tier']=='B'
    base=judge_action('E4',p,c,fps,extras=extras(f,fc,shooting_hand='right',release_frame=60))
    assert base['quality']['checks']['thigh_lowering']['status']=='pass',base
    p[45:76,14]=p[45:76,12]+[70,0]
    bad=judge_action('E4',p,c,fps,extras=extras(f,fc,shooting_hand='right',release_frame=60))
    assert bad['verdict']=='SAI',bad
    assert any(e['code']=='E4b' and e['evidence']['rule']=='thigh_lowering' for e in bad['errors'])
    assert bad['quality']['checks']['apex_timing']['status']=='unknown'


def gather_scene(third=False):
    p,c,f,fc,fps=jump_scene(foot='left')
    t=np.arange(len(p))
    for s,ids in enumerate(FOOT_IDS):
        nodes=([0,10,20,30,36,40,44,49,60,80,119] if third else [0,10,20,30,40,50,60,80,119]) if s==1 else [0,10,20,35,45,55,60,80,119]
        values=([0,0,70,0,0,70,0,0,100,0,0] if third else [0,0,70,0,0,70,100,0,0]) if s==1 else [0,0,90,70,0,0,100,0,0]
        f[:,ids,1]=460-np.interp(t,nodes,values)[:,None]
    p[:30,15,0]=0; p[30:46,16,0]=100; p[46:,15,0]=160
    return p,c,f,fc,fps


def test_ball_gather_context_unlocks_count_without_inventing_gather():
    p,c,f,fc,fps=gather_scene()
    ex=extras(f,fc,shooting_hand='right',gather_frame=20,release_frame=60)
    base=judge_action('E4',p,c,fps,extras=ex)
    assert base['quality']['checks']['step_count']['status']=='pass',base
    assert base['quality']['checks']['gather_airborne']['status']=='pass'
    p,c,f,fc,fps=gather_scene(third=True)
    bad=judge_action('E4',p,c,fps,extras=extras(f,fc,shooting_hand='right',gather_frame=20,release_frame=60))
    assert bad['verdict']=='SAI',bad
    assert any(e['code']=='E4a' and e['evidence']['rule']=='step_count' for e in bad['errors'])


def test_thresholds_have_honest_provenance():
    for key,item in THRESHOLDS.items():
        assert set(item)=={'value','unit','source'},key
        assert item['source'].startswith(('heuristic - needs calibration','textbook: '))


def test_event_scale_and_translation_invariance():
    p,c,f,fc,fps=jump_scene()
    a=foot_events(p,c,f,fc,fps)
    b=foot_events(p*3+[400,200],c,f*3+[400,200],fc,fps)
    np.testing.assert_equal(a['contacts'],b['contacts'])
    assert a['primary_jump']==b['primary_jump']


def test_video_extraction_carries_feet_without_network(monkeypatch):
    from src import judge_video, pose_track
    p,c,f,fc,fps=scene()
    data=dict(kp17=p,conf17=c,feet=f,feet_conf=fc,fps=fps)
    monkeypatch.setattr(pose_track,'extract_subject',lambda path:data)
    assert len(judge_video.extract_coco17('local.mp4'))==3
    kp,conf,rate,ex=judge_video.extract_coco17('local.mp4',return_extras=True)
    assert kp is p and conf is c and rate==fps
    assert ex['feet'] is f and ex['feet_conf'] is fc


def test_tilted_floor_preserves_standing_contact():
    p,c,f,fc,fps=scene()
    p[:,:,1]+=p[:,:,0]*0.1;f[:,:,1]+=f[:,:,0]*0.1
    e=foot_events(p,c,f,fc,fps)
    assert np.all(e['contacts']==1),e
    assert abs(e['floor']['slope']-0.1)<0.01


@pytest.mark.parametrize('name',['s003','s006','s008','s009'])
def test_real_plos_smoke_reports_supported_events_or_precise_abstention(name):
    path=Path(__file__).resolve().parents[1]/'data/pose2/subjects'/f'plos_{name}.ogv.npz'
    if not path.exists():
        pytest.skip('Local subject fixture absent')
    with np.load(path,allow_pickle=False) as d:
        e=foot_events(d['kp17'],d['conf17'],d['feet'],d['feet_conf'],float(d['fps']))
    # The trajectory method can recover the main jump without a floor. A
    # rejected segment must still carry a precise reason, including cue conflict.
    assert len(e['airborne'])<=6,e
    if e['primary_jump'] is None:
        assert e['reason'] and any(word in e['reason'].lower() for word in ('floor','confidence','disagreement','occlusion'))
    else:
        j=e['primary_jump']
        assert j['start']<j['hip_apex_frame']<j['end']
        assert j['takeoff_foot'] is not None or j['reason']
