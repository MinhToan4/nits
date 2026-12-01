"""CSV/schema validation shared by the recording tools (stdlib only)."""
import argparse
import csv
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / 'docs/06_label_schema.md'
TAXONOMY = ROOT / 'docs/01_taxonomy_dong_tac.md'


def load_schema(path=SCHEMA):
    text = Path(path).read_text(encoding='utf-8-sig')
    match = re.search(r'```json\s*\n(.*?)\n```', text, re.S)
    if not match:
        raise ValueError('Schema must contain a fenced JSON block')
    return json.loads(match.group(1))


def read_labels(path):
    with Path(path).open(newline='', encoding='utf-8-sig') as stream:
        reader = csv.DictReader(stream)
        columns = reader.fieldnames
        rows = list(reader)
    return columns, rows


def validate_rows(rows, schema, taxonomy=TAXONOMY):
    errors = []
    text = Path(taxonomy).read_text(encoding='utf-8-sig')
    # Match complete identifiers, not prefixes (E2 must not match E2a).
    known = set(re.findall(r'\b[A-I]\d+[a-z]?\b', text))
    for action, codes in schema['actions'].items():
        for code in [action, *codes]:
            if code not in known:
                errors.append(f'schema: unknown taxonomy code {code}')
    seen = set()
    metadata = {}
    for line, row in enumerate(rows, 2):
        def fail(message):
            errors.append(f'line {line}: {message}')
        if set(row) != set(schema['columns']) or None in row.values():
            fail('wrong number of CSV fields')
            continue
        for key in schema['required']:
            if not row[key].strip():
                fail(f'{key} is required')
        action = row['action_code']
        if action not in schema['actions']:
            fail(f'unknown action_code {action}')
        if row['view'] not in schema['views']:
            fail('unknown view')
        if row['verdict'] not in schema['verdicts']:
            fail('unknown verdict')
        numbers = {}
        for field in ('fps', 'start_s', 'end_s', 'confidence'):
            try:
                numbers[field] = float(row[field])
                if not math.isfinite(numbers[field]):
                    raise ValueError()
            except (ValueError, TypeError):
                fail(f'{field} must be finite numeric')
        if 'fps' in numbers and numbers['fps'] <= 0:
            fail('fps must be positive')
        if 'start_s' in numbers and 'end_s' in numbers:
            if not 0 <= numbers['start_s'] < numbers['end_s']:
                fail('require 0 <= start_s < end_s')
        if 'confidence' in numbers and not 0 <= numbers['confidence'] <= 1:
            fail('confidence must be in [0,1]')
        codes = row['error_codes'].split(';') if row['error_codes'] else []
        if len(codes) != len(set(codes)):
            fail('duplicate error_codes')
        for code in codes:
            if code not in known or code not in schema['actions'].get(action, {}):
                fail(f'unknown or incompatible error code {code} for {action}')
        if row['verdict'] == 'incorrect' and not codes:
            fail('incorrect requires error_codes')
        if row['verdict'] in ('correct', 'uncertain') and codes:
            fail('correct/uncertain requires empty error_codes')
        key = (row['clip_id'], numbers.get('start_s'), numbers.get('end_s'), row['coach_id'])
        if key in seen:
            fail('duplicate annotation for clip/segment/coach')
        seen.add(key)
        meta = tuple(row[k] for k in ('subject_id', 'action_code', 'view')) + (numbers.get('fps'),)
        if row['clip_id'] in metadata and metadata[row['clip_id']] != meta:
            fail('conflicting clip metadata')
        metadata[row['clip_id']] = meta
    return errors


def validate_splits(rows, splits):
    errors = []
    owners = {}
    if not isinstance(splits, dict):
        return ['splits must be an object containing train, val, test']
    if set(splits) != {'train', 'val', 'test'}:
        errors.append('splits must contain exactly train, val, test')
    for name, subjects in splits.items():
        if not isinstance(subjects, list) or any(not isinstance(s, str) or not s.strip() for s in subjects):
            errors.append(f'{name}: expected list of subject IDs')
            continue
        for subject in subjects:
            if subject in owners:
                errors.append(f'subject leakage/duplicate: {subject} in {owners[subject]} and {name}')
            owners[subject] = name
    expected = {row['subject_id'] for row in rows}
    for subject in sorted(expected - set(owners)):
        errors.append(f'missing split subject: {subject}')
    for subject in sorted(set(owners) - expected):
        errors.append(f'unknown split subject: {subject}')
    return errors


def validate_labels(path, schema_path=SCHEMA, taxonomy=TAXONOMY, splits=None):
    schema = load_schema(schema_path)
    columns, rows = read_labels(path)
    errors = []
    if columns != schema['columns']:
        errors.append('CSV header must match schema columns and order')
        return errors
    errors.extend(validate_rows(rows, schema, taxonomy))
    if splits is not None:
        errors.extend(validate_splits(rows, splits))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--schema', type=Path, default=SCHEMA)
    parser.add_argument('--taxonomy', type=Path, default=TAXONOMY)
    parser.add_argument('--splits', type=Path)
    args = parser.parse_args()
    try:
        splits = json.loads(args.splits.read_text(encoding='utf-8')) if args.splits else None
        errors = validate_labels(args.csv, args.schema, args.taxonomy, splits)
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(1, f'{exc}\n')
    if errors:
        parser.exit(1, '\n'.join(errors) + '\n')
    print('Labels valid')


if __name__ == '__main__':
    main()
