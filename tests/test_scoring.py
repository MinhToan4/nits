"""Scoring and feedback: pure computation on synthetic results (no models, no video)."""
import copy

from src.feedback import build_feedback
from src.scoring import SCHEMA_VERSION, band, score_result


def make(verdict, checks, errors=()):
    return dict(verdict=verdict, errors=list(errors), quality=dict(checks=checks))


def chk(status, tier="P", core=True, **kw):
    return dict(status=status, tier=tier, core=core, **kw)


def test_all_pass_keeps_unknown_out_of_headline():
    r = score_result(make("DUNG", dict(a=chk("pass"), b=chk("pass"), c=chk("unknown", "B", reason="no ball"))))
    s = r["score"]
    assert s["n_evaluated"] == 2 and s["n_total"] == 3 and s["summary_vi"].startswith("Đạt 2/2")
    assert s["range_10"][0] < 10.0 and s["range_10"][1] == 10.0   # unknown counted 0 only in the low bound
    assert s["display"] == "band_only" and s["band"] == "A"       # 67% measured but range [6.7, 10] is wide
    assert r["schema_version"] == SCHEMA_VERSION


def test_low_coverage_is_not_graded():
    checks = dict(a=chk("pass"), **{k: chk("unknown", "B", reason="no ball") for k in "bcdef"})
    s = score_result(make("DUNG", checks))["score"]
    assert s["display"] == "coverage_low" and s["value_10"] is None and s["band"] is None
    assert s["range_10"][0] < 3 and s["range_10"][1] == 10.0


def test_sai_is_capped_and_consistent():
    r = score_result(make("SAI", dict(a=chk("pass"), b=chk("pass"), c=chk("pass"), d=chk("fail"))))
    assert r["score"]["value_10"] <= 7.0 and r["score"]["cap_applied"]
    assert r["score"]["band"] in ("C", "D", "F")


def test_not_enough_data_withholds_score():
    r = score_result(make("KHONG_DU_DU_LIEU", dict(a=chk("unknown"), b=chk("pass"))))
    assert r["score"]["value_10"] is None and r["score"]["withheld_reason"]


def test_noncore_checks_never_enter_score():
    r = score_result(make("DUNG", dict(a=chk("pass"), z=chk("fail", core=False))))
    assert r["score"]["n_total"] == 1 and r["score"]["value_10"] == 10.0


def test_more_failures_never_raise_score():
    base = dict(a=chk("pass"), b=chk("pass"), c=chk("pass"), d=chk("pass"))
    prev = 11.0
    for k in range(0, 5):
        checks = copy.deepcopy(base)
        for key in list("abcd")[:k]:
            checks[key]["status"] = "fail"
        r = score_result(make("SAI" if k else "DUNG", checks))
        value = r["score"]["value_10"]
        assert value <= prev
        prev = value


def test_bands():
    assert band(9)[0] == "A" and band(7)[0] == "B" and band(5.5)[0] == "C" and band(4)[0] == "D" and band(3.9)[0] == "F"


def test_feedback_one_primary_one_secondary_and_recapture_tips():
    errors = [dict(name_vi=f"Lỗi {k}", value=1.0, threshold=dict(value=2, unit="deg"), frame=i,
                   evidence=dict(rule=k)) for i, k in enumerate("abc")]
    checks = dict(a=chk("fail", frame=1, value=1.0), b=chk("fail", frame=2, value=1.0),
                  c=chk("fail", frame=3, value=1.0), d=chk("pass"), e=chk("unknown", "H", reason="x"))
    r = score_result(make("SAI", checks, errors))
    fb = build_feedback(r)
    assert fb["primary"] and len(fb["secondary"]) == 1 and len(fb["suppressed"]) == 1
    assert fb["positive"]["criterion"] == "d"
    assert any("cận cảnh" in t for t in fb["recapture_tips"])      # H -> re-record instruction, not an error
    assert fb["llm_used"] is False


def test_feedback_never_praises_unmeasured():
    r = score_result(make("KHONG_DU_DU_LIEU", dict(a=chk("unknown"))))
    fb = build_feedback(r)
    assert fb["positive"] is None and fb["primary"] is None


def test_capped_sai_displays_value_and_band_consistently():
    r = score_result(make("SAI", dict(a=chk("pass"), b=chk("pass"), c=chk("pass"), d=chk("pass"), e=chk("pass"),
                                      f=chk("pass"), g=chk("pass"), h=chk("pass"), i=chk("pass"), j=chk("fail"))))
    s = r["score"]
    assert s["value_10"] <= 6.9 and s["band"] == band(s["value_10"])[0] and s["band"] in ("C", "D", "F")


def test_feedback_handles_non_numeric_value():
    r = score_result(make("SAI", dict(a=chk("fail", frame=1, value="không ổn định")), [dict(
        name_vi="Lỗi", evidence=dict(rule="a"), threshold=dict(value=2, unit="deg"))]))
    assert "không ổn định" in build_feedback(r)["primary"]["measured_vi"]


def test_feedback_attaches_textbook_correction():
    r = score_result(make("SAI", dict(shoulders=chk("fail", frame=3, value=1.0)),
                          [dict(name_vi="Vai gò bó", evidence=dict(rule="shoulders"), threshold=dict(value=1, unit="x"))]))
    r["action"] = "A1"
    primary = build_feedback(r)["primary"]
    assert primary["fix_vi"] and "so vai" in primary["fix_vi"][0].lower()
    assert primary["fix_textbook_lines"]
