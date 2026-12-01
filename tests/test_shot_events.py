import numpy as np
import pytest
from src.shot_events import detect_shot_events


def fixture(n=80):
    p=np.zeros((n,17,2),float)
    for j,xy in {5:(80,200),6:(120,200),11:(85,300),12:(115,300),
                 9:(-200,150),10:(100,150)}.items(): p[:,j]=xy
    xy=np.zeros((n,2)); xy[:,0]=100
    xy[:10,1]=150
    # Fast upward departure; flight apex is interior at frame 30.
    xy[10:,1]=150-12*(np.arange(10,n)-9)+.3*(np.arange(10,n)-9)**2
    ball=dict(xy=xy,status=np.full(n,'detected',dtype='U12'),conf=np.full(n,.9))
    return p,ball


def test_held_release_and_ball_apex_are_observed_not_contact():
    p,b=fixture()
    ev=detect_shot_events(b,p,30)
    assert ev['held_intervals'][0]['hand']=='right'
    assert ev['release']['status']=='observed'
    assert 10<ev['release']['frame']<25
    assert ev['release']['interval'][0]<ev['release']['interval'][1]
    assert not ev['release']['contact_verified']
    assert ev['apex']['status']=='observed'
    assert 28<=ev['apex']['frame']<=30
    assert ev['outcome']['status']=='unknown'


def test_vertical_rim_crossing_does_not_divide_by_horizontal_slope():
    p,b=fixture()
    ev=detect_shot_events(b,p,30,hoop_box=[70,120,130,140])
    assert ev['hoop_crossing']['status']=='observed'
    assert ev['outcome']['value']=='MAKE'
    assert ev['outcome']['status']=='proxy'
    assert ev['entry_angle']['value']==pytest.approx(90)
    assert ev['physical_make']['status']=='unknown'


def test_projected_miss_and_rim_edge_abstention():
    p,b=fixture()
    assert detect_shot_events(b,p,30,[200,120,260,140])['outcome']['value']=='MISS'
    assert detect_shot_events(b,p,30,[100,120,160,140])['outcome']['status']=='unknown'


@pytest.mark.parametrize('status',['lost','interpolated'])
def test_occluded_release_never_inferred_from_interpolation(status):
    p,b=fixture()
    b['status'][14:26]=status
    if status=='lost': b['xy'][14:26]=np.nan
    ev=detect_shot_events(b,p,30)
    assert ev['release']['status']=='unknown'


def test_id_reset_cannot_be_release():
    p,b=fixture()
    b['meta']={'segments':(np.arange(len(p))>=14).astype(int).tolist()}
    assert detect_shot_events(b,p,30)['release']['status']=='unknown'


def test_two_hands_are_ambiguous_without_supplied_shooting_hand():
    p,b=fixture(); p[:,9]=p[:,10]
    assert detect_shot_events(b,p,30)['release']['status']=='unknown'
    assert detect_shot_events(b,p,30,shooting_hand='right')['release']['status']=='observed'


@pytest.mark.parametrize('n',[0,1,2,4])
def test_empty_nan_short_low_conf_never_crash(n):
    p,b=fixture(n)
    b['xy'][:]=np.nan; b['conf'][:]=0
    assert detect_shot_events(b,p,30)['release']['status']=='unknown'
    assert detect_shot_events(b,np.full_like(p,np.nan),30)['release']['status']=='unknown'


def test_sparse_flight_keeps_apex_unknown():
    p,b=fixture(); b['status'][27:35]='interpolated'
    ev=detect_shot_events(b,p,30)
    assert ev['release']['status']=='observed'
    assert ev['apex']['status']=='unknown'
