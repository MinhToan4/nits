"""Every textbook correction in corrections_vi.yaml must literally exist in the cited textbook lines,
and every key must belong to an implemented check (no invented advice, no dead keys)."""
import re
import unicodedata
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
TEXT = ROOT / "docs/source_text/giao_trinh_bong_ro.txt"
CORRECTIONS = yaml.safe_load((ROOT / "src/rules/corrections_vi.yaml").read_text(encoding="utf-8"))
pytestmark = pytest.mark.skipif(not TEXT.is_file(), reason="textbook text is local-only (not in Git)")


def words(text):
    text = text.lower().replace("đ", "d")
    text = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]+", " ", text).split()


LINES = TEXT.read_bytes().decode("utf-8").split(chr(10))


@pytest.mark.parametrize("key,entries", sorted(CORRECTIONS.items()))
def test_fix_text_is_in_cited_lines(key, entries):
    for entry in entries:
        cited = " ".join(words(" ".join(LINES[n - 1].replace(chr(13), " ") for n in entry["textbook_lines"])))
        for step in [entry["error_vi"], *entry["fix_vi"]]:
            assert " ".join(words(step)) in cited, f"{key}: not found in lines {entry['textbook_lines']}: {step[:60]}"


def test_keys_are_known_checks():
    import csv
    rows = csv.DictReader(open(ROOT / "docs/12_traceability_v2_after_events2.csv", encoding="utf-8-sig"))
    known = {f"{r['action']}/{r['impl_key']}" for r in rows if r["corrected_status"] == "PROXY"}
    assert set(CORRECTIONS) <= known
