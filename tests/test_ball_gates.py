"""Ball gates: observed phases, uncertainty and segmented evidence regressions."""
import copy
import json
from pathlib import Path

import numpy as np
import pytest

from src.ball_track import detected_evidence
from src.rules.ball_checks import enrich_ball
from src.rules.registry import judge_action
from tests.test_ball_rules import CONTEXT, ball
from tests.test_events import scene, jump_scene


def shot(action='E4', onset=56):
    p,c,f,fc,fps=jump_scene(foot='left')
    distance=.1+np.maximum(0,np.arange(len(p))-onset)*.12
    b=ball(p[:,10]-np.c_[np.zeros(len(p)),100*distance])
    extra=dict(ball=b,feet=f,feet_conf=fc,shooting_hand='right',ball_context=CONTEXT)
    return p,c,fps,extra


def test_e4_measured_release_enables_timing_and_elbow_without_new_pose_failures():
    p,c,fps,extra=shot()
    out=judge_action('E4',p,c,fps,extras=extra)
    assert out['verdict']!='SAI',out['errors']
    for key in ('apex_timing','elbow_raise'):
        assert out['quality']['checks'][key]['status']=='pass'
        assert out['quality']['checks'][key]['tier']=='R'
        assert out['quality']['checks'][key]['contact_verified'] is False
    assert out['quality']['checks']['thigh_lowering']['status']=='pass'
    assert out['quality']['checks']['thigh_lowering']['tier']=='B'
    assert out['quality']['checks']['catch_support']['status']=='unknown'


def test_e4_late_departure_is_a_cited_failure():
    p,c,fps,extra=shot(onset=70)
    out=judge_action('E4',p,c,fps,extras=extra)
    assert out['verdict']=='SAI'
    err=next(e for e in out['errors'] if e['evidence']['rule']=='apex_timing')
    assert err['code']=='E4b'
    assert err['textbook_lines']
    assert err['threshold']['source']=='heuristic - needs calibration'
    assert out['quality']['checks']['thigh_lowering']['status']=='fail'
    assert out['quality']['checks']['thigh_lowering']['textbook_lines']==[513]


def test_e4_low_elbow_at_measured_departure_fails_only_observed_height():
    p,c,fps,extra=shot()
    p[:,8]=p[:,6]+[40,60]
    out=judge_action('E4',p,c,fps,extras=extra)
    item=out['quality']['checks']['elbow_raise']
    assert item['status']=='fail'
    assert item['textbook_lines']==[512]
    assert any(e['evidence']['rule']=='elbow_raise' for e in out['errors'])


@pytest.mark.parametrize('missing',['camera','identity','ball','feet','elbow'])
def test_e4_missing_support_abstains(missing):
    p,c,fps,extra=shot()
    if missing in ('camera','identity'):
        extra['ball_context']={k:v for k,v in CONTEXT.items()
                               if k!=('camera_upright' if missing=='camera' else 'subject_ball_verified')}
    if missing=='ball': extra['ball']['evidence']=np.full(len(p),'bridged')
    if missing=='feet': extra.pop('feet')
    if missing=='elbow': c[55:70,8]=0
    out=judge_action('E4',p,c,fps,extras=extra)
    key='apex_timing' if missing=='feet' else 'elbow_raise'
    assert out['quality']['checks'][key]['status']=='unknown'
    assert not any(e['evidence']['rule']==key for e in out['errors'])


def test_e4_timing_uncertainty_straddling_limit_abstains():
    p,c,fps,extra=shot(onset=62)
    out=judge_action('E4',p,c,fps,extras=extra)
    assert out['quality']['checks']['apex_timing']['status']=='unknown'
    assert 'straddles' in out['quality']['checks']['apex_timing']['reason']
    assert out['quality']['checks']['thigh_lowering']['status']=='unknown'


def test_e4_elbow_cannot_assign_unique_guide_departure_to_a_shooting_hand():
    p,c,fps,extra=shot()
    extra.pop('shooting_hand')
    out=judge_action('E4',p,c,fps,extras=extra)
    assert out['quality']['checks']['elbow_raise']['status']=='unknown'
    assert out['quality']['checks']['thigh_lowering']['status']=='unknown'


def lift(action):
    p,c,_,_,fps=scene()
    n=len(p);start=.25 if action=='E2' else 1.
    y=np.interp(np.arange(n),[0,9,40,49,n-1],
                [200+100*start,200+100*start,135,135,135])
    p[:,10]=np.c_[np.full(n,45.),y]
    p[:,9]=[-300,300]
    xy=p[:,10].copy()
    xy[:,1]-=np.maximum(0,np.arange(n)-49)*12
    return p,c,fps,dict(ball=ball(xy),shooting_hand='right',ball_context=CONTEXT.copy())


@pytest.mark.parametrize('action',['E2','E3'])
def test_complete_lift_automatically_uses_whole_held_run(action):
    p,c,fps,extra=lift(action)
    out=judge_action(action,p,c,fps,extras=extra)
    assert out['quality']['checks']['ball_lift']['status']=='pass',out['metrics']['ball_path_selection']
    assert out['metrics']['ball_path_selection']['interval'][0]==0
    assert out['quality']['checks']['ball_set']['status']=='unknown'


@pytest.mark.parametrize('failure',['lost','bridged','reset','moving_start'])
def test_automatic_lift_does_not_select_good_endpoints_over_missing_preparation(failure):
    p,c,fps,extra=lift('E2')
    if failure=='lost': extra['ball']['status'][8]='lost'
    if failure=='bridged':
        extra['ball']['evidence']=np.full(len(p),'detected',dtype='U8')
        extra['ball']['evidence'][8]='bridged'
    if failure=='reset': extra['ball']['meta']={'segments':(np.arange(len(p))>=25).astype(int).tolist()}
    if failure=='moving_start':
        p[:10,10,1]=np.linspace(225,190,10)
        extra['ball']['xy'][:10]=p[:10,10]
    out=judge_action('E2',p,c,fps,extras=extra)
    assert out['quality']['checks']['ball_lift']['status']=='unknown'
    assert not any(e['evidence']['rule']=='ball_lift' for e in out['errors'])


def test_segmented_dribble_crops_evidence_veto_and_preserves_original_arrays():
    p,c,_,_,fps=scene(); n=len(p)
    b=ball(np.tile([50,300],(n,1)))
    b['evidence']=np.full(n,'bridged',dtype='U8')
    original=copy.deepcopy(b)
    from src.rules.dribble_move import judge
    out=judge(p,c,fps,'D1',segment=(20,100),extras={'ball':b})
    assert out['metrics']['ball_events']['meta']['frame_origin']==20
    assert out['metrics']['ball_detected_fraction']==0
    assert out['metrics']['ball_cycles']['cycles']==[]
    for key in b: np.testing.assert_array_equal(b[key],original[key])
    broken=copy.deepcopy(b); broken['evidence']=broken['evidence'][:30]
    with pytest.raises(ValueError,match='evidence must align'):
        judge(p,c,fps,'D1',segment=(20,100),extras={'ball':broken})


def test_generic_evidence_validator_still_rejects_misalignment():
    b=ball(np.zeros((10,2))); b['evidence']=np.full(20,'detected')
    with pytest.raises(ValueError,match='evidence must align'):
        detected_evidence(b)


def test_dribble_cycles_measure_heights_without_asserting_floor_contact_or_front_depth():
    p,c,_,_,fps=scene()
    y=300+100*np.cos(np.arange(len(p))*2*np.pi/30)
    b=ball(np.c_[np.full(len(p),45),y])
    out=dict(action='D1',quality={'checks':{}},metrics={},errors=[])
    enrich_ball(out,p,c,fps,{'ball':b},{'ball_position':[377,389]}, {}, {})
    cycles=out['metrics']['ball_cycles']['cycles']
    assert len(cycles)>=2
    assert cycles[0]['above_hip_torso']==pytest.approx(1.)
    assert out['quality']['checks']['ball_position']['status']=='unknown'
    b['evidence']=np.full(len(p),'bridged')
    enrich_ball(out,p,c,fps,{'ball':b},{'ball_position':[377,389]}, {}, {})
    # Entirely absent measured support must not retain earlier diagnostics.
    assert out['metrics']['ball_detected_fraction']==0


def test_real_crossover_cli_regression_is_model_free():
    from src.judge_video import judge_video
    root=Path(__file__).resolve().parents[1]
    tag='clips_D1_mart570_dribble_crossover.mp4'
    pose=root/'data/pose2'/(tag+'.pose2.npz')
    track=root/'data/pose2/ball_overlays'/(tag+'.track.npz')
    if not pose.exists() or not track.exists(): pytest.skip('optional numeric caches missing')
    out=judge_video(str(pose),'D1',ball_track=str(track))
    assert out['verdict']!='SAI'
    assert out['metrics']['ball_events']['meta']['frame_origin']>0 or out['metrics']['segment_frames'][1]<145
    json.dumps(out,allow_nan=False)


def test_ball_providers_follow_pose_device_setting():
    from src.ball_detect import providers_for
    assert providers_for('cuda')[0] == 'CUDAExecutionProvider'
    assert providers_for(None) == providers_for('cpu') == ['CPUExecutionProvider']


def test_cached_detector_loads_once_per_model_and_device(monkeypatch):
    import src.ball_detect as bd
    made = []
    monkeypatch.setattr(bd, 'BallDetector', lambda path=None: made.append(path) or object())
    bd._DETECTORS.clear()
    monkeypatch.delenv('POSE_DEVICE', raising=False)
    a, b = bd.cached_detector(), bd.cached_detector()
    assert a is b and len(made) == 1
    monkeypatch.setenv('POSE_DEVICE', 'cuda')
    assert bd.cached_detector() is not a and len(made) == 2
    bd._DETECTORS.clear()
