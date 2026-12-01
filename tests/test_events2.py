"""Independent generated motions plus leakage/abstention/interface regressions."""
from pathlib import Path
import json
import numpy as np
import pytest
import yaml

from src import events
from src.rules.registry import judge_action
from tests.test_events import scene, FOOT_IDS
from tools.events2_validate import select


def ballistic(*, noise=0., running=False, height=100., fps=30.):
    n=round(4*fps)
    p,c,f,fc,_=scene(n)
    t=np.arange(n)/fps
    takeoff,landing=round(1.4*fps),round(2.2*fps)
    phase=np.clip((t-takeoff/fps)/((landing-takeoff)/fps),0,1)
    lift=height*4*phase*(1-phase)
    p[:,:,1]-=lift[:,None]
    f[:,:,1]-=lift[:,None]
    # Limb motion peaks at the known release (= body apex for this fixture).
    apex=(takeoff+landing)//2
    arm=30*np.maximum(0,1-np.abs(np.arange(n)-apex)/(fps/2))
    p[:,10,1]-=arm
    if running:
        for s,ids in enumerate(FOOT_IDS):
            start=round((.25+.25*s)*fps)
            stop=start+round(.3*fps)
            f[start:stop,ids,1]-=(np.sin(np.linspace(0,np.pi,stop-start))*60)[:,None]
        drift=np.minimum(t,2.2)*100
        p[:,:,0]+=drift[:,None]
        f[:,:,0]+=drift[:,None]
    rng=np.random.default_rng(729)
    p+=rng.normal(0,noise,p.shape)
    f+=rng.normal(0,noise,f.shape)
    return p,c,f,fc,fps,(takeoff,landing,apex)


@pytest.mark.parametrize('noise,running',[(0,False),(1,False),(1,True),(2,True)])
def test_known_generated_events_with_noise_and_running_approach(noise,running):
    p,c,f,fc,fps,truth=ballistic(noise=noise,running=running)
    out=events.foot_events(p,c,f,fc,fps)
    jump=out['primary_jump']
    assert jump is not None,out
    assert abs(jump['takeoff_frame']-truth[0])<=4,jump
    assert abs(jump['landing_frame']-truth[1])<=4,jump
    proxy=events.release_proxy(p,c,fps)
    assert proxy['is_proxy'] and not proxy['contact_verified']
    assert abs(proxy['frame']-truth[2])<=3,proxy


@pytest.mark.parametrize('fps',[15.,30.,60.])
def test_time_and_pixel_scale_invariance(fps):
    p,c,f,fc,fps,truth=ballistic(fps=fps)
    out=events.foot_events(p,c,f,fc,fps)
    scaled=events.foot_events(p*2+[700,40],c,f*2+[700,40],fc,fps)
    assert out['primary_jump']==scaled['primary_jump']
    jump=out['primary_jump']
    assert jump is not None,out
    assert abs(jump['takeoff_frame']-truth[0])/fps<=.15
    assert abs(jump['landing_frame']-truth[1])/fps<=.15


def test_camera_shake_abstains_in_both_interfaces():
    p,c,f,fc,fps,_=ballistic()
    shake=40*np.where(np.arange(len(p))%2,1,-1)
    p[:,:,1]+=shake[:,None]
    f[:,:,1]+=shake[:,None]
    out=events.foot_events(p,c,f,fc,fps)
    rp=events.release_proxy(p,c,fps)
    assert out['primary_jump'] is None and 'camera' in out['reason']
    assert rp['frame'] is None and 'camera' in rp['reason']


def test_mild_camera_jitter_does_not_change_jump_segment():
    p,c,f,fc,fps,truth=ballistic(noise=1)
    jitter=np.column_stack((np.sin(np.arange(len(p))/4),np.cos(np.arange(len(p))/4)))
    p+=jitter[:,None]
    f+=jitter[:,None]
    jump=events.foot_events(p,c,f,fc,fps)['primary_jump']
    assert jump is not None
    assert abs(jump['takeoff_frame']-truth[0])<=4
    assert abs(jump['landing_frame']-truth[1])<=4


@pytest.mark.parametrize('side',[0,1])
def test_occluded_ascent_cannot_be_invented_from_a_visible_other_foot(side):
    p,c,f,fc,fps,(takeoff,_,_)=ballistic()
    fc[takeoff-3:takeoff+6,FOOT_IDS[side]]=0
    out=events.foot_events(p,c,f,fc,fps)
    assert out['primary_jump'] is None,out
    assert 'occlusion' in out['reason'].lower()


def test_tiny_hop_is_unknown_instead_of_full_jump():
    p,c,f,fc,fps,_=ballistic(height=5.)
    out=events.foot_events(p,c,f,fc,fps)
    assert out['primary_jump'] is None
    assert out['reason']
    p,c,f,fc,fps,_=ballistic(height=80.)
    assert events.foot_events(p,c,f,fc,fps)['primary_jump'] is not None


def test_two_equal_jumps_require_segmentation():
    p,c,f,fc,fps,_=ballistic()
    p=np.concatenate((p,p));c=np.concatenate((c,c))
    f=np.concatenate((f,f));fc=np.concatenate((fc,fc))
    out=events.foot_events(p,c,f,fc,fps)
    rp=events.release_proxy(p,c,fps)
    assert out['primary_jump'] is None and 'Multiple' in out['reason']
    assert rp['frame'] is None and 'Multiple' in rp['reason']


def test_crouch_without_sole_lift_does_not_establish_airborne():
    p,c,f,fc,fps,_=ballistic()
    f[:]=f[0]
    out=events.foot_events(p,c,f,fc,fps)
    assert out['primary_jump'] is None and out['reason']


@pytest.mark.parametrize('n',[0,1,2,5,30])
def test_nan_short_safe_json(n):
    p=np.full((n,17,2),np.nan);c=np.zeros((n,17))
    f=np.full((n,6,2),np.nan);fc=np.zeros((n,6))
    out=events.foot_events(p,c,f,fc,30.)
    rp=events.release_proxy(p,c,30.)
    assert out['primary_jump'] is None and rp['frame'] is None
    json.dumps({k:v for k,v in out.items() if k!='contacts'},allow_nan=False)
    json.dumps(rp,allow_nan=False)


def test_loco_scorer_cannot_see_held_out_labels():
    preds=[[dict(T=1,L=2,Rp=3),dict(T=80,L=90,Rp=85)],
           [dict(T=2,L=3,Rp=4),dict(T=1,L=2,Rp=3)]]
    truth=[dict(T=1,L=2,Rp=3),dict(T=1,L=2,Rp=3)]
    before=select(preds,truth,[0])
    truth[1]=dict(T=10000,L=-10000,Rp=10000)
    assert select(preds,truth,[0])==before==0


def test_six_tunable_parameters_and_honest_yaml_provenance():
    root=Path(__file__).resolve().parents[1]
    grid=yaml.safe_load((root/'src/rules/events2_cv_thresholds.yaml').read_text(encoding='utf8'))
    assert len(grid)==len(events.J)==6
    for key,item in events.TRAJECTORY_THRESHOLDS.items():
        assert set(item)=={'value','unit','source'}
        assert item['source']=='heuristic - needs calibration'
        assert item['value'] in grid[key]['value']


def test_real_aggregate_boundaries_do_not_certify_two_individual_contacts():
    root=Path(__file__).resolve().parents[1]
    with np.load(root/'data/pose2/subjects/plos_s003.ogv.npz') as d:
        p,c,f,fc,fps=[d[k] for k in ('kp17','conf17','feet','feet_conf','fps')]
    ev=events.foot_events(p,c,f,fc,float(fps))
    assert ev['primary_jump'] and not ev['primary_jump']['foot_specific']
    assert np.isnan(ev['contacts']).all()
    assert ev['primary_jump']['landing_together'] is None
    out=judge_action('E4',p,c,float(fps),extras=dict(feet=f,feet_conf=fc))
    assert out['quality']['checks']['landing']['status']=='unknown'
    assert out['quality']['checks']['takeoff_foot']['status']=='unknown'
    assert out['quality']['checks']['step_count']['status']=='unknown'
    assert out['quality']['checks']['knee_drive']['status']=='unknown'
    json.dumps(out,allow_nan=False)


def test_abstention_cannot_unlock_event_checks():
    p,c,f,fc,fps,_=ballistic()
    fc[:]=0
    out=judge_action('E3',p,c,fps,extras=dict(feet=f,feet_conf=fc))
    for key in ('jump_apex','takeoff_both'):
        assert out['quality']['checks'][key]['status']=='unknown'


def test_unified_release_prefers_ball_and_labels_fallback_as_proxy():
    from src.shot_events import detect_shot_events
    from tests.test_shot_events import fixture
    p,b=fixture()
    result=detect_shot_events(b,p,30.)
    assert result['release_estimate']['frame']==result['release']['frame']
    assert result['release_estimate']['status']=='observed'
    assert not result['release_estimate']['is_proxy']
    p,c,_,_,fps,truth=ballistic()
    ball=dict(xy=np.full((len(p),2),np.nan),status=np.full(len(p),'lost'),conf=np.zeros(len(p)))
    result=detect_shot_events(ball,dict(kp17=p,conf17=c),fps)
    assert result['release']['status']=='unknown'
    assert result['release_estimate']['status']=='proxy'
    assert result['release_estimate']['is_proxy']
    assert abs(result['release_estimate']['frame']-truth[2])<=3
    assert result['apex']['status']=='unknown'


def test_pose_release_never_claims_finger_release_or_late_release_accuracy():
    p,c,_,_,fps,_=ballistic()
    r=events.release_proxy(p,c,fps)
    assert r['frame'] is not None and r['is_proxy']
    assert r['uncertainty_frames'] is None  # search radius is not an error bound
    assert 'unobserved' in r['reason']


def test_two_leg_real_layup_does_not_invent_a_unilateral_swing_thigh():
    root=Path(__file__).resolve().parents[1]
    with np.load(root/'data/pose2/subjects/plos_s006.ogv.npz') as d:
        result=judge_action('E4',d['kp17'],d['conf17'],float(d['fps']),
                            extras=dict(feet=d['feet'],feet_conf=d['feet_conf']))
    assert result['verdict']!='SAI',result
    assert result['quality']['checks']['knee_drive']['status']=='unknown'


def test_body_jump_with_arm_held_overhead_does_not_invent_a_shot_cue():
    p,c,_,_,fps,_=ballistic()
    p[:,10]=p[:,12]+[30,-200]  # no arm motion relative to the body
    r=events.release_proxy(p,c,fps,shooting_hand='right')
    assert r['frame'] is None and 'raised-arm motion' in r['reason']
