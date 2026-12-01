"""Fidelity and abstention with real ball arrays, no hand/contact fabrication."""
import importlib
import json
from pathlib import Path
import numpy as np
import pytest

from src.rules.registry import judge_action, _MODULES
from src.shot_events import detect_shot_events
from tests.test_events import jump_scene, scene
from tests.test_textbook_citations import assert_result


CONTEXT=dict(camera_upright=True,subject_ball_verified=True)


def ball(xy):
    return dict(xy=np.asarray(xy,float),status=np.full(len(xy),'detected',dtype='U12'),conf=np.full(len(xy),.9))


def e3(onset):
    p,c,f,fc,fps=jump_scene()
    distance=.1+np.maximum(0,np.arange(len(p))-onset)*.12
    b=ball(p[:,10]-np.c_[np.zeros(len(p)),100*distance])
    extras=dict(ball=b,feet=f,feet_conf=fc,shooting_hand='right',ball_context=CONTEXT)
    return p,c,fps,extras


def test_e3_correct_release_and_late_perturbation():
    p,c,fps,extras=e3(56)
    out=judge_action('E3',p,c,fps,extras=extras)
    assert out['verdict']!='SAI',out
    assert out['quality']['checks']['apex_timing']['status']=='pass'
    assert out['quality']['checks']['apex_timing']['tier']=='B'
    assert out['quality']['checks']['ball_release']['status']=='unknown'  # spin/grip not measured
    p,c,fps,extras=e3(70)
    bad=judge_action('E3',p,c,fps,extras=extras)
    assert bad['verdict']=='SAI',bad
    error=next(e for e in bad['errors'] if e['code']=='E3a')
    assert error['value']>error['threshold']['value']
    assert error['textbook_lines']==[488,493,496]
    assert error['evidence']['lag_interval_s'][0]>.17
    assert_result(importlib.import_module('src.rules.judge'),bad)


def test_e3_early_departure_is_never_error_e3a():
    p,c,fps,extras=e3(42)
    out=judge_action('E3',p,c,fps,extras=extras)
    assert not any(e['code']=='E3a' for e in out['errors'])


@pytest.mark.parametrize('missing',['feet','identity','camera','ball'])
def test_e3_requires_independent_body_apex_identity_and_observed_release(missing):
    p,c,fps,extras=e3(70)
    if missing=='feet': extras.pop('feet')
    if missing=='identity': extras['ball_context']={'camera_upright':True}
    if missing=='camera': extras['ball_context']={'subject_ball_verified':True}
    if missing=='ball': extras['ball']['status'][69:80]='interpolated'
    out=judge_action('E3',p,c,fps,extras=extras)
    assert out['quality']['checks']['apex_timing']['status']=='unknown'
    assert not any(e['code']=='E3a' for e in out['errors'])


@pytest.mark.parametrize('action,height',[('C1',.7),('C2',.7),('C4',1.),('C6',.25),('C8',.25)])
def test_passing_preparation_ball_not_wrist_substitution(action,height):
    p,c,_,_,fps=scene()
    xy=np.tile([30,200+height*100],(len(p),1))
    p[:,9]=xy+[-15,0];p[:,10]=xy+[15,0]
    ctx={**CONTEXT,'preparation_interval':[0,10],'view':'profile','forward_sign':1}
    extra=dict(ball=ball(xy),ball_context=ctx)
    good=judge_action(action,p,c,fps,extras=extra)
    assert good['quality']['checks']['preparation_ball']['status']=='pass',good
    assert good['verdict']!='SAI',good
    # Raise BOTH wrists and ball: posture consistency cannot mask wrong ball height.
    p[:,9:11,1]-=200
    extra['ball']['xy'][:,1]-=200
    bad=judge_action(action,p,c,fps,extras=extra)
    assert bad['verdict']=='SAI',bad
    assert any(e['evidence']['rule']=='preparation_ball' for e in bad['errors'])
    module=next(m for m,_ in _MODULES if action in m.SUPPORTED)
    assert_result(module,bad)


def test_preparation_frontal_view_keeps_front_of_body_unknown():
    p,c,_,_,fps=scene()
    b=ball(np.tile([30,270],(len(p),1)))
    p[:,9]=b['xy'];p[:,10]=b['xy']
    out=judge_action('C1',p,c,fps,extras=dict(ball=b,ball_context={**CONTEXT,'preparation_interval':[0,10]}))
    assert out['quality']['checks']['preparation_ball']['status']=='unknown'


def test_e4_waist_to_shoulder_path_and_perturbation():
    p,c,f,fc,fps=jump_scene(foot='left')
    n=len(p)
    xy=np.tile([40,300.],(n,1))
    xy[:30,1]=np.linspace(300,200,30)
    xy[30:]=p[30:,10]
    p[:30,9]=xy[:30]+[-10,0];p[:30,10]=xy[:30]+[10,0]
    extra=dict(ball=ball(xy),ball_context={**CONTEXT,'path_interval':[0,30]},
               feet=f,feet_conf=fc,shooting_hand='right')
    base=judge_action('E4',p,c,fps,extras=extra)
    assert base['quality']['checks']['ball_path']['status']=='pass',base
    assert base['verdict']!='SAI',base
    assert not any(e['evidence']['rule']=='ball_path' for e in base['errors'])
    # Same hand path near waist throughout -> fails the actual ball criterion.
    extra['ball']['xy'][:30,1]=300
    p[:30,9:11,1]=300
    bad=judge_action('E4',p,c,fps,extras=extra)
    assert bad['verdict']=='SAI',bad
    assert any(e['evidence']['rule']=='ball_path' and e['textbook_lines']==[511] for e in bad['errors'])


@pytest.mark.parametrize('action,start',[('E2',.25),('E3',1.)])
def test_chest_or_waist_to_head_lift_uses_ball_and_distinct_start_bands(action,start):
    p,c,_,_,fps=jump_scene();n=len(p)
    sh=p[:30,[5,6]].mean(1)
    xy=p[:,10].copy();xy[:30,0]=30
    xy[:30,1]=sh[:,1]+np.linspace(start,-.65,30)*100
    p[:30,9]=xy[:30]+[-10,0];p[:30,10]=xy[:30]+[10,0]
    extra=dict(ball=ball(xy),ball_context={**CONTEXT,'path_interval':[0,30]})
    base=judge_action(action,p,c,fps,extras=extra)
    assert base['quality']['checks']['ball_lift']['status']=='pass',base
    assert base['verdict']!='SAI',base
    assert base['quality']['checks']['ball_set']['status']=='unknown'  # grip/5cm not faked
    extra['ball']['xy'][:30,1]=sh[:,1]+start*100
    p[:30,9:11,1]=extra['ball']['xy'][:30,1,None]
    bad=judge_action(action,p,c,fps,extras=extra)
    assert bad['verdict']=='SAI',bad
    assert any(e['evidence']['rule']=='ball_lift' for e in bad['errors'])
    assert_result(importlib.import_module('src.rules.judge'),bad)


def test_chest_shot_ball_ascent_has_no_overhead_requirement():
    from tests.test_chest_shot import base
    p,c,fps=base()
    extra=dict(ball=ball(p[:,10]),ball_context={**CONTEXT,'path_interval':[20,50]})
    good=judge_action('E1',p,c,fps,extras=extra)
    assert good['verdict']!='SAI',good
    assert good['quality']['checks']['ball_ascent']['status']=='pass'
    p[:60,9:11,1]=130
    extra['ball']=ball(p[:,10])
    bad=judge_action('E1',p,c,fps,extras=extra)
    assert bad['verdict']=='SAI',bad
    assert any(e['evidence']['rule']=='ball_ascent' for e in bad['errors'])
    assert_result(importlib.import_module('src.rules.chest_shot'),bad)


def test_sparse_nan_track_abstains_and_never_creates_passes():
    for n in (0,1,2,60):
        p=np.full((n,17,2),np.nan);c=np.zeros((n,17))
        b=ball(np.full((n,2),np.nan));b['status'][:]='lost';b['conf'][:]=0
        for action in ('E1','E2','E3','E4','C1','C2','D1'):
            out=judge_action(action,p,c,30,extras=dict(ball=b,ball_context=CONTEXT))
            assert out['verdict']=='KHONG_DU_DU_LIEU',(action,out)
            assert not out['errors']
            json.dumps(out,allow_nan=False)


def test_real_correct_form_clips_do_not_acquire_ball_failures():
    root=Path(__file__).resolve().parents[1]
    actions={'s001':'E2','s003':'E4','s006':'E4','s008':'E4','s009':'E3'}
    for name,action in actions.items():
        pp=root/'data/pose2/subjects'/('plos_'+name+'.ogv.npz')
        bp=root/'data/pose2/ball_overlays'/('plos_'+name+'.ogv.track.npz')
        if not pp.exists() or not bp.exists(): pytest.skip('optional local caches unavailable')
        with np.load(pp,allow_pickle=False) as d:
            p,c,fps=d['kp17'],d['conf17'],float(d['fps'])
            extra={k:d[k] for k in ('feet','feet_conf')}
        with np.load(bp,allow_pickle=False) as d:
            b={k:d[k] for k in ('xy','status','conf')};b['meta']=json.loads(str(d['meta_json']))
        base=judge_action(action,p,c,fps,extras=extra)
        extra.update(ball=b,ball_context=CONTEXT)
        out=judge_action(action,p,c,fps,extras=extra)
        assert not any(e['evidence'].get('ball_proxy') for e in out['errors']),(name,out)
        assert out['verdict']==base['verdict']
        module=next(m for m,_ in _MODULES if action in m.SUPPORTED)
        assert_result(module,out)


def test_cli_cached_ball_is_utf8_json_without_loading_models():
    import subprocess,sys
    root=Path(__file__).resolve().parents[1]
    pose=root/'data/pose2/subjects/plos_s009.ogv.npz'
    track=root/'data/pose2/ball_overlays/plos_s009.ogv.track.npz'
    if not pose.exists() or not track.exists(): pytest.skip('optional local caches unavailable')
    run=subprocess.run([sys.executable,'-m','src.judge_video',str(pose),'--action','E3',
                        '--ball-track',str(track),'--shooting-hand','right'],
                       cwd=root,check=True,capture_output=True,encoding='utf-8')
    result=json.loads(run.stdout)
    assert result['metrics']['ball_events']['release']['status']=='unknown'
    assert result['quality']['ball_identity_verified'] is False

@pytest.mark.parametrize('action',['C2','C8'])
def test_verified_court_bounce_fraction_and_bad_perturbation(action):
    p,c,_,_,fps=scene()
    b=ball(np.tile([30,300],(len(p),1)))
    ctx={**CONTEXT,'bounce':dict(frame=10,floor_contact_verified=True,
         ball_court_xy=[4.,0.],passer_court_xy=[0.,0.],receiver_court_xy=[6.,0.],defender_far=False)}
    extra=dict(ball=b,ball_context=ctx)
    good=judge_action(action,p,c,fps,extras=extra)
    assert good['quality']['checks']['bounce_location']['status']=='pass'
    ctx['bounce']['ball_court_xy']=[2.,0.]
    bad=judge_action(action,p,c,fps,extras=extra)
    assert bad['verdict']=='SAI'
    assert bad['quality']['checks']['bounce_location']['measured_fraction']==pytest.approx(1/3)
    module=next(m for m,_ in _MODULES if action in m.SUPPORTED)
    assert_result(module,bad)


def test_c2_distant_defender_exception_and_unverified_contact_abstention():
    p,c,_,_,fps=scene();b=ball(np.tile([30,300],(len(p),1)))
    bounce=dict(frame=10,floor_contact_verified=True,ball_court_xy=[2.,0.],
                passer_court_xy=[0.,0.],receiver_court_xy=[6.,0.],defender_far=True,
                defender_foot_court_xy=[2.,0.])
    ctx={**CONTEXT,'bounce':bounce};extra=dict(ball=b,ball_context=ctx)
    assert judge_action('C2',p,c,fps,extras=extra)['quality']['checks']['bounce_location']['status']=='pass'
    bounce['floor_contact_verified']=False
    assert judge_action('C2',p,c,fps,extras=extra)['quality']['checks']['bounce_location']['status']=='unknown'
    bounce['floor_contact_verified']=True;b['evidence']=np.full(len(p),'bridged')
    assert judge_action('C2',p,c,fps,extras=extra)['quality']['checks']['bounce_location']['status']=='unknown'


def test_d1_forward_same_side_bounce_is_not_automatically_a_front_error():
    p,c,_,_,fps=scene();b=ball(np.tile([30,300],(len(p),1)))
    out=judge_action('D1',p,c,fps,extras=dict(ball=b,ball_context=CONTEXT))
    assert out['quality']['checks']['ball_position']['status']=='unknown'
    assert '377' in out['quality']['checks']['ball_position']['reason']
