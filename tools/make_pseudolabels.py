"""Optional SELF-TRAINING candidates; NEVER ground truth or validation data.

Both cached detectors must agree in box IoU AND be near a supported subject
wrist. Human review is still required. Output contains basketball class 0 only;
unlabelled hoops/players must be annotated before multiclass training.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.ball_track import load_candidates, subject_geometry
from tools.colab_train_ball import settings


def box_iou(a,b):
    a,b=np.asarray(a,float),np.asarray(b,float)
    wh=np.maximum(0,np.minimum(a[2:],b[2:])-np.maximum(a[:2],b[:2]))
    overlap=float(np.prod(wh))
    union=float(np.prod(a[2:]-a[:2])+np.prod(b[2:]-b[:2])-overlap)
    return overlap/union if union>0 else 0.


def agreed_box(candidates,wrists,scale,cfg):
    """Return best agreement pair, not duplicate anchors from one detector."""
    wrists=np.asarray(wrists,float)
    wrists=wrists[np.isfinite(wrists).all(1)]
    if not len(wrists) or scale is None: return None
    pairs=[]
    for a in candidates:
        if a['source']!='yolox' or a['conf']<cfg['pseudo_conf']: continue
        for b in candidates:
            if b['source']!='coco' or b['conf']<cfg['pseudo_conf']: continue
            iou=box_iou(a['box'],b['box'])
            if iou<cfg['pseudo_iou']: continue
            box=(np.asarray(a['box'])+np.asarray(b['box']))/2
            xy=(box[:2]+box[2:])/2
            distance=np.linalg.norm(wrists-xy,axis=1).min()/scale
            if distance<=cfg['pseudo_wrist']:
                pairs.append((iou,box,min(a['conf'],b['conf']),float(distance)))
    return max(pairs,key=lambda p:p[0]) if pairs else None


def main():
    import cv2
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('--settings',type=Path,default=ROOT/'src/rules/ball_training_thresholds.yaml')
    parser.add_argument('--output',type=Path,required=True,help='separate SELF_TRAINING folder, never valid/test')
    parser.add_argument('--exclude-clips',nargs='*',default=[],help='cache names held out for manual validation')
    parser.add_argument('--dry-run',action='store_true',help='count proposals; write nothing')
    args=parser.parse_args()
    if any(part.lower() in {'val','valid','test','validation'} for part in args.output.parts):
        raise ValueError('Self-training output must not be inside a validation/test path')
    provenance,cfg=settings(args.settings)
    rows=[]
    for pp in sorted((args.root/'data/pose2/subjects').glob('*.npz')):
        if pp.stem in args.exclude_clips: continue
        with np.load(pp,allow_pickle=False) as d:
            p,_,scale=subject_geometry({k:d[k] for k in ('kp17','conf17')},len(d['kp17']))
            video=str(d['source_video'])
        candidates=load_candidates(args.root/'data/pose2/ball3'/(pp.stem+'.top.npz'),
                                   args.root/'data/pose2/sens'/(pp.stem+'.ball.npz'),len(p))
        cap=None if args.dry_run else cv2.VideoCapture(video)
        try:
            for t in range(0,len(p),cfg['pseudo_stride']):
                pair=agreed_box(candidates[t],p[t,[9,10]],scale,cfg)
                if pair is None: continue
                iou,box,confidence,distance=pair
                row=dict(clip=pp.stem,video=video,frame=t,iou=iou,min_confidence=confidence,
                         wrist_torso=distance,source='SELF_TRAINING_NOT_GROUND_TRUTH',
                         review_required=True,missing_other_class_annotations=True)
                if not args.dry_run:
                    cap.set(cv2.CAP_PROP_POS_FRAMES,t)
                    ok,frame=cap.read()
                    if not ok: raise ValueError(f'Cannot decode {video} frame {t}')
                    h,w=frame.shape[:2]
                    box=np.clip(box,[0,0,0,0],[w,h,w,h])
                    centre=(box[:2]+box[2:])/2/[w,h]
                    wh=(box[2:]-box[:2])/[w,h]
                    if (wh<=0).any(): continue
                    # Decode pixel hash prevents duplicate aliases of PLOS clips
                    # from silently multiplying the same training observation.
                    digest=hashlib.sha256(frame.tobytes()).hexdigest()
                    row['pixel_sha256']=digest
                    if any(r.get('pixel_sha256')==digest for r in rows): continue
                    for sub in ('images','labels'): (args.output/sub).mkdir(parents=True,exist_ok=True)
                    name=pp.stem+f'_{t:06d}'
                    image=args.output/'images'/(name+'.jpg')
                    if not cv2.imwrite(str(image),frame,[cv2.IMWRITE_JPEG_QUALITY,cfg['pseudo_quality']]):
                        raise OSError(f'Cannot save {image}')
                    label=args.output/'labels'/(name+'.txt')
                    label.write_text('0 '+' '.join(f'{v:.9f}' for v in [*centre,*wh])+'\n',encoding='utf-8')
                rows.append(row)
        finally:
            if cap is not None: cap.release()
    if not args.dry_run:
        args.output.mkdir(parents=True,exist_ok=True)
        (args.output/'manifest.json').write_text(json.dumps(dict(settings=provenance,proposals=rows),indent=2),encoding='utf-8')
        (args.output/'REVIEW_REQUIRED.txt').write_text('SELF-TRAINING ONLY. Review every ball and annotate all hoops/players. Never mix into valid/test. Split by source recording, including alias clips.\n',encoding='utf-8')
    print(json.dumps(dict(proposals=len(rows),clips=sorted({r['clip'] for r in rows}),dry_run=args.dry_run)))


if __name__=='__main__': main()
