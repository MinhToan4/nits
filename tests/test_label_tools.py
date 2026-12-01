"""Small CSV fixtures exercise validation and grouped stratification."""
import csv
import json
import math
import subprocess
import sys
import shutil
import uuid
from pathlib import Path

import pytest

from tools.make_split import make_split
from tools.validate_labels import ROOT, load_schema, validate_labels, validate_splits


@pytest.fixture
def tmp_path():
    # The sandbox cannot traverse pytest's existing global temp root. Inherit
    # workspace ACLs with a fresh directory, just like the video test fixtures.
    parent = Path(__file__).resolve().parent
    path = parent / (".label-test-" + uuid.uuid4().hex)
    path.mkdir()
    try:
        yield path
    finally:
        resolved = path.resolve()
        assert resolved.parent == parent and resolved.name.startswith(".label-test-")
        shutil.rmtree(resolved)


def fake_rows(n=10):
    rows = []
    for i in range(n):
        for verdict in ('correct', 'incorrect'):
            rows.append(dict(clip_id=f'S{i:03d}_E2_side_20261109_{verdict}_T01',
                             subject_id=f'S{i:03d}', action_code='E2', view='side',
                             fps='60', start_s='0', end_s='1', verdict=verdict,
                             error_codes='E2a' if verdict == 'incorrect' else '',
                             coach_id='HLV01', confidence='0.9', notes='test, quoted'))
    return rows


def write_csv(path, rows, columns=None):
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns or load_schema()['columns'])
        writer.writeheader()
        writer.writerows(rows)
    return path


def test_valid_csv_and_double_label(tmp_path):
    rows = fake_rows(2)
    rows.append(dict(rows[0], coach_id='HLV02', verdict='uncertain'))
    path = write_csv(tmp_path / 'labels.csv', rows)
    assert validate_labels(path) == []
    assert validate_labels(ROOT / 'data/labels_template.csv') == []


@pytest.mark.parametrize('changes,fragment', [
    ({'action_code': 'E99'}, 'unknown action'),
    ({'error_codes': 'E2z', 'verdict': 'incorrect'}, 'error code'),
    ({'error_codes': 'D1a', 'verdict': 'incorrect'}, 'incompatible'),
    ({'view': '45'}, 'view'),
    ({'fps': 'nan'}, 'finite'),
    ({'fps': '0'}, 'positive'),
    ({'start_s': '-1'}, 'start_s'),
    ({'end_s': '0'}, 'end_s'),
    ({'confidence': '1.1'}, 'confidence'),
    ({'verdict': 'bad'}, 'verdict'),
    ({'verdict': 'incorrect'}, 'requires error_codes'),
    ({'error_codes': 'E2a'}, 'empty error_codes'),
    ({'subject_id': ''}, 'required'),
    ({'verdict': 'incorrect', 'error_codes': 'E2a;E2a'}, 'duplicate error'),
])
def test_invalid_values(tmp_path, changes, fragment):
    rows = fake_rows(1)
    rows[0].update(changes)
    errors = validate_labels(write_csv(tmp_path / 'labels.csv', rows))
    assert any(fragment in error for error in errors)


def test_duplicates_metadata_header_and_taxonomy(tmp_path):
    rows = fake_rows(1)
    assert any('duplicate annotation' in e for e in validate_labels(write_csv(tmp_path / 'dup.csv', rows + [rows[0]])))
    changed = dict(rows[0], coach_id='HLV02', subject_id='OTHER')
    assert any('metadata' in e for e in validate_labels(write_csv(tmp_path / 'meta.csv', rows + [changed])))
    path = tmp_path / 'header.csv'
    path.write_text('clip_id,subject_id\na,b\n', encoding='utf-8')
    assert 'header' in validate_labels(path)[0]
    taxonomy = tmp_path / 'taxonomy.md'
    taxonomy.write_text('E2 E2a', encoding='utf-8')
    assert any('schema: unknown taxonomy' in e for e in validate_labels(write_csv(tmp_path / 'ok.csv', rows), taxonomy=taxonomy))


def test_split_grouping_reproducibility_balance(tmp_path):
    rows = fake_rows()
    path = write_csv(tmp_path / 'labels.csv', rows)
    result = make_split(rows, seed=42)
    assert result == make_split(list(reversed(rows)), seed=42)
    assert [len(result[k]) for k in ('train', 'val', 'test')] == [7, 2, 1]
    assert validate_labels(path, splits=result) == []
    assert len(set().union(*map(set, result.values()))) == 10
    for subjects in result.values():
        subset = [r for r in rows if r['subject_id'] in subjects]
        assert {r['verdict'] for r in subset} == {'correct', 'incorrect'}
    doubled = rows + [dict(row, coach_id='HLV02') for row in rows]
    assert make_split(doubled) == result
    assert make_split([]) == {'train': [], 'val': [], 'test': []}


def test_multilabel_stratification():
    rows = fake_rows(20)
    # A second action exists for only half the subjects.
    rows += [dict(r, clip_id=r['clip_id'] + '-D1', action_code='D1',
                  error_codes='D1c' if r['verdict'] == 'incorrect' else '')
             for r in rows[:20]]
    result = make_split(rows)
    for subjects in result.values():
        assert any(r['action_code'] == 'D1' and r['subject_id'] in subjects for r in rows)
        assert any(r['error_codes'] == 'D1c' and r['subject_id'] in subjects for r in rows)


@pytest.mark.parametrize('ratios', [(0.8, 0.2, 0.2), (-0.1, 0.5, 0.6), (math.nan, 0.5, 0.5), (1, 0)])
def test_invalid_ratios(ratios):
    with pytest.raises(ValueError):
        make_split(fake_rows(), ratios=ratios)


def test_split_leakage_and_missing():
    errors = validate_splits(fake_rows(2), {'train': ['S000'], 'val': ['S000', 'OTHER'], 'test': []})
    assert any('leakage' in e for e in errors)
    assert any('missing split subject: S001' in e for e in errors)
    assert any('unknown split subject: OTHER' in e for e in errors)
    assert validate_splits(fake_rows(1), [])
    assert validate_splits(fake_rows(1), {'train': 'S000', 'val': [], 'test': []})


def test_cli_roundtrip(tmp_path):
    source = write_csv(tmp_path / 'labels.csv', fake_rows())
    output = tmp_path / 'splits.json'
    split = subprocess.run([sys.executable, str(ROOT / 'tools/make_split.py'), str(source), '--output', str(output)], capture_output=True, text=True)
    assert split.returncode == 0, split.stderr
    assert json.loads(output.read_text()) == make_split(fake_rows())
    valid = subprocess.run([sys.executable, str(ROOT / 'tools/validate_labels.py'), str(source), '--splits', str(output)], capture_output=True, text=True)
    assert valid.returncode == 0, valid.stderr
    output.write_text('{"train": ["S000"], "val": ["S000"], "test": []}')
    invalid = subprocess.run([sys.executable, str(ROOT / 'tools/validate_labels.py'), str(source), '--splits', str(output)], capture_output=True, text=True)
    assert invalid.returncode == 1
    assert 'leakage' in invalid.stderr
