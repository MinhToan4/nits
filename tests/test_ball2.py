"""Own fusion, evidence provenance, CPU decoder and missing-model contracts."""
from io import BytesIO
from pathlib import Path
import numpy as np
import pytest

from src.ball_track import load_candidates,track_ball,L,detected_evidence
from src.ball_detect import letterbox,decode,nms,detect_video,THRESHOLDS
from src.shot_events import detect_shot_events
from tests.test_ball_track import subject,candidate
from tests.test_shot_events import fixture


def cache(**changes):
    fields=dict(frame=np.array([0,1]),box=np.array([[0,0,10,10],[1,0,11,10]]),
                conf=np.array([.7,.8]),n_frames=np.array(2))
    fields.update(changes);f=BytesIO();np.savez(f,**fields);f.seek(0);return f


def test_own_source_optional_missing_and_exact_frame_contract():
    out=load_candidates(n_frames=2,own_path=cache())
    assert out[1][0]['source']=='own'
    assert out[1][0]['conf']==.8
    assert np.allclose(out[1][0]['xy'],[6,5])
    assert load_candidates(n_frames=2,own_path=Path('missing_ball2.npz'))==[[],[]]
    with pytest.raises(ValueError):load_candidates(n_frames=3,own_path=cache())


@pytest.mark.parametrize('changes',[
    dict(frame=np.array([np.nan,1])),dict(frame=np.array([0,2])),dict(frame=np.array([0,.5])),
    dict(box=np.array([[0,0,-1,2],[0,0,2,2]])),dict(box=np.ones((2,3))),
    dict(conf=np.array([np.nan,.5])),dict(conf=np.array([1.1,.5])),dict(n_frames=np.array(-1)),
    dict(conf=np.array(['.5','.8'])),dict(conf=np.array([object(),object()],object))])
def test_own_cache_rejects_invalid_or_non_numeric_arrays(changes):
    with pytest.raises(ValueError):load_candidates(own_path=cache(**changes))


def test_subject_far_unsupported_pair_rejected_near_pair_kept():
    p=subject(20)
    frames=[[] for _ in p]
    # Two temporally separated distant points have no consecutive support.
    frames[4]=[candidate(600,200,.5)]
    frames[6]=[candidate(604,200,.5)]
    out=track_ball(frames,p,30)
    assert out['meta']['rejected_far']==2
    assert np.all(out['evidence']=='lost')
    frames[4]=[candidate(48,140,.5)];frames[6]=[candidate(52,140,.5)]
    out=track_ball(frames,p,30)
    assert out['evidence'][4]=='detected'
    assert out['status'][5]=='interpolated'
    assert out['evidence'][5]=='bridged'
    assert not detected_evidence(out)[5]


def test_synthetic_distant_consistent_flight_and_bounce_survive():
    p=subject(30)
    t=np.arange(30)
    y=60+np.abs(t-15)*4
    frames=[[candidate(300+2*i,y[i],.5)] for i in t]
    out=track_ball(frames,p,30)
    assert np.mean(out['evidence']=='detected')>.9


def test_isolated_high_confidence_detection_near_wrist_is_rejected():
    p=subject(20);frames=[[] for _ in p];frames[10]=[candidate(60,140,.99)]
    out=track_ball(frames,p,30)
    assert out['meta']['rejected_isolated']==1
    assert np.all(out['evidence']=='lost')


def test_explicit_bridged_evidence_vetoes_legacy_detected_status():
    p,b=fixture();b['evidence']=np.full(len(p),'detected',dtype='U12');b['evidence'][14:26]='bridged'
    assert detect_shot_events(b,p,30)['release']['status']=='unknown'
    b['evidence']=np.full(3,'lost')
    with pytest.raises(ValueError):detected_evidence(b)


def test_numpy_letterbox_rgb_padding_and_odd_dimensions():
    frame=np.zeros((5,9,3),np.uint8);frame[:]=[10,20,30]
    tensor,ratio,(left,top)=letterbox(frame,size=20)
    assert tensor.shape==(1,3,20,20)
    assert tensor.dtype==np.float32 and tensor.flags.c_contiguous
    assert ratio==pytest.approx(20/9)
    assert np.allclose(tensor[0,:,top,left],[30,20,10]/np.array(255.))
    assert np.allclose(tensor[0,:,0,0],114/255)


def test_decode_single_class_score_nms_and_inverse_letterbox():
    pred=np.array([[[50,51,10],[50,50,10],[20,20,4],[20,20,4],[.8,.7,.01]]],np.float32)
    out=decode(pred,.5,(0,25),(100,200,3))
    assert len(out)==1 and out[0]['source']=='own'
    assert out[0]['conf']==pytest.approx(.8)
    assert np.allclose(out[0]['box'],[80,30,120,70])
    assert np.allclose(out[0]['xy'],[100,50])
    assert decode(np.zeros((1,5,0)),1,(0,0),(20,20))==[]
    with pytest.raises(ValueError):decode(np.zeros((1,6,10)),1,(0,0),(20,20))


def test_missing_onnx_fallback_does_not_open_video_or_import_pt():
    c,info=detect_video('not-a-video',Path('missing_ball2.onnx'))
    assert c is None and not info['available'] and 'missing' in info['reason']
    for item in THRESHOLDS.values():
        assert set(item)=={'value','unit','source'}


def test_judge_video_runtime_and_no_ball_use_one_subject_and_own_only(monkeypatch):
    import src.judge_video as jv
    import src.ball_detect as bd
    from tests.test_events import scene
    p,c,_,_,fps=scene()
    monkeypatch.setattr(jv,'extract_coco17',lambda *a,**kw:(p,c,fps,{}))
    calls=[]
    def detector(*args):
        calls.append(args)
        return [[candidate(40,250,.9,'own')] for _ in p],dict(available=True,source='own',fps=fps)
    monkeypatch.setattr(bd,'detect_video',detector)
    out=jv.judge_video('video.ogv','C1')
    assert out['quality']['ball_runtime']['source']=='own'
    assert 'ball_events' in out['metrics']
    assert out['quality']['ball_identity_verified'] is False
    jv.judge_video('video.ogv','C1',no_ball=True)
    assert len(calls)==1
    monkeypatch.setattr(bd,'detect_video',lambda *a:(None,dict(available=False,reason='model missing')))
    out=jv.judge_video('video.ogv','C1')
    assert out['quality']['ball_runtime']['reason']=='model missing'
    assert out['quality']['checks']['preparation_ball']['status']=='unknown'
    assert out['metrics']['ball_events']['release']['status']=='unknown'


def test_judge_video_rejects_detector_pose_alignment_mismatch(monkeypatch):
    import src.judge_video as jv
    import src.ball_detect as bd
    p=subject(5)
    monkeypatch.setattr(jv,'extract_coco17',lambda *a,**kw:(p,np.ones((5,17)),30.,{}))
    monkeypatch.setattr(bd,'detect_video',lambda *a:([[]],dict(available=True,fps=30.)))
    with pytest.raises(ValueError,match='alignment'):jv.judge_video('video.ogv','D1')


def test_pose_loader_diagnostics_do_not_corrupt_json_stdout(monkeypatch,capsys):
    import src.pose_track as pt
    from src.judge_video import extract_coco17
    p=subject(2)
    def extract(*a,**kw):
        print('load local model with onnxruntime backend')
        return dict(kp17=p,conf17=np.ones((2,17)),fps=30.)
    monkeypatch.setattr(pt,'extract_subject',extract)
    extract_coco17('clip.ogv')
    captured=capsys.readouterr()
    assert captured.out==''
    assert 'load local model' in captured.err
