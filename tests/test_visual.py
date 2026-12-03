import math

import numpy as np
import pytest

from src.visual import attach_overlays, frame_overlay, reference, reference_for


def pose(n=3):
    kp = np.tile(np.arange(34, dtype=float).reshape(17, 2) * 10 + 100, (n, 1, 1))
    return kp, np.ones((n, 17))


def test_overlay_is_normalised_and_nulls_unobserved_joints():
    kp, conf = pose()
    conf[1, 3] = 0.1
    kp[1, 5] = np.nan
    o = frame_overlay(kp, conf, 1, 30, 1000, 500)
    assert o["frame"] == 1 and o["t_seconds"] == pytest.approx(1 / 30, abs=1e-3)
    assert o["skeleton"][3] is None and o["skeleton"][5] is None
    assert o["skeleton"][0] == [0.1, 0.22]           # joint 0 is (100, 110) on a 1000x500 frame


@pytest.mark.parametrize("frame", [None, -1, 99])
def test_overlay_rejects_unusable_frames(frame):
    kp, conf = pose()
    assert frame_overlay(kp, conf, frame, 30, 1000, 500) is None


def test_overlay_needs_enough_joints():
    kp, conf = pose()
    conf[0, :12] = 0
    assert frame_overlay(kp, conf, 0, 30, 1000, 500) is None


def test_attach_only_where_a_frame_exists():
    kp, conf = pose()
    r = dict(feedback=dict(primary=dict(frame=1), secondary=[dict(frame=None)], positive=None))
    attach_overlays(r, kp, conf, 30, 1000, 500)
    assert r["feedback"]["primary"]["visual"]["frame"] == 1
    assert "visual" not in r["feedback"]["secondary"][0]


def test_reference_data_is_attributed_and_well_formed():
    ref = reference()
    assert "CC BY" in ref["license"] and "doi.org" in ref["source"]
    for action in ("E2", "E3", "E4"):
        data = reference_for(action)
        assert data["examples"] and data["note_vi"]
        for example in data["examples"]:
            assert example["phases"]
            for phase in example["phases"]:
                sk = phase["skeleton"]
                assert len(sk) == 17
                assert sum(j is not None for j in sk) >= 8
                assert all(math.isfinite(v) for j in sk if j for v in j)
                hips = [sk[11], sk[12]]
                if all(hips):                          # normalised: mid-hip is the origin
                    assert abs((hips[0][0] + hips[1][0]) / 2) < 1e-2


def test_no_reference_for_other_actions():
    assert reference_for("D1") == {}
