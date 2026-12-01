from src.user_context import QUESTIONS, build_context


def test_only_explicit_yes_sets_flags():
    assert build_context() == (None, {})
    assert build_context("phai", False, None) == ("right", {})
    h, c = build_context("trai", True, True, "phai")
    assert h == "left" and c == dict(camera_upright=True, subject_ball_verified=True, view="profile", forward_sign=1)


def test_questions_are_plain_vietnamese():
    assert {q["id"] for q in QUESTIONS} == {"tay_nem", "camera_thang", "mot_nguoi", "goc_ben"}
