"""Deterministic person-level approximate multilabel stratification."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import random

try:
    from .validate_labels import ROOT, read_labels, validate_labels
except ImportError:
    from validate_labels import ROOT, read_labels, validate_labels


def make_split(rows, ratios=(0.7, 0.15, 0.15), seed=42):
    if len(ratios) != 3 or any(not math.isfinite(r) or r < 0 for r in ratios) or not math.isclose(sum(ratios), 1):
        raise ValueError('Three finite nonnegative ratios must sum to 1')
    # Double labels must not inflate feature counts.
    segments = defaultdict(list)
    for row in rows:
        segments[(row['clip_id'], float(row['start_s']), float(row['end_s']))].append(row)
    features = defaultdict(Counter)
    for annotations in segments.values():
        row = min(annotations, key=lambda r: (r['coach_id'] != 'ADJ01', r['coach_id']))
        count = features[row['subject_id']]
        count['action:' + row['action_code']] += 1
        count['verdict:' + row['action_code'] + ':' + row['verdict']] += 1
        for code in filter(None, row['error_codes'].split(';')):
            count['error:' + code] += 1
    names = ('train', 'val', 'test')
    n = len(features)
    capacities = [int(n * r) for r in ratios]
    for i in sorted(range(3), key=lambda i: (-(n * ratios[i] - capacities[i]), i))[:n - sum(capacities)]:
        capacities[i] += 1
    total = sum(features.values(), Counter())
    rng = random.Random(seed)
    subjects = sorted(features)
    rng.shuffle(subjects)
    subjects.sort(key=lambda s: -sum(v / total[k] for k, v in features[s].items()))
    result = {name: [] for name in names}
    counts = [Counter() for _ in names]
    for subject in subjects:
        candidates = [i for i, name in enumerate(names) if len(result[name]) < capacities[i]]
        def gain(i):
            # Reduction of squared error to proportional per-feature targets.
            score = 0.0
            for key, value in features[subject].items():
                target = total[key] * capacities[i] / n
                old = counts[i][key] - target
                score += (old * old - (old + value) ** 2) / total[key]
            return score
        rng.shuffle(candidates)
        chosen = max(candidates, key=gain)
        result[names[chosen]].append(subject)
        counts[chosen].update(features[subject])
    return {name: sorted(subjects) for name, subjects in result.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'data/splits.json')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--ratios', nargs=3, type=float, default=(0.7, 0.15, 0.15))
    args = parser.parse_args()
    try:
        errors = validate_labels(args.csv)
        if errors:
            raise ValueError('\n'.join(errors))
        _, rows = read_labels(args.csv)
        if not rows:
            raise ValueError('No labelled subjects; cannot create split')
        splits = make_split(rows, args.ratios, args.seed)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(splits, indent=2) + '\n', encoding='utf-8')
    except (OSError, ValueError) as exc:
        parser.exit(1, f'{exc}\n')
    for name, subjects in splits.items():
        subset = [r for r in rows if r['subject_id'] in subjects]
        coverage = Counter(f"{r['action_code']}/{r['verdict']}" for r in subset)
        print(f'{name}: {len(subjects)} subjects; annotation counts {dict(sorted(coverage.items()))}')
        print('  errors:', dict(sorted(Counter(c for r in subset for c in r['error_codes'].split(';') if c).items())))


if __name__ == '__main__':
    main()
