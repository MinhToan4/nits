"""Association tests, not an accuracy estimate on unlabelled real footage."""
from pathlib import Path
import numpy as np
import pytest

from src.ball_track import L, THRESHOLDS, load_candidates, track_ball


def subject(n=90):
    p = np.full((n, 17, 2), np.nan)
    x = np.arange(n)*2.
    for j, offset in {5:(-20,100),6:(20,100),11:(-15,200),12:(15,200),
                      9:(35,140),10:(45,140)}.items():
        p[:,j] = np.c_[x+offset[0], np.full(n, offset[1])]
    return p


def candidate(x, y, score=.8, source="a"):
    return dict(xy=[x,y], box=[x-10,y-10,x+10,y+10], conf=score, source=source)


def test_motion_static_distractor_and_detector_dropout():
    n=90
    p=subject(n)
    frames=[]
    for t in range(n):
        cs=[candidate(400, 35, .99, "a")]
        if not 30 <= t <= 32 and not 55 <= t <= 69:
            cs.append(candidate(40+2*t, 140, .8, "a" if t < 45 else "b"))
        frames.append(cs)
    out=track_ball(frames,p,30)
    assert out["meta"]["rejected_static"] == n
    assert np.all(out["status"][30:33] == "interpolated")
    assert np.all(out["status"][55:70] == "lost")
    assert np.all(np.isnan(out["xy"][55:70]))
    assert np.allclose(out["xy"][:55,0],40+2*np.arange(55))
    assert out["conf"][31] < out["conf"][29]
    assert out["sources"][80] == ["b"]


def test_held_static_ball_near_wrist_is_not_clutter():
    p=subject()
    p[:,9]=[250,140]
    frames=[[candidate(250,140,.9)] for _ in range(len(p))]
    out=track_ball(frames,p,30)
    assert np.all(out["status"] == "detected")
    assert out["meta"]["rejected_static"] == 0


def test_airborne_ball_does_not_require_wrist_proximity():
    p=subject()
    frames=[[candidate(40+3*t,140-2*t)] for t in range(len(p))]
    out=track_ball(frames,p,30)
    assert np.all(out["status"] == "detected")


def test_weak_distant_ball_cannot_start_background_track_after_dropout():
    p=subject()
    frames=[[candidate(40+2*t,140)] if t < 10 else
            [candidate(600+2*t,140,.14,"background")] for t in range(len(p))]
    out=track_ball(frames,p,30)
    assert np.all(out["status"][10:] == "lost")


def test_high_score_tiny_background_ball_does_not_replace_foreground_after_gap():
    p=subject()
    frames=[]
    for t in range(len(p)):
        if t<10: frames.append([candidate(40+2*t,140)])
        else:
            c=candidate(700+2*t,140,.95,'background')
            c['box']=[700+2*t-1.5,138.5,700+2*t+1.5,141.5]
            frames.append([c])
    out=track_ball(frames,p,30)
    assert np.all(out['status'][10:]=='lost')


def test_speed_outlier_is_not_interpolated_as_detection():
    p=subject()
    frames=[[candidate(40+2*t,140)] for t in range(len(p))]
    frames[20]=[candidate(1000,800)]
    out=track_ball(frames,p,30)
    assert out["status"][20] == "interpolated"
    assert out["xy"][20,0] == pytest.approx(80)
    assert out["meta"]["rejected_motion"] > 0


def test_agreement_does_not_double_count_same_detector_anchors():
    p=subject(10)
    frames=[[candidate(40+2*t,140,.6,"a"),candidate(42+2*t,140,.5,"b"),
             candidate(41+2*t,140,.59,"a")] for t in range(len(p))]
    out=track_ball(frames,p,30)
    assert out["sources"][0] == ["a","b"]
    assert out["conf"][0] == .6  # no fictitious independent-probability boost
    assert 40 <= out["xy"][0,0] <= 42


def test_ambiguity_remains_lost_even_between_detections():
    p=subject(10)
    p[:,9:11]=np.nan
    frames=[[candidate(40,140)] for _ in range(10)]
    frames[4]=[candidate(15,140),candidate(65,140)]
    out=track_ball(frames,p,30)
    assert out["status"][4] == "lost"
    assert out["meta"]["ambiguous_frames"] == 1


@pytest.mark.parametrize("n",[0,1,2,4])
def test_short_missing_nan_low_confidence(n):
    p=subject(n)
    frames=[[candidate(np.nan,10),candidate(20,20,.001)] for _ in range(n)]
    out=track_ball(frames,p,30)
    assert out["xy"].shape == (n,2)
    assert np.all(out["status"] == "lost")
    assert np.all(out["conf"] == 0)
    absent=track_ball(frames,np.full((n,17,2),np.nan),30)
    assert np.all(absent["status"] == "lost")


def test_no_pose_fallback_is_explicit_and_does_not_mutate_inputs():
    c=candidate(40,140)
    out=track_ball([[c]],fps=30)
    assert "ASSUMPTION" in out["meta"]["scale_source"]
    assert c["xy"] == [40,140]
    with pytest.raises(ValueError): track_ball([[c]],fps=0)


def test_cache_adapter_scale_class_and_frame_contract():
    # Class 0 ball vs class 4 player; never treat a player anchor as ball.
    top=np.zeros((2,2,16))
    top[:,:,1:6]=[100,80,20,10,.9]
    top[:,0,6]=.8
    top[:,1,10]=.99
    from io import BytesIO
    path=BytesIO()
    np.savez(path,top=top,scale=.5)
    path.seek(0)
    out=load_candidates(path,n_frames=2)
    assert len(out[0]) == 1
    assert out[0][0]["conf"] == pytest.approx(.72)
    assert np.allclose(out[0][0]["xy"],[200,160])
    assert np.allclose(out[0][0]["box"],[180,150,220,170])
    path.seek(0)
    with pytest.raises(ValueError): load_candidates(path,n_frames=3)


def test_sensor_threshold_provenance():
    for key,item in THRESHOLDS.items():
        assert set(item) == {"value","unit","source"},key
        assert item["source"] == "heuristic - needs calibration"


def test_all_existing_clip_caches_are_aligned_and_bounded():
    root=Path(__file__).resolve().parents[1]
    paths=sorted((root/'data/pose2/subjects').glob('*.npz'))
    if not paths: pytest.skip('local numeric caches unavailable')
    for pp in paths:
        with np.load(pp,allow_pickle=False) as d:
            subject_data={k:d[k] for k in ('kp17','conf17')}
            fps=float(d['fps'])
        candidates=load_candidates(root/'data/pose2/ball3'/(pp.stem+'.top.npz'),
                                   root/'data/pose2/sens'/(pp.stem+'.ball.npz'),len(subject_data['kp17']))
        out=track_ball(candidates,subject_data,fps)
        assert set(out['status']) <= {'detected','interpolated','lost'},pp.name
        assert np.all(np.isnan(out['xy'][out['status']=='lost']))
        assert np.all(np.isfinite(out['xy'][out['status']!='lost']))
        assert np.all((out['conf']>=0)&(out['conf']<=1))
        max_missing=int(np.floor(fps*L['max_gap']))
        from src.ball_track import runs
        assert all(b-a<=max_missing for a,b in runs(out['status']=='interpolated'))
