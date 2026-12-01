"""Offline before/after pose diagnostics. Run from repository root.

Default lists every manifest/PLOS clip and processes three motivating cases.
--all processes everything; --only SUBSTRING selects other clips. --max-frames
explicitly evaluates only a prefix, comparing the same cached prefix.
No identity ground truth exists: switch counts are reported as unknown.
"""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.pose_track import C, extract_subject, local_body, torso_size, TORSO


def metrics(k, s):
    k, s = np.asarray(k), np.asarray(s)
    valid = np.isfinite(k[:, TORSO]).all((1, 2)) & (s[:, TORSO] >= C['confidence']).all(1)
    sizes = torso_size(k)
    center = k[:, TORSO].mean(1)
    adjacent = valid[1:] & valid[:-1]
    jumps = np.linalg.norm(np.diff(center, axis=0), axis=1)/sizes[:-1]
    confidence = np.where(np.isfinite(s), s, 0)
    return dict(torso_px=float(np.median(sizes[valid])) if valid.any() else None,
                valid_frac=float(valid.mean()) if len(k) else 0,
                mean_conf=float(confidence.mean()) if confidence.size else 0,
                max_jump=float(jumps[adjacent].max()) if adjacent.any() else None,
                id_switches=None)


def cache_for(path):
    return next((p for p in (path.with_suffix('.pose.npz'), path.with_name(path.stem+'_pose.npz')) if p.exists()), None)


def fmt(value):
    return '?' if value is None else f'{value:.3f}'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--only', action='append', default=[])
    ap.add_argument('--max-frames', type=int)
    ap.add_argument('--cached-only', action='store_true', help='Report saved pose2 results without inference')
    ap.add_argument('--initial-point', nargs=2, type=float, metavar=('X', 'Y'),
                    help='Manual full-frame torso point; applies to each selected clip')
    ap.add_argument('--tag', default='', help='Output filename suffix for comparison variants')
    args = ap.parse_args()
    if args.max_frames is not None and args.max_frames < 1:
        ap.error('--max-frames must be positive')
    if args.tag and not args.tag.replace('_', '').replace('-', '').isalnum():
        ap.error('--tag must contain only letters, digits, underscore or hyphen')
    clips_root = ROOT/'data/open/clips'
    with (clips_root/'MANIFEST.csv').open(encoding='utf-8-sig', newline='') as f:
        clips = [clips_root/r['file'] for r in csv.DictReader(f)]
    clips += sorted((ROOT/'data/open/plos').glob('s00?.ogv'))
    selection = args.only or ['mart570_dribble_low_right', 'marianna_tolo', 'defense_footwork']
    body = None
    print('| Clip | Stage | T | torso px | valid frac | mean conf | max jump/torso | ID switches | sec/frame |', flush=True)
    print('|---|---|---:|---:|---:|---:|---:|---|---:|', flush=True)
    for path in clips:
        name = path.relative_to(ROOT).as_posix()
        output = clips_root/(('plos_' if 'plos' in path.parts else path.parent.name+'_')+path.stem+('_'+args.tag if args.tag else '')+'.pose2.npz')
        compare_frames = args.max_frames
        if args.cached_only and output.exists():
            with np.load(output) as z:
                if bool(z['partial']):
                    compare_frames = len(z['kp17'])
        cached = cache_for(path)
        old = None
        if cached:
            with np.load(cached) as z:
                key = 'kp' if 'kp' in z else 'kp2d'
                old = (z[key][:compare_frames], z['conf'][:compare_frames])
            m = metrics(*old)
            print(f'| {name} | before | {len(old[0])} | '+ ' | '.join(fmt(m[k]) for k in m) + ' | - |', flush=True)
        else:
            print(f'| {name} | before: cache missing | | | | | | ? | |', flush=True)
        if args.cached_only:
            if output.exists():
                with np.load(output) as z:
                    m = metrics(z['kp17'], z['conf17'])
                    meta = json.loads(str(z['meta_json']))
                    label = 'after (partial)' if bool(z['partial']) else 'after'
                    print(f'| {name} | {label} | {len(z["kp17"])} | '+ ' | '.join(fmt(m[k]) for k in m) + f' | {fmt(meta["seconds_per_frame"])} |', flush=True)
            else:
                print(f'| {name} | after: not run | | | | | | ? | |', flush=True)
            continue
        if not args.all and not any(s in name for s in selection):
            print(f'| {name} | after: not run | | | | | | ? | |', flush=True)
            continue
        try:
            body = local_body() if body is None else body
            out = extract_subject(path, body=body, max_frames=args.max_frames,
                                  initial_point=args.initial_point)
            m = metrics(out['kp17'], out['conf17'])
            arrays = {k: v for k, v in out.items() if k != 'meta'}
            np.savez_compressed(output, **arrays, meta_json=json.dumps(out['meta']),
                                source_video=str(path), partial=args.max_frames is not None)
            print(f'| {name} | after | {len(out["kp17"])} | '+ ' | '.join(fmt(m[k]) for k in m) + f' | {out["meta"]["seconds_per_frame"]:.3f} |', flush=True)
            print('META '+json.dumps(dict(clip=name, **{k: v for k, v in out['meta'].items() if k != 'thresholds'})), flush=True)
        except Exception as exc:
            print(f'| {name} | after ERROR: {type(exc).__name__}: {exc} | | | | | | ? | |', flush=True)


if __name__ == '__main__':
    main()
