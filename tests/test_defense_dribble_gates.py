"""Gate regressions: supported observations survive gaps, missing evidence stays unknown."""
import json
from pathlib import Path

import numpy as np
import pytest

from src.rules import defense_events
from src.rules.defense import judge_defense
from src.rules.dribble_move import LIMIT, judge
from tests.test_rules_defense import make_slide
from tests.test_rules_dribble_move import dribble


def slide_extras(p):
    feet = np.empty((len(p), 6, 2))
    for side, ids in enumerate(defense_events.FOOT_IDS):
        for j in ids:
            feet[:, j] = p[:, 15+side] + [15 if j < 4 else 0, 10]
    return dict(feet=feet, feet_conf=np.ones((len(p), 6)))


@pytest.mark.parametrize('missing', ['nan', 'low_confidence'])
@pytest.mark.parametrize('gap', [(0, 2), (40, 45)])
def test_dribble_cycles_use_supported_runs_and_original_frames(missing, gap):
    p, c, fps = dribble()
    a, b = gap
    if missing == 'nan':
        p[a:b, 10] = np.nan
    else:
        c[a:b, 10] = 0
        p[a:b, 10] = [1.e8, -1.e8]
    original = p.copy()
    out = judge(p, c, fps, 'D1', segment=(0, len(p)))
    assert out['verdict'] == 'DUNG', out
    assert out['quality']['checks']['dribble_path']['status'] == 'pass'
    assert all(not (a <= t < b) for t in out['metrics']['wrist_cycle_frames'])
    for lo, hi in out['metrics']['wrist_cycle_intervals']:
        assert hi <= a or lo >= b
    np.testing.assert_array_equal(p, original)
    json.dumps(out, allow_nan=False)


def test_extrema_on_opposite_sides_of_long_gap_do_not_make_cycle():
    p, c, fps = dribble()
    # Each supported run has just one extremum; only concatenation creates a cycle.
    p[:42, 10, 1] = 30*np.sin(np.linspace(0, np.pi, 42))
    p[48:, 10, 1] = -30*np.sin(np.linspace(0, np.pi, len(p)-48))
    p[42:48, 10] = np.nan
    out = judge(p, c, fps, 'D1', segment=(0, len(p)))
    assert out['quality']['checks']['dribble_path']['status'] == 'unknown'
    assert out['verdict'] == 'KHONG_DU_DU_LIEU'
    assert not out['errors']


def test_dribble_wrist_support_limit_is_retained():
    p, c, fps = dribble()
    c[:25, 10] = 0
    out = judge(p, c, fps, 'D1')
    assert out['quality']['checks']['dribble_path']['status'] == 'unknown'
    assert out['coverage_P'] == 0
    assert LIMIT['valid_fraction'] == .8


def test_free_arm_aggregate_ignores_unsupported_values_and_keeps_fault():
    p, c, fps = dribble()
    p[:, 7], p[:, 9] = [-15, -50], [-15, 0]
    p[40:45, 7] = [1.e8, 1.e8]
    c[40:45, 7] = 0
    out = judge(p, c, fps, 'D1', segment=(10, 80))
    error = next(e for e in out['errors'] if e['code'] == 'D1e')
    assert out['verdict'] == 'SAI'
    assert error['value'] == 1
    assert 10 <= error['frame'] < 80


def test_bilateral_wrist_cycles_cannot_identify_free_arm_without_ball_hand():
    p, c, fps = dribble()
    p[:, 9, 1] += 20*np.sin(2*np.pi*2*np.arange(len(p))/fps)
    out = judge(p, c, fps, 'D1')
    assert out['quality']['checks']['dribble_path']['status'] == 'pass'
    assert out['quality']['checks']['free_arm']['status'] == 'unknown'
    assert 'independent dribbling hand' in out['quality']['checks']['free_arm']['reason']
    identified = judge(p, c, fps, 'D1', events={'dribbling_hand': 'right'})
    assert identified['quality']['checks']['free_arm']['status'] == 'pass'


def test_torso_support_failure_explains_all_blocked_dribble_checks():
    p, c, fps = dribble()
    c[:30, [5, 6, 11, 12]] = 0
    out = judge(p, c, fps, 'D1', extras=slide_extras(p))
    assert out['quality']['torso_valid_frac'] < LIMIT['valid_fraction']
    assert 'shoulders/hips' in out['quality']['quality_gate_reason']
    assert all('shoulders/hips' in item['reason'] for item in out['quality']['checks'].values())
    assert out['coverage_P'] == out['coverage_all'] == 0
    assert 'foot_events' not in out['metrics']
    json.dumps(out, allow_nan=False)


def test_short_bounded_dribble_gap_is_still_interpolated():
    p, c, fps = dribble()
    p[40:42, 10] = np.nan
    out = judge(p, c, fps, 'D1')
    assert out['quality']['interpolated_frac'] > 0
    assert out['metrics']['wrist_cycle_intervals'] == [[0, len(p)]]
    assert out['verdict'] == 'DUNG'


def test_slide_never_calls_single_jump_detector(monkeypatch):
    from src import events

    def unrelated_jump(*args, **kwargs):
        pytest.fail('A defensive slide must not require a single jump')

    monkeypatch.setattr(events, '_jump_trajectory', unrelated_jump)
    p, c, fps = make_slide(raised=False)
    # Repeated body excursions used to trigger the single-jump ambiguity gate.
    p[:, :, 1] += (30*np.sin(np.arange(len(p))*2*np.pi/30))[:, None]
    out = judge_defense(p, c, fps, 'G3', extras=slide_extras(p))
    assert out['quality']['checks']['feet_crossing']['status'] == 'pass'
    assert out['metrics']['foot_events']['method'] == 'floor_contacts_for_slide'
    assert all('single-jump' not in item.get('reason', '') for item in out['quality']['checks'].values())


def test_crossing_independent_of_unreliable_floor_and_missing_ankle(monkeypatch):
    original_detector = defense_events._floor_events

    def unreliable_floor(*args):
        out = original_detector(*args)
        out['reliability'] = 0
        for foot in out['feet'].values():
            foot['reason'] = 'Floor unreliable in this view'
        return out

    monkeypatch.setattr(defense_events, '_floor_events', unreliable_floor)
    p, c, fps = make_slide(raised=False)
    extra = slide_extras(p)
    c[50, 16] = 0
    out = judge_defense(p, c, fps, 'G3', extras=extra)
    assert out['quality']['checks']['feet_crossing']['status'] == 'pass'
    assert out['quality']['checks']['step_sequence']['reason'] == 'Floor unreliable in this view'
    assert out['quality']['checks']['foot_lift']['status'] == 'unknown'
    p[30:45, [15, 16]] = p[30:45, [16, 15]]
    out = judge_defense(p, c, fps, 'G3', extras=extra)
    assert out['verdict'] == 'SAI'
    assert any(e['evidence'].get('rule') == 'feet_crossing' for e in out['errors'])


def test_missing_frames_cannot_bridge_crossing_failure_run():
    p, c, fps = make_slide(raised=False)
    extra = slide_extras(p)
    # Existing duration is .06 s = 1.8 frames; neither isolated observation suffices.
    p[[30, 32], 15, 0], p[[30, 32], 16, 0] = 400, 200
    c[31, 16] = 0
    out = judge_defense(p, c, fps, 'G3', extras=extra)
    assert out['quality']['checks']['feet_crossing']['status'] == 'pass'
    assert not any(e['evidence'].get('rule') == 'feet_crossing' for e in out['errors'])


def test_crossing_keeps_view_and_support_requirements():
    p, c, fps = make_slide(profile=True, raised=False)
    out = judge_defense(p, c, fps, 'G3', extras=slide_extras(p))
    assert out['quality']['checks']['feet_crossing']['status'] == 'unknown'
    p, c, fps = make_slide(raised=False)
    c[:70, 16] = 0
    out = judge_defense(p, c, fps, 'G3', extras=slide_extras(p))
    assert out['quality']['checks']['feet_crossing']['status'] == 'unknown'


def test_low_resolution_is_not_the_main_defense_torso_failure():
    p, c, fps = make_slide(raised=False)
    base = judge_defense(p, c, fps, 'G3')
    small = judge_defense(p*.32, c, fps, 'G3')
    assert base['verdict'] == small['verdict'] == 'DUNG'
    assert small['metrics']['torso_px'] == pytest.approx(32)
    c[:, 12] = .59
    unsupported = judge_defense(p*.32, c, fps, 'G3')
    assert unsupported['quality']['torso_valid_frac'] == 0
    assert unsupported['verdict'] == 'KHONG_DU_DU_LIEU'


@pytest.mark.parametrize('action', ['G3', 'G4', 'G5'])
@pytest.mark.parametrize('n', [0, 2, 120])
def test_sliding_adapter_nan_short_json(action, n):
    p = np.full((n, 17, 2), np.nan)
    c = np.zeros((n, 17))
    out = judge_defense(p, c, 30, action, extras=slide_extras(p))
    assert out['verdict'] == 'KHONG_DU_DU_LIEU'
    assert not out['errors']
    json.dumps(out, allow_nan=False)


def test_sliding_adapter_thresholds_keep_provenance_and_original_values():
    from src.events import C as contact_limits

    for key, item in defense_events.THRESHOLDS.items():
        assert set(item) == {'value', 'unit', 'source'}
        assert item['source'] == 'heuristic - needs calibration'
        assert item['value'] == contact_limits[key]


def test_public_cache_gate_regressions():
    from src.judge_video import judge_video

    cache = Path(__file__).resolve().parents[1]/'data/pose2_balanced'
    paths = sorted(cache.glob('clips_D1_*.pose2.npz')) + sorted(cache.glob('clips_G3_*.pose2.npz'))
    if len(paths) != 7:
        pytest.skip('Seven local public pose caches are not available')
    for path in paths:
        action = 'G3' if path.name.startswith('clips_G3_') else 'D1'
        out = judge_video(str(path), action, no_ball=True)
        assert out['verdict'] != 'SAI', (path.name, out)
        if 'crossover' in path.name:
            assert out['quality']['checks']['dribble_path']['status'] == 'pass'
            assert out['metrics']['wrist_cycle_frames']
            assert all(1 <= frame < 90 for frame in out['metrics']['wrist_cycle_frames'])
        if action == 'G3':
            assert out['quality']['checks']['feet_crossing']['status'] == 'pass'
            assert 'Floor-line' in out['quality']['checks']['step_sequence']['reason']
            assert out['quality']['torso_valid_frac'] < .8
        json.dumps(out, allow_nan=False)
