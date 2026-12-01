from pathlib import Path
import json,sys
import numpy as np
import yaml
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.ball_track import load_candidates, track_ball, L
ROOT=Path(__file__).resolve().parents[1]
GRID={k:v['value'] for k,v in yaml.safe_load((ROOT/'src/rules/ball2_experiment_thresholds.yaml').read_text(encoding='utf-8')).items()}

def train_data():
    labels=[x for x in json.loads((ROOT/'data/ball_labels.json').read_text()) if x['split']=='train']
    grouped={}
    for x in labels: grouped.setdefault('clips_'+x['clip'].replace('/','_'),[]).append(x)
    data=[]
    for name,items in grouped.items():
        with np.load(ROOT/'data/pose2/subjects'/(name+'.npz'),allow_pickle=False) as d:
            subject={k:d[k] for k in ('kp17','conf17')};fps=float(d['fps'])
        n=len(subject['kp17'])
        c=load_candidates(ROOT/'data/pose2/ball3'/(name+'.top.npz'),ROOT/'data/pose2/sens'/(name+'.ball.npz'),n)
        with np.load(ROOT/'data/pose2/ownball'/(name+'.ball.npz'),allow_pickle=False) as d:
            for f,b,s in zip(d['frame'],d['box'],d['conf']):
                if s>=L['min_conf']:c[int(f)].append(dict(xy=(b[:2]+b[2:])/2,box=b,conf=float(s),source='own'))
        data.append((name,items,subject,fps,c))
    return data

def score(data):
    hits=total=fa=fai=absent=0;cov=[]
    for name,items,subject,fps,c in data:
        tr=track_ball(c,subject,fps);ok=tr['status']!='lost';cov.append(float(ok.mean()))
        for it in items:
            f=it['frame']
            if it['box']:
                x0,y0,x1,y1=it['box'];w=x1-x0;h=y1-y0
                total+=1;hits+=bool(ok[f] and x0-.5*w<=tr['xy'][f,0]<=x1+.5*w and y0-.5*h<=tr['xy'][f,1]<=y1+.5*h)
            else:absent+=1;fa+=int(tr['status'][f]=='detected');fai+=int(ok[f])
    return dict(hit=[hits,total],fa_detected=[fa,absent],fa_bridged=[fai,absent],mean_clip_coverage=float(np.mean(cov)))

if __name__=='__main__':
    print(json.dumps(score(train_data()),indent=2))

# Run explicitly, never by pytest; hold-out labels are discarded before scoring.
def sweep():
    data=train_data();out=[]
    initial=dict(L)
    for radius in GRID['subject_radius']:
        for score_min in GRID['far_conf']:
            for k in GRID['support_frames']:
                L.update(subject_radius=radius,far_conf=score_min,support_frames=k)
                out.append(dict(radius=radius,far_conf=score_min,k=k,**score(data)))
    L.clear();L.update(initial)
    (ROOT/'data/pose2/ball_overlays/train_sweep.json').write_text(json.dumps(out,indent=2))
    print(json.dumps(out,indent=2))
