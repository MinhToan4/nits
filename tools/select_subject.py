"""Offline whole-clip subject selection from local Halpe26 detection dumps."""
import argparse
import json
from pathlib import Path
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.pose_track import select_subject

EDGES = [(5,6),(5,7),(7,9),(6,8),(8,10),(5,11),(6,12),
         (11,12),(11,13),(13,15),(12,14),(14,16),(0,5),(0,6)]


def video_path(name):
    stem = name.removesuffix('.dets.npz')
    if stem.startswith('clips_'):
        _, group, filename = stem.split('_', 2)
        return ROOT/'data/open/clips'/group/filename
    if stem.startswith('plos_'):
        return ROOT/'data/open/plos'/stem[len('plos_'):]
    raise ValueError(f'Unknown dump naming convention: {name}')


def contact_sheet(video, out, path):
    """Three full video frames; missing selection is explicitly labelled."""
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise OSError(f'Cannot read local video {video}')
    n = len(out['kp17'])
    times = np.linspace(0, max(0,n-1), 3).round().astype(int)
    panels = []
    try:
        for t in times:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(t))
            ok, image = cap.read()
            if not ok:
                raise OSError(f'Cannot decode {video} frame {t}')
            k, s = out['kp17'][t], out['conf17'][t]
            for a,b in EDGES:
                if np.isfinite(k[[a,b]]).all():
                    color = (0,255,0) if min(s[a],s[b]) > 0 else (0,180,255)
                    cv2.line(image, tuple(k[a].round().astype(int)), tuple(k[b].round().astype(int)), color, 2)
            for p,q in zip(k,s):
                if np.isfinite(p).all():
                    cv2.circle(image, tuple(p.round().astype(int)), 3, (0,255,0) if q>0 else (0,180,255), -1)
            banner = np.zeros((64,image.shape[1],3), np.uint8)
            label = f"frame {t} | track {out['meta']['selected_track_id']} | {'UNSURE' if out['meta']['unsure'] else 'review identity'}"
            cv2.putText(banner, label, (8,24), cv2.FONT_HERSHEY_SIMPLEX, .55, (255,255,255), 1)
            f = out['meta']['framing']
            cv2.putText(banner, 'visible head/torso/legs: '+ '/'.join(f"{f[r+'_visible_frac']:.2f}" for r in ['head','torso','legs']),
                        (8,49), cv2.FONT_HERSHEY_SIMPLEX, .5, (255,255,255), 1)
            panels.append(np.vstack([banner,image]))
    finally:
        cap.release()
    path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(path), np.hstack(panels)):
        raise OSError(f'Cannot write {path}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', help='Substring of a dump filename')
    parser.add_argument('--initial-point', nargs=2, type=float, metavar=('X','Y'))
    args = parser.parse_args()
    dumps = sorted((ROOT/'data/pose2/dets').glob('*.dets.npz'))
    if args.only:
        dumps = [p for p in dumps if args.only in p.name]
    if args.initial_point is not None and len(dumps) != 1:
        parser.error('--initial-point requires exactly one selected dump')
    destination = ROOT/'data/pose2/subjects'
    destination.mkdir(parents=True, exist_ok=True)
    unsure = []
    for path in dumps:
        with np.load(path, allow_pickle=False) as d:
            out = select_subject(d['frame'], d['kp'], d['sc'], d['box'],
                                 float(d['fps']), int(d['width']), int(d['height']),
                                 int(d['n_frames']), initial_point=args.initial_point)
        stem = path.name.removesuffix('.dets.npz')
        video = video_path(path.name)
        meta = out['meta']
        arrays = {k:v for k,v in out.items() if k != 'meta'}
        np.savez_compressed(destination/(stem+'.npz'), **arrays,
                            meta_json=json.dumps(meta, ensure_ascii=False), source_video=str(video))
        contact_sheet(video, out, ROOT/'data/pose2/overlays'/(stem+'.jpg'))
        print(f"{stem}: track={meta['selected_track_id']} duration={meta.get('duration_seconds',0):.3f}s "
              f"motion={meta.get('mean_motion',0):.3f} torso/s torso_px={meta.get('mean_torso_px')} "
              f"score={meta.get('score',0):.4f} {'UNSURE' if meta['unsure'] else ''}", flush=True)
        for candidate in sorted(meta['candidates'], key=lambda c:c['score'], reverse=True)[:3]:
            print('  candidate:', json.dumps(candidate), flush=True)
        if meta['unsure']:
            unsure.append((stem, meta['uncertainty_reasons']))
    print('\nUNSURE clips (geometry cannot prove basketball actor identity):')
    for name, reasons in unsure:
        print(name+': '+'; '.join(reasons))


if __name__ == '__main__':
    main()
