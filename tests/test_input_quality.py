from src.feedback import build_feedback
from src.input_quality import assess
from src.scoring import score_result


def test_low_resolution_and_fps_produce_advice():
    a = assess(640, 360, 15)
    assert len(a["advisories_vi"]) == 2 and "720p" in a["advisories_vi"][0]


def test_good_video_has_no_advice():
    assert assess(1920, 1080, 60)["advisories_vi"] == []
    assert assess(1280, 720, 30)["advisories_vi"] == []


def test_portrait_uses_short_side():
    assert assess(720, 1280, 30)["advisories_vi"] == []          # 720 short side is fine
    assert assess(480, 854, 30)["advisories_vi"]


def test_advice_reaches_feedback_before_recapture_tips():
    r = dict(verdict="DUNG", errors=[], quality=dict(checks={"a": dict(status="pass", tier="P", core=True)}))
    r["quality"]["input"] = assess(640, 360, 30)
    tips = build_feedback(score_result(r))["recapture_tips"]
    assert "720p" in tips[0]
