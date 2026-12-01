"""Reproducible LOCO validation. Labels enter ONLY the training scorer.

No subject duplicates: the ten labelled jump clips are the ten folds. All
configurations use the exact production interfaces. A held-out clip's labels
cannot affect its selected configuration. This is internal validation, not an
independent test set: the algorithm was developed on this small corpus.
"""
from itertools import product
from pathlib import Path
import json
import sys
import numpy as np
import yaml

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.events import foot_events, release_proxy

GRID=yaml.safe_load((ROOT/'src/rules/events2_cv_thresholds.yaml').read_text(encoding='utf8'))
LIMITS=yaml.safe_load((ROOT/'tools/events2_validation_thresholds.yaml').read_text(encoding='utf8'))


def configurations():
    keys=list(GRID)
    return [dict(zip(keys,values)) for values in product(*(GRID[k]['value'] for k in keys))]


def predict(data,params):
    p,c,f,fc,fps=data
    ev=foot_events(p,c,f,fc,fps,_params=params)
    jump=ev['primary_jump']
    rp=release_proxy(p,c,fps,_params=params)
    return dict(T=jump['takeoff_frame'] if jump else None,
                L=jump['landing_frame'] if jump else None,Rp=rp['frame'],
                foot_reason=ev['reason'],proxy_reason=rp['reason'])


def score(predictions,truth,train_ids):
    """Lexicographic: gross errors, abstentions, median error, total error.

    The fixed gross-error limit comes from the user's evaluation contract, not
    from searching this data. Deterministic configuration order breaks ties.
    """
    err=[]
    missing=0
    for i in train_ids:
        for key in ('T','L','Rp'):
            value=predictions[i][key]
            if value is None:
                missing+=1
            else:
                err.append(abs(value-truth[i][key]))
    return (sum(e>LIMITS['gross_error']['value'] for e in err),missing,
            float(np.median(err)) if err else float('inf'),sum(err))


def select(predictions,truth,train_ids):
    return min(range(len(predictions)),key=lambda k:score(predictions[k],truth,train_ids))


def summary(rows,field):
    result={}
    for key in ('T','L','Rp'):
        e=[abs(r[field][key]-r['truth'][key]) for r in rows if r[field][key] is not None]
        result[key]=dict(answers=len(e),denominator=len(rows),median_abs=float(np.median(e)) if e else None,
                         max_abs=max(e) if e else None,
                         gross=sum(x>LIMITS['gross_error']['value'] for x in e))
    return result


def main():
    labels=json.loads((ROOT/'data/event_labels.json').read_text(encoding='utf8'))
    labels=[r for r in labels if r.get('takeoff') is not None]
    configs=configurations()
    truth=[dict(T=r['takeoff'],L=r['landing'],Rp=r['release']) for r in labels]
    data=[]
    for row in labels:
        with np.load(ROOT/'data/pose2/subjects'/f"{row['clip']}.ogv.npz") as d:
            data.append(tuple(d[k] for k in ('kp17','conf17','feet','feet_conf'))+(float(d['fps']),))
    predictions=[]
    for k,params in enumerate(configs):
        predictions.append([predict(d,params) for d in data])
        if (k+1)%len(labels)==0:
            print(f'completed {k+1}/{len(configs)} configurations',flush=True)
    ids=list(range(len(labels)))
    full=select(predictions,truth,ids)
    rows=[]
    for i,label in enumerate(labels):
        train=[j for j in ids if j!=i]
        chosen=select(predictions,truth,train)
        rows.append(dict(clip=label['clip'],truth=truth[i],in_sample=predictions[full][i],
                         loco=predictions[chosen][i],config=configs[chosen],training_clips=[labels[j]['clip'] for j in train]))
    result=dict(configurations=len(configs),selected=configs[full],rows=rows,
                in_sample=summary(rows,'in_sample'),loco=summary(rows,'loco'))
    out=ROOT/'tools/events2_cv_results.json'
    out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf8')
    print(json.dumps({k:result[k] for k in ('selected','in_sample','loco')},indent=2))
    print('clip | in-sample signed T L Rp | LOCO signed T L Rp')
    for r in rows:
        errors=lambda field: ' '.join('-' if r[field][k] is None else f"{r[field][k]-r['truth'][k]:+d}" for k in ('T','L','Rp'))
        print(f"{r['clip']} | {errors('in_sample')} | {errors('loco')}")
    # Write production parameters only on explicit local invocation. The
    # ordinary validator is read-only with respect to detector configuration.
    if '--write-config' in sys.argv:
        payload={k:dict(value=v,unit=GRID[k]['unit'],source='heuristic - needs calibration') for k,v in configs[full].items()}
        (ROOT/'src/rules/events2_thresholds.yaml').write_text(yaml.safe_dump(payload,sort_keys=False),encoding='utf8')


if __name__=='__main__':
    main()
