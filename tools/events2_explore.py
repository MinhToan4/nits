"""Unlabelled trajectory diagnostics; never loads the event labels."""
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.rules.registry import judge_action
from src.events import C

OUT = ROOT / 'tools/events2_artifacts'
OUT.mkdir(exist_ok=True)


def verdicts():
    result = {}
    for path in sorted((ROOT/'data/pose2/subjects').glob('*.npz')):
        name = path.name
        if name.startswith('clips_'):
            action = name.split('_')[1]
        else:
            action = {'s001':'E2','s002':'E9','s003':'E4','s004':'E3',
                      's005':'E3','s006':'E4','s007':'E9','s008':'E4','s009':'E3'}[name[5:9]]
        d = np.load(path)
        r = judge_action(action, d['kp17'], d['conf17'], float(d['fps']),
                         extras=dict(feet=d['feet'], feet_conf=d['feet_conf']))
        result[name] = dict(action=action, verdict=r['verdict'], errors=r['errors'],
                            checks=r['quality']['checks'], coverage=r['coverage'])
    return result


def plots():
    paths = list(sorted((ROOT/'data/pose2/subjects').glob('plos_*.npz')))
    paths += list(sorted((ROOT/'data/pose2/subjects').glob('clips_E2_*.npz')))[:2]
    fig, axes = plt.subplots(len(paths), 2, figsize=(19, 3*len(paths)))
    for row, path in enumerate(paths):
        d = np.load(path)
        p, f = d['kp17'].astype(float), d['feet'].astype(float)
        p[d['conf17']<C['confidence']] = np.nan
        f[d['feet_conf']<C['confidence']] = np.nan
        scale = np.nanmedian(np.linalg.norm(p[:,[5,6]].mean(1)-p[:,[11,12]].mean(1),axis=1))
        hip = p[:,[11,12],1].mean(1)/scale
        for j in (0,1):
            ax = axes[row,j]
            ax.set_title(path.stem)
            ax.grid(True)
            ax.set_xticks(np.arange(0,len(p),10))
        ax=axes[row,0]
        ax.plot(hip-hip[0],label='hip y')
        for s,ids in enumerate(((0,2,4),(1,3,5))):
            y=np.nanmax(f[:,ids,1],axis=1)/scale
            ax.plot(y-y[0],label=('L','R')[s]+' lowest sole')
        ax.legend()
        ax=axes[row,1]
        for s in (0,1):
            ax.plot(p[:,9+s,1]/scale-hip,label=('L','R')[s]+' wrist-hip y')
            a=p[:,5+s]-p[:,7+s]; b=p[:,9+s]-p[:,7+s]
            ext=-np.sum(a*b,axis=1)/np.maximum(1e-9,np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1))
            ax.plot(ext,label=('L','R')[s]+' extension')
        ax.legend()
    fig.tight_layout()
    fig.savefig(OUT/'trajectories.png',dpi=100)


if __name__ == '__main__':
    import json
    if '--verdicts' in sys.argv:
        print(json.dumps(verdicts(),ensure_ascii=False,indent=2))
    else:
        plots()
