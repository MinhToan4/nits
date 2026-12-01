"""Model-free manifest audit with numeric pose/ball caches and named checks."""
import csv
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.judge_video import judge_video


def audit():
    rows, seen = [], set()
    for item in csv.DictReader((ROOT / 'data/open/clips/MANIFEST.csv').open(encoding='utf-8')):
        clip, action = item['file'], item['action_code']
        tag = 'clips_' + clip.replace('/', '_')
        pose = ROOT / 'data/pose2' / (tag + '.pose2.npz')
        track = ROOT / 'data/pose2/ball_overlays' / (tag + '.track.npz')
        if clip in seen or not pose.exists():
            continue
        seen.add(clip)
        for hand in (None, 'left', 'right') if action in ('E2', 'E3', 'E4') else (None,):
            row = dict(clip=clip, action=action, hand=hand or 'auto', track_exists=track.exists())
            try:
                result = judge_video(str(pose), action, ball_track=str(track) if track.exists() else None,
                                     shooting_hand=hand)
                row['result'] = result
                row['names'] = {s: [k for k, v in result['quality']['checks'].items() if v['status'] == s]
                                for s in ('pass', 'fail', 'unknown')}
                if action in ('E2', 'E3', 'E4', 'D1') and track.exists():
                    probe = judge_video(str(pose), action, ball_track=str(track), shooting_hand=hand,
                                        ball_context=dict(camera_upright=True, subject_ball_verified=True))
                    row['context_probe'] = dict(
                        note='Counterfactual diagnostic only: these flags are NOT independent camera/identity verification',
                        result=probe)
                print(clip, row['hand'], result['verdict'], result['coverage_P'], result['coverage_all'],
                      {s: len(v) for s, v in row['names'].items()}, flush=True)
            except ValueError as exc:
                row['exception'] = str(exc)
                print(clip, row['hand'], 'ERROR', str(exc), flush=True)
            rows.append(row)
    referees = {}
    for name, args in [('events', ['tools/eval_events.py']),
                       ('tiers', ['tools/tier_audit.py', 'docs/12_traceability_v2.csv'])]:
        run = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, encoding='utf-8', check=True)
        referees[name] = run.stdout
        print(run.stdout)
    return dict(rows=rows, referees=referees)


if __name__ == '__main__':
    Path(sys.argv[1]).write_text(json.dumps(audit(), ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
