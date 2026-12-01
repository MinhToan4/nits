"""Explicit offline cache-equivalence experiment, not a technique accuracy test."""
from pathlib import Path
import sys,json,time
import numpy as np
import cv2
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.ball_detect import BallDetector,box_iou,L
from tests.ball2_experiments import GRID
ROOT=Path(__file__).resolve().parents[1]

def run():
    detector=BallDetector();rows=[]
    names=['plos_s001.ogv','plos_s009.ogv','clips_E2_bball_youth_shot_05.ogv']
    for name in names:
        with np.load(ROOT/'data/pose2/subjects'/(name+'.npz'),allow_pickle=False) as d:
            video=str(d['source_video'])
        with np.load(ROOT/'data/pose2/ownball'/(name+'.ball.npz'),allow_pickle=False) as d:
            f,b,c=d['frame'],d['box'],d['conf']
        # Fixed temporal sampling of cached-present frames, independent of labels.
        selected=np.unique(f)[np.linspace(0,len(np.unique(f))-1,GRID['runtime_samples']).astype(int)]
        cap=cv2.VideoCapture(video)
        for t in selected:
            cap.set(cv2.CAP_PROP_POS_FRAMES,int(t));ok,im=cap.read()
            if not ok:raise RuntimeError(f'Cannot read {name}/{t}')
            start=time.perf_counter();out=detector(im);elapsed=time.perf_counter()-start
            ids=np.flatnonzero(f==t);top=ids[np.argmax(c[ids])]
            iou=float(box_iou(b[top],np.asarray([out[0]['box']]))[0]) if out else 0.
            rows.append(dict(clip=name,frame=int(t),top_iou=iou,elapsed_s=elapsed,
                             cached_score=float(c[top]),runtime_score=out[0]['conf'] if out else None))
        cap.release()
    report=dict(input_shape=[1,3,960,960],output_shape=[1,5,18900],checked=len(rows),
                iou_pass=sum(r['top_iou']>=L['equivalence_iou'] for r in rows),
                mean_cpu_seconds=float(np.mean([r['elapsed_s'] for r in rows])),rows=rows)
    (ROOT/'data/pose2/ball_overlays/runtime_equivalence.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
if __name__=='__main__':run()
