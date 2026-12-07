"""Synthetic only: coordinates are controlled proxies, not biomechanical validation."""
import json

import numpy as np
import pytest

from src.rules.defense import LIMIT, SUPPORTED, THRESHOLDS, judge_defense


def make_slide(T=120, fps=30.0, profile=False, raised=True):
    """COCO-17 bent stance; alternating ankle excursions during lateral travel."""
    p = np.zeros((T, 17, 2), dtype=float)
    points = {
        0: (0, -1.4), 1: (-.06, -1.42), 2: (.06, -1.42),
        3: (-.16, -1.35), 4: (.16, -1.35),
        5: (-.35, -1), 6: (.35, -1), 7: (-.75, -.8), 8: (.75, -.8),
        9: (-1, -.6), 10: (1, -1.4 if raised else -.6),
        11: (-.2, 0), 12: (.2, 0), 13: (-.8, .65), 14: (.8, .65),
        15: (-.55, 1.3), 16: (.55, 1.3),
    }
    for j, xy in points.items():
        p[:, j] = xy
    phase = 2*np.pi*np.arange(T)/30
    p[:, :, 0] += (np.arange(T)/fps*.6)[:, None]
    p[:, 15, 0] += .09*np.sin(phase)
    p[:, 16, 0] -= .09*np.sin(phase)
    if profile:
        # Narrow shoulders plus visible nose-ear offset; flexion in image plane.
        for j, x in {0: .35, 3: 0, 4: .02, 5: -.08, 6: .08,
                     11: -.08, 12: .08, 13: .5, 14: .65, 15: -.1, 16: .05}.items():
            p[:, j, 0] = x + np.arange(T)/fps*.6
    return p*100+np.array([300, 200]), np.ones((T, 17)), fps


def codes(result):
    return {e['code'] for e in result['errors']}


@pytest.mark.parametrize('action', SUPPORTED)
def test_base_never_sai(action):
    p, c, fps = make_slide(profile=action == 'I4', raised=action not in ('G3', 'I1_LOW', 'I3'))
    if action in ('G1', 'I1_HIGH'):
        mid = p[:, [15,16],0].mean(axis=1)
        p[:,15,0], p[:,16,0] = mid-35, mid+35
    r = judge_defense(p, c, fps, action)
    assert r['verdict'] != 'SAI', r
    json.dumps(r, allow_nan=False)


def test_lateral_base_has_coverage_and_segments():
    p, c, fps = make_slide(raised=False)
    r = judge_defense(p, c, fps, 'G3')
    assert r['verdict'] == 'DUNG'
    assert r['coverage'] >= LIMIT['coverage']
    assert len(r['metrics']['step_segments']) >= 4
    assert r['quality']['checks']['knee']['status'] == 'pass'
    assert all(x['status'] != 'fail' for x in r['quality']['checks'].values())


@pytest.mark.parametrize('perturb,proxy,code', [
    ('bob', 'bob', 'G3a'),
    ('narrow', 'width', 'G3a'),
    ('lean', 'balance', 'G3a'), ('hands', 'hands', 'G3c'),
])
def test_lateral_perturbations_flip(perturb, proxy, code):
    p, c, fps = make_slide(raised=False)
    assert judge_defense(p, c, fps, 'G3')['verdict'] == 'DUNG'
    if perturb == 'cross':
        p[30:70, [15, 16]] = p[30:70, [16, 15]]
    elif perturb == 'bob':
        p[:, :15, 1] += (35*np.sin(2*np.pi*np.arange(len(p))/30))[:, None]
    elif perturb in ('narrow', 'wide'):
        mid = p[:, [15, 16], 0].mean(axis=1)
        p[:, 15, 0] = mid - (5 if perturb == 'narrow' else 130)
        p[:, 16, 0] = mid + (5 if perturb == 'narrow' else 130)
    elif perturb == 'lean':
        # Shift body outside feet while preserving torso scale/view support.
        p[:, :15, 0] += 130
    else:
        p[:, [9, 10], 1] = 50
    r = judge_defense(p, c, fps, 'G3')
    assert r['verdict'] == 'SAI', r
    assert any(e['code'] == code and e['evidence']['proxy'] == proxy for e in r['errors']), r


@pytest.mark.parametrize('action', ['G1', 'G4', 'G5', 'I2', 'I1_HIGH', 'I1_MEDIUM'])
def test_arms_down(action):
    p, c, fps = make_slide()
    if action in ('G1', 'I1_HIGH'):
        mid = p[:, [15,16],0].mean(axis=1)
        p[:,15,0], p[:,16,0] = mid-35, mid+35
    assert judge_defense(p, c, fps, action)['verdict'] != 'SAI'
    p[:, [9, 10], 1] = 220
    r = judge_defense(p, c, fps, action)
    assert r['verdict'] == 'SAI'
    assert any(e['evidence']['proxy'] == 'hands' for e in r['errors'])


@pytest.mark.parametrize('action', ['G1', 'G2', 'G3', 'G4', 'G5', 'I1', 'I1_HIGH', 'I1_MEDIUM', 'I1_LOW', 'I2', 'I3', 'I4'])
def test_profile_straight_knees(action):
    p, c, fps = make_slide(profile=True, raised=action not in ('G3', 'I3', 'I1_LOW'))
    assert judge_defense(p, c, fps, action)['verdict'] != 'SAI'
    p[:, 13] = (p[:, 11]+p[:, 15])/2
    p[:, 14] = (p[:, 12]+p[:, 16])/2
    r = judge_defense(p, c, fps, action)
    assert r['verdict'] == 'SAI', r
    assert any(e['evidence']['check'] == 'knee' for e in r['errors'])


def test_i1_height_is_not_guessed():
    p, c, fps = make_slide(profile=True)
    # A slightly bent high stance is legitimate for unqualified I1.
    p[:, 13, 0] -= 45          # knee ~156 deg: clearly outside the +-7 deg band around the 145 deg low-stance limit
    p[:, 14, 0] -= 45
    assert judge_defense(p, c, fps, 'I1')['verdict'] != 'SAI'
    assert judge_defense(p, c, fps, 'I1_LOW')['verdict'] == 'SAI'


def test_knee_inside_measurement_band_is_not_graded():
    # ~146 deg against the 145 deg low-stance limit: inside 2D angle error (borderline_thresholds.yaml).
    p, c, fps = make_slide(profile=True)
    p[:, 13, 0] -= 39
    p[:, 14, 0] -= 39
    r = judge_defense(p, c, fps, 'I1_LOW')
    knee = r['quality']['checks']['knee']
    assert r['verdict'] != 'SAI'
    assert knee['status'] == 'unknown' and knee['near_threshold']['threshold'] == 145.0


def test_frontal_knees_not_used_as_flexion():
    p, c, fps = make_slide(raised=False)
    p[:, 13] = (p[:, 11]+p[:, 15])/2
    p[:, 14] = (p[:, 12]+p[:, 16])/2
    r = judge_defense(p, c, fps, 'G3')
    assert r['quality']['checks']['knee']['status'] == 'unknown'
    assert not any(e['evidence']['check'] == 'knee' for e in r['errors'])


@pytest.mark.parametrize('T', [0, 1, 2, 5, 120])
@pytest.mark.parametrize('missing', ['nan', 'confidence'])
def test_missing_and_short_never_crash(T, missing):
    p, c, fps = make_slide(T=T)
    if missing == 'nan':
        p[:] = np.nan
    else:
        c[:] = 0
    r = judge_defense(p, c, fps, 'G3')
    assert r['verdict'] == 'KHONG_DU_DU_LIEU'
    assert r['coverage'] == 0
    assert r['unchecked']
    json.dumps(r, allow_nan=False)


def test_low_nonzero_coverage_and_fail_precedence():
    p, c, fps = make_slide()
    c[:, [9, 10, 13, 14, 15, 16]] = 0
    r = judge_defense(p, c, fps, 'I2')
    assert r['verdict'] == 'KHONG_DU_DU_LIEU'
    # Only hands can now be measured, and a failure still takes precedence.
    c[:, [9, 10]] = 1
    p[:, [9, 10], 1] = 250
    r = judge_defense(p, c, fps, 'I2')
    assert 0 < r['coverage'] < LIMIT['coverage']
    assert r['verdict'] == 'SAI'


def test_gaps_never_fabricate_temporal_pass():
    p, c, fps = make_slide(raised=False)
    p[45:50, 15] = np.nan
    r = judge_defense(p, c, fps, 'G3')
    assert r['quality']['checks']['bob']['status'] == 'unknown'
    assert 'cross' not in r['quality']['checks']
    assert r['metrics']['step_segments'] == []


def test_foreshortened_legs_unknown():
    p, c, fps = make_slide(profile=True)
    p[:, 13] = p[:, 11]
    p[:, 14] = p[:, 12]
    r = judge_defense(p, c, fps, 'G1')
    assert r['quality']['checks']['knee']['status'] == 'unknown'


def test_camera_rotation_ambiguous():
    p, c, fps = make_slide()
    p[:, 5, 0] = p[:, 11, 0]
    p[:, 6, 0] = p[:, 12, 0]
    r = judge_defense(p, c, fps, 'G2')
    assert r['quality']['view'] == 'ambiguous'
    assert r['verdict'] == 'KHONG_DU_DU_LIEU'


def test_extreme_trunk_lean_changes_view_and_abstains():
    p, c, fps = make_slide(raised=False)
    p[:, :11, 0] += 160
    r = judge_defense(p, c, fps, 'G3')
    assert r['quality']['checks']['balance']['status'] == 'unknown'


def test_scale_change_blocks_bob_and_segments():
    p, c, fps = make_slide(raised=False)
    factors = np.linspace(.7, 1.4, len(p))
    p = p*factors[:, None, None]
    r = judge_defense(p, c, fps, 'G3')
    assert r['quality']['checks']['bob']['status'] == 'unknown'
    assert r['metrics']['step_segments'] == []


def test_whole_body_vertical_translation_is_not_bob():
    p, c, fps = make_slide(raised=False)
    p[:, :, 1] += (35*np.sin(2*np.pi*np.arange(len(p))/30))[:, None]
    r = judge_defense(p, c, fps, 'G3')
    assert r['quality']['checks']['bob']['status'] == 'pass'


def test_short_finite_and_nonfinite_confidence():
    p, c, fps = make_slide(T=2)
    assert judge_defense(p, c, fps, 'G1')['verdict'] == 'KHONG_DU_DU_LIEU'
    p, c, fps = make_slide()
    c[:] = np.nan
    assert judge_defense(p, c, fps, 'G1')['verdict'] == 'KHONG_DU_DU_LIEU'


def test_profile_turn_does_not_establish_knee_plane():
    p, c, fps = make_slide(profile=True)
    p[60:, 0, 0] -= 70
    r = judge_defense(p, c, fps, 'G1')
    assert r['quality']['checks']['knee']['status'] == 'unknown'


def test_translation_scale_and_no_mutation():
    p, c, fps = make_slide(raised=False)
    original = p.copy()
    r = judge_defense(p, c, fps, 'G3')
    transformed = judge_defense(p*2+np.array([80, 170]), c, fps, 'G3')
    assert r['verdict'] == transformed['verdict']
    assert r['coverage'] == transformed['coverage']
    np.testing.assert_allclose(p, original)


def test_configuration_provenance():
    assert set(LIMIT) == set(THRESHOLDS)
    for entry in THRESHOLDS.values():
        assert set(entry) == {'value', 'unit', 'source'}
        assert entry['source'] == 'heuristic - needs calibration'


def test_unsupported_and_validation():
    p, c, fps = make_slide()
    assert judge_defense(p, c, fps, 'E2')['verdict'] == 'KHONG_DU_DU_LIEU'
    with pytest.raises(ValueError):
        judge_defense(p[:, :16], c, fps, 'G1')
    with pytest.raises(ValueError):
        judge_defense(p, c, 0, 'G1')


@pytest.mark.parametrize('action', ['G1', 'G4', 'G5', 'I2', 'I1_HIGH', 'I1_MEDIUM'])
def test_other_arm_required_and_either_assignment_allowed(action):
    p,c,fps = make_slide()
    if action in ('G1','I1_HIGH'):
        mid=p[:,[15,16],0].mean(axis=1)
        p[:,15,0],p[:,16,0]=mid-35,mid+35
    assert judge_defense(p,c,fps,action)['verdict'] != 'SAI'
    # Preserve raised hand, remove other arm's lateral spread.
    p[:,9,0] = p[:,5,0]
    r=judge_defense(p,c,fps,action)
    assert r['verdict']=='SAI'
    assert any(e['evidence']['check']=='hands' for e in r['errors'])
    # Swap roles: left up, right spread/down.
    p[:,9,0]=p[:,5,0]-65
    p[:,9,1]=p[:,5,1]-40
    p[:,10,1]=p[:,6,1]+40
    assert judge_defense(p,c,fps,action)['quality']['checks']['hands']['status']=='pass'


def test_width_meanings_are_distinct_and_no_cross_rule():
    p,c,fps=make_slide(raised=False)
    mid=p[:,[15,16],0].mean(axis=1)
    p[:,15,0],p[:,16,0]=mid-35,mid+35
    assert judge_defense(p,c,fps,'G2')['quality']['checks']['width']['status']=='fail'
    p[:,10,1]=p[:,6,1]-40
    assert judge_defense(p,c,fps,'G1')['quality']['checks']['width']['status']=='pass'
    p[:,15,0],p[:,16,0]=mid-55,mid+55
    assert judge_defense(p,c,fps,'G1')['quality']['checks']['width']['status']=='fail'
    p[30:70,[15,16]]=p[30:70,[16,15]]
    r=judge_defense(p,c,fps,'G3')
    assert 'cross' not in r['quality']['checks']
    assert not any(e['evidence']['proxy']=='cross' for e in r['errors'])


@pytest.mark.parametrize('action', ['G1', 'G4', 'G5', 'I2', 'I1_HIGH', 'I1_MEDIUM'])
def test_two_raised_hands_do_not_replace_other_arm_role(action):
    p,c,fps=make_slide()
    p[:,9,1]=p[:,5,1]-80
    p[:,10,1]=p[:,6,1]-80
    r=judge_defense(p,c,fps,action)
    assert r['quality']['checks']['hands']['status']=='fail'
    assert r['verdict']=='SAI'


def test_i2_horizontal_other_arm_is_textbook_allowed():
    p,c,fps=make_slide()
    p[:,9,1]=p[:,5,1]
    r=judge_defense(p,c,fps,'I2')
    assert r['quality']['checks']['hands']['status']=='pass'
    assert r['verdict']!='SAI'


@pytest.mark.parametrize('action', SUPPORTED)
@pytest.mark.parametrize('missing',[False,True])
def test_all_emitted_checks_have_readable_textbook_lines(action,missing):
    from pathlib import Path
    lines=Path('docs/source_text/giao_trinh_bong_ro.txt').read_bytes().decode('utf-8').split('\n')
    p,c,fps=make_slide()
    if missing:
        p[:]=np.nan
    r=judge_defense(p,c,fps,action)
    for item in list(r['quality']['checks'].values())+r['errors']+r['unchecked']:
        if item.get('status') in ('pass', 'fail') or 'code' in item: assert item['textbook_lines']
        assert all(lines[n-1].strip() for n in item['textbook_lines'])
