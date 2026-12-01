"""Regenerate final fusion caches, all-clip event report and six video overlays.

No labelled frames are loaded here. Event detection uses measured evidence only.
"""
from pathlib import Path
import sys,json
import numpy as np
import cv2
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.ball_track import evaluate,L
from src.shot_events import detect_shot_events
from src.rules.registry import judge_action
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/pose2/ball_overlays'
SELECTED={'plos_s001.ogv','plos_s003.ogv','plos_s009.ogv',
          'plos_s007.ogv','clips_E2_bball_youth_shot_05.ogv',
          'clips_G3_bball_youth_defense_footwork_06.ogv'}


def report():
    coverage=evaluate(ROOT,write_overlays=False)
    rows=[];sanity=[]
    for pp in sorted((ROOT/'data/pose2/subjects').glob('*.npz')):
        name=pp.stem
        with np.load(pp,allow_pickle=False) as d:
            subject={k:d[k] for k in ('kp17','conf17')};fps=float(d['fps']);video=str(d['source_video'])
            feet={k:d[k] for k in ('feet','feet_conf') if k in d}
        with np.load(OUT/(name+'.track.npz'),allow_pickle=False) as d:
            ball={k:d[k] for k in ('xy','status','conf','evidence')};ball['meta']=json.loads(str(d['meta_json']))
        kind='departure' if 'D1_' in name or 'G3_' in name else 'shot'
        ev=detect_shot_events(ball,subject,fps,kind=kind)
        row=dict(clip=name,held_intervals=len(ev['held_intervals']),release=ev['release'],apex=ev['apex'],
                 detected_fraction=ev['meta']['detected_fraction'],kind=kind)
        rows.append(row)
        if name in SELECTED:
            cap=cv2.VideoCapture(video);writer=None;tiles=[]
            release=ev['release']['frame']
            samples=set(np.linspace(0,len(ball['xy'])-1,L['overlay_samples']).astype(int))
            if release is not None:samples.update(range(max(0,release-1),min(len(ball['xy']),release+2)))
            try:
                for t in range(len(ball['xy'])):
                    ok,frame=cap.read()
                    if not ok:raise RuntimeError(f'Cannot read overlay {name}/{t}')
                    valid=ball['evidence'][t]!='lost'
                    if valid:
                        xy=tuple(np.rint(ball['xy'][t]).astype(int))
                        cv2.circle(frame,xy,9,(0,255,0) if ball['evidence'][t]=='detected' else (0,255,255),2)
                    for wrist in subject['kp17'][t,[9,10]]:
                        if np.isfinite(wrist).all():cv2.circle(frame,tuple(np.rint(wrist).astype(int)),4,(255,255,255),1)
                    width=L['overlay_width'];height=round(frame.shape[0]*width/frame.shape[1]);height+=height%2
                    frame=cv2.resize(frame,(width,height))
                    label=f"frame {t} | evidence: {ball['evidence'][t]}"
                    cv2.putText(frame,label,(8,18),cv2.FONT_HERSHEY_SIMPLEX,.45,(0,255,255),1)
                    label=f"release: {release if release is not None else 'UNKNOWN'}"
                    cv2.putText(frame,label,(8,36),cv2.FONT_HERSHEY_SIMPLEX,.45,(0,255,255),1)
                    if t==release:
                        cv2.putText(frame,'RELEASE (ball-wrist proxy)',(8,54),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,0,255),2)
                    if writer is None:
                        writer=cv2.VideoWriter(str(OUT/(name+'.ball2.mp4')),cv2.VideoWriter_fourcc(*'mp4v'),fps,(width,height))
                        if not writer.isOpened():raise RuntimeError('MP4 encoder unavailable')
                    writer.write(frame)
                    if t in samples:tiles.append(frame)
            finally:
                cap.release()
                if writer is not None:writer.release()
            if tiles:cv2.imwrite(str(OUT/(name+'.ball2.jpg')),np.vstack(tiles))
        if name in {'plos_s001.ogv','plos_s003.ogv','plos_s006.ogv','plos_s008.ogv','plos_s009.ogv'}:
            action={'plos_s001.ogv':'E2','plos_s009.ogv':'E3'}.get(name,'E4')
            args=(action,subject['kp17'],subject['conf17'],fps)
            before=judge_action(*args,extras=feet)
            after=judge_action(*args,extras={**feet,'ball':ball,'ball_context':dict(camera_upright=True,subject_ball_verified=True)})
            sanity.append(dict(clip=name,action=action,before=before['verdict'],after=after['verdict'],
                               coverage_all=after['coverage_all'],ball_errors=[e for e in after['errors'] if e['evidence'].get('ball_proxy')]))
    (OUT/'events_report_ball2.json').write_text(json.dumps(rows,indent=2))
    (OUT/'correct_form_ball2.json').write_text(json.dumps(sanity,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(dict(events=rows,correct_form=sanity),indent=2))

if __name__=='__main__':report()
