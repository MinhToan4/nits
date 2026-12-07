"""Fake-model regression tests: no model, downloads, video files or GPU needed."""
import numpy as np
import pytest

from src import pose_track as pt


def person(x=300, y=180, size=100):
    p = np.zeros((26, 2))
    p[:] = [x, y]
    for a, b, dy in [(5, 6, 0), (7, 8, .5), (9, 10, 1),
                     (11, 12, 1), (13, 14, 1.8), (15, 16, 2.5)]:
        p[a], p[b] = [x-size*.2, y+size*dy], [x+size*.2, y+size*dy]
    p[:5, 1] -= size*.3
    p[20:26, 1] += size*2.6
    return p


def install_video(monkeypatch, n, width=1000, height=700):
    class Capture:
        def __init__(self, path):
            self.t = 0
        def isOpened(self):
            return True
        def get(self, key):
            return {pt.cv2.CAP_PROP_FPS: 30, pt.cv2.CAP_PROP_FRAME_WIDTH: width,
                    pt.cv2.CAP_PROP_FRAME_HEIGHT: height}.get(key, 0)
        def read(self):
            if self.t >= n:
                return False, None
            self.t += 1
            return True, np.zeros((height, width, 3), np.uint8)
        def release(self):
            pass
    monkeypatch.setattr(pt.cv2, 'VideoCapture', Capture)


def sequence_body(sequence):
    it = iter(sequence)
    def body(image):
        people = next(it)
        return np.asarray(people).reshape(-1, 26, 2), np.full((len(people), 26), .9)
    return body


def test_crossing_order_confidence_and_dropout(monkeypatch):
    n = 45
    install_video(monkeypatch, n)
    seq = []
    for t in range(n):
        a, b = person(280+5*t), person(700-5*t, size=90)
        people = [a, b] if t % 2 else [b, a]
        if t in (10, 11):
            people = [b]
        seq.append(people)
    calls = iter(enumerate(seq))
    def changing_confidence(image):
        t, people = next(calls)
        scores = np.full((len(people), 26), .9)
        if t:
            for i, p in enumerate(people):
                scores[i] = .55 if abs(p[11:13, 0].mean()-(280+5*t)) < .01 else .99
        return np.asarray(people), scores
    # Both people move equally; seed A to test association independently of ranking.
    out = pt.extract_subject('fake', body=changing_confidence, refine=False,
                             initial_point=(280,230))
    # A stays A even though detection order changes and B crosses its path.
    x = out['kp17'][:, 11:13, 0].mean(1)
    np.testing.assert_allclose(x[np.isfinite(x)], (280+5*np.arange(n))[np.isfinite(x)], atol=1e-8)
    assert np.isfinite(x[10:12]).all()
    assert out['meta']['interpolated_frames'] >= 2
    assert (out['conf17'][10:12] == 0).all()
    assert out['kp17'].shape == (n, 17, 2)
    assert out['conf17'].shape == (n, 17)
    assert out['feet'].shape == (n, 6, 2)
    assert out['feet_conf'].shape == (n, 6)
    assert out['subject_bbox'].shape == (n, 4)
    assert out['fps'] == 30 and out['width'] == 1000 and out['height'] == 700
    assert out['meta']['id_switches'] is None


def test_long_gap_and_far_distractor(monkeypatch):
    install_video(monkeypatch, 20)
    a, b = person(), person(850)
    seq = [[a]]*3 + [[b]]*8 + [[a]]*9
    out = pt.extract_subject('fake', body=sequence_body(seq), refine=False)
    assert np.isnan(out['kp17'][3:11]).all()
    assert np.isfinite(out['kp17'][11:]).all()
    # All-person tracker creates B's own track; selected A remains missing.
    assert out['meta']['missing_track_frames'] == 8
    assert out['meta']['rejected_jump_frames'] >= 1


def test_expired_track_does_not_choose_new_identity(monkeypatch):
    install_video(monkeypatch, 40)
    out = pt.extract_subject('fake', body=sequence_body([[person()]] + [[]]*35 + [[person(800)]]*4), refine=False)
    assert np.isnan(out['kp17'][1:]).all()


def test_ambiguous_match_abstains(monkeypatch):
    install_video(monkeypatch, 2)
    out = pt.extract_subject('fake', body=sequence_body([[person()], [person(299), person(301)]]), refine=False)
    assert np.isnan(out['kp17'][1]).all()
    assert out['meta']['ambiguous_frames'] == 1


@pytest.mark.parametrize('x', [10, 300])
def test_roi_inverse_exact_including_padding(monkeypatch, x):
    install_video(monkeypatch, 1)
    p = person(x=x, size=30)
    box = np.r_[p.min(0), p.max(0)]
    _, origin, scale = pt._crop(np.zeros((700, 1000, 3), np.uint8), box, 30)
    calls = []
    def body(image):
        calls.append(image.shape)
        k = p if len(calls) == 1 else (p-origin)*scale
        return k[None], np.full((1, 26), .9)
    out = pt.extract_subject('fake', body=body)
    np.testing.assert_allclose(out['kp17'][0], p[:17], atol=1e-12)
    np.testing.assert_allclose(out['feet'][0], p[20:26], atol=1e-12)
    assert out['meta']['upscaled_frac'] == 1
    assert out['meta']['refined_frames'] == 1


@pytest.mark.parametrize('n', [0, 1, 2])
def test_empty_nan_short(monkeypatch, n):
    install_video(monkeypatch, n)
    def body(image):
        return np.full((1, 26, 2), np.nan), np.zeros((1, 26))
    out = pt.extract_subject('fake', body=body)
    assert out['kp17'].shape == (n, 17, 2)
    assert np.isnan(out['kp17']).all()
    assert out['meta']['valid_frac'] == 0


def test_original_resolution_and_rounding(monkeypatch):
    install_video(monkeypatch, 1, width=2001, height=1001)
    p = person()
    def body(image):
        assert image.shape[1] == 1920
        return (p*[image.shape[1]/2001, image.shape[0]/1001])[None], np.ones((1, 26))
    out = pt.extract_subject('fake', body=body, refine=False)
    np.testing.assert_allclose(out['kp17'][0], p[:17])


def test_threshold_provenance():
    for v in pt.SETTINGS.values():
        assert set(v) == {'value', 'unit', 'source'}
        assert v['source'] == 'heuristic - needs calibration'


def test_low_confidence_feet_unknown_without_losing_torso(monkeypatch):
    install_video(monkeypatch, 1)
    def body(image):
        scores = np.ones((1, 26))
        scores[:, 20:26] = .1
        return person()[None], scores
    out = pt.extract_subject('fake', body=body, refine=False)
    assert np.isnan(out['feet']).all()
    assert (out['feet_conf'] == 0).all()
    assert out['meta']['valid_frac'] == 1


def test_crop_distractor_is_not_accepted(monkeypatch):
    install_video(monkeypatch, 1)
    p = person(size=30)
    box = np.r_[p.min(0), p.max(0)]
    _, origin, scale = pt._crop(np.zeros((700, 1000, 3), np.uint8), box, 30)
    calls = []
    def body(image):
        calls.append(True)
        k = p if len(calls) == 1 else (p+[300, 0]-origin)*scale
        return k[None], np.ones((1, 26))
    out = pt.extract_subject('fake', body=body)
    np.testing.assert_allclose(out['kp17'][0], p[:17])
    assert out['meta']['refined_frames'] == 0


def test_initial_point_selects_intended_smaller_actor(monkeypatch):
    install_video(monkeypatch, 4)
    large, actor = person(300), person(700, size=70)
    out = pt.extract_subject('fake', body=sequence_body([[large, actor]]*4),
                             refine=False, initial_point=(700, 215))
    np.testing.assert_allclose(out['kp17'][:, 11:13, 0].mean(1), 700)
    assert out['meta']['initial_point'] == [700, 215]


def test_initial_point_does_not_select_far_person(monkeypatch):
    install_video(monkeypatch, 1)
    out = pt.extract_subject('fake', body=sequence_body([[person(800)]]),
                             initial_point=(100, 100), refine=False)
    assert np.isnan(out['kp17']).all()


def test_out_of_frame_joint_is_unknown_even_when_confident(monkeypatch):
    install_video(monkeypatch, 1)
    p = person()
    p[9] = [1100, 200]
    out = pt.extract_subject('fake', body=sequence_body([[p]]), refine=False)
    assert np.isnan(out['kp17'][0, 9]).all()
    assert out['conf17'][0, 9] == 0
    assert out['meta']['valid_frac'] == 1


def offline(sequence, fps=30, scores=None, **kwargs):
    frames, k, s, boxes = [], [], [], []
    for t, people in enumerate(sequence):
        for i,p in enumerate(people):
            frames.append(t); k.append(p)
            s.append(np.full(26,.9) if scores is None else scores[t][i])
            finite = np.isfinite(p).all(1)
            boxes.append(np.r_[p[finite].min(0),p[finite].max(0)])
    return pt.select_subject(np.array(frames), np.array(k).reshape(-1,26,2),
                             np.array(s).reshape(-1,26), np.array(boxes).reshape(-1,4),
                             fps,1000,700,len(sequence),**kwargs)


def test_static_large_poster_vs_moving_small_person():
    seq = [[person(300,size=150),person(650-4*t,size=55)] for t in range(60)]
    out = offline(seq)
    np.testing.assert_allclose(out['kp17'][:,11:13,0].mean(1),650-4*np.arange(60))
    poster = out['meta']['candidates'][0]
    assert poster['motion_energy'] == 0 and poster['score'] == 0
    assert out['meta']['score'] > 0


def test_poster_with_detector_jitter_still_loses():
    rng = np.random.default_rng(42)
    seq = [[person(300,size=150)+rng.normal(0,.2,(26,2)),person(650-4*t,size=55)] for t in range(60)]
    out = offline(seq)
    assert out['meta']['selected_track_id'] == 1
    assert out['meta']['candidates'][0]['score'] == 0


def test_crossing_velocity_survives_swapped_detection_order():
    seq = []
    for t in range(60):
        people = [person(250+6*t),person(750-6*t,size=90)]
        seq.append(people[::-1] if t%2 else people)
    out = offline(seq,initial_point=(250,230))
    x = out['kp17'][:,11:13,0].mean(1)
    valid = out['track_ids'] >= 0
    assert valid.mean() > .8
    np.testing.assert_allclose(x[valid],(250+6*np.arange(60))[valid],atol=1e-8)


def test_leaving_reentering_does_not_select_static_bystander():
    seq = []
    for t in range(90):
        people = [person(850,size=70)]
        if t < 25 or t >= 50:
            people += [person(250+3*(t if t<25 else t-25),size=90)]
        seq.append(people)
    out = offline(seq)
    assert np.isnan(out['kp17'][25:50]).all()
    assert out['track_ids'][0] == out['track_ids'][-1] != -1
    np.testing.assert_allclose(out['kp17'][-1,11:13,0].mean(),250+3*(89-25))


def test_partial_body_kept_and_framing_reported():
    seq=[]
    for t in range(60):
        p=person(300+2*t)
        if t < 40:
            p[:11]=np.nan
        seq.append([p])
    out=offline(seq)
    f=out['meta']['framing']
    assert f['head_visible_frac'] == pytest.approx(1/3)
    assert f['torso_visible_frac'] == pytest.approx(1/3)
    assert f['legs_visible_frac'] == 1
    assert f['head_limited'] and f['torso_limited']
    assert out['meta']['unsure']
    assert np.isfinite(out['kp17'][:,11:]).all()


def test_all_static_is_uncertain_despite_high_valid_frac():
    out=offline([[person()]]*60)
    assert out['meta']['valid_frac'] == 1
    assert out['meta']['score'] == 0
    assert out['meta']['unsure']
    assert any('no motion' in r for r in out['meta']['uncertainty_reasons'])


def test_live_offline_choose_same_actor(monkeypatch):
    seq=[[person(300,size=150),person(650-4*t,size=55)] for t in range(60)]
    install_video(monkeypatch,len(seq))
    live=pt.extract_subject('fake',body=sequence_body(seq),refine=False)
    saved=offline(seq)
    np.testing.assert_allclose(live['kp17'],saved['kp17'],equal_nan=True)
    assert live['meta']['selected_track_id'] == saved['meta']['selected_track_id']


def test_initial_point_norm_is_converted_with_frame_size(monkeypatch):
    install_video(monkeypatch, 4)
    large, actor = person(300), person(700, size=70)
    # install_video fakes a 1000x700 frame: (0.7, 215/700) is the pixel (700, 215)
    out = pt.extract_subject('fake', body=sequence_body([[large, actor]]*4),
                             refine=False, initial_point_norm=(0.7, 215/700))
    np.testing.assert_allclose(out['kp17'][:, 11:13, 0].mean(1), 700)
    np.testing.assert_allclose(out['meta']['initial_point'], [700, 215])


@pytest.mark.parametrize('bad', [(1.2, .5), (-.1, .5), (.5,), (float('nan'), .5)])
def test_initial_point_norm_is_validated(monkeypatch, bad):
    install_video(monkeypatch, 1)
    with pytest.raises(ValueError):
        pt.extract_subject('fake', body=sequence_body([[person()]]), initial_point_norm=bad)


def test_initial_point_and_norm_are_exclusive(monkeypatch):
    install_video(monkeypatch, 1)
    with pytest.raises(ValueError):
        pt.extract_subject('fake', body=sequence_body([[person()]]), initial_point=(1, 1),
                           initial_point_norm=(.5, .5))


def test_cached_body_loads_once_per_configuration(monkeypatch):
    calls = []
    monkeypatch.setattr(pt, 'local_body', lambda: calls.append(1) or object())
    pt._BODY_CACHE.clear()
    monkeypatch.setenv('POSE_MODE', 'balanced')
    a, b = pt.cached_body(), pt.cached_body()
    assert a is b and len(calls) == 1
    monkeypatch.setenv('POSE_MODE', 'performance')      # configuration change -> reload
    assert pt.cached_body() is not a and len(calls) == 2
    pt._BODY_CACHE.clear()


def test_initial_point_selects_person_detected_a_few_frames_late(monkeypatch):
    # Bystander is detected from frame 0; the tapped actor only from frame 3 (e.g. blur/occlusion).
    n = 20
    install_video(monkeypatch, n)
    seq = [[person(300)] + ([person(700+2*t, size=80)] if t >= 3 else []) for t in range(n)]
    out = pt.extract_subject('fake', body=sequence_body(seq), refine=False, initial_point=(700, 200))
    x = out['kp17'][:, 11:13, 0].mean(1)
    assert np.isnan(x[:3]).all()
    np.testing.assert_allclose(x[3:], 700+2*np.arange(3, n))


def test_initial_point_ignores_late_passerby(monkeypatch):
    # Only a person entering after the tap window exists near the tap: nothing is selected.
    n = 60
    install_video(monkeypatch, n)
    seq = [[person(300)] + ([person(700, size=80)] if t >= 45 else []) for t in range(n)]
    out = pt.extract_subject('fake', body=sequence_body(seq), refine=False, initial_point=(700, 200))
    assert np.isnan(out['kp17']).all()
