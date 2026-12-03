"""Video -> local pose -> own ONNX ball -> track/events -> textbook rule judge.

DUNG means no evaluable core check failed, not full technique certainty.
Optional camera/actor/contact context is never inferred from detector scores.
"""
import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import numpy as np
from src.rules.registry import judge_action, supported


def extract_coco17(path, mode='balanced', max_width=960, *, return_extras=False, subject_point=None):
    """Compatibility tuple using the tracked local Halpe26 extractor."""
    from src.pose_track import extract_subject
    # rtmlib prints model paths during initialization. Keep the CLI's stdout a
    # single JSON document; diagnostics belong on stderr.
    with redirect_stdout(sys.stderr):
        data=extract_subject(path,**({'initial_point_norm':subject_point} if subject_point is not None else {}))
    result=(data['kp17'],data['conf17'],float(data['fps']))
    if return_extras:
        extras={k:data[k] for k in ('feet','feet_conf') if k in data}
        extras['video_info']=dict(width=data.get('width'),height=data.get('height'))
        return (*result,extras)
    return result


def judge_video(video, action, *, no_ball=False, ball_model=None, ball_track=None,
                ball_context=None, shooting_hand=None, hoop_box=None, subject_point=None):
    """Single offline entry point; runtime candidate source is own only.

    A pose NPZ without --ball-track stays model-free. Missing optional ball ONNX
    or onnxruntime leaves ball checks unknown and records the precise reason.
    Detection/pose alignment errors remain explicit (no silent resampling).
    """
    cached=str(video).lower().endswith('.npz')
    if cached:
        with np.load(video,allow_pickle=False) as data:
            kp=data['kp17'] if 'kp17' in data else data['kp2d']
            conf=data['conf17'] if 'conf17' in data else data['conf']
            fps=float(data['fps'])
            extras={k:data[k] for k in ('feet','feet_conf') if k in data}
            extras['video_info']=dict(width=int(data['width']) if 'width' in data else None,
                                      height=int(data['height']) if 'height' in data else None)
    else:
        kp,conf,fps,extras=extract_coco17(video,return_extras=True,subject_point=subject_point)
    info=dict(available=False,reason='Ball disabled by --no-ball' if no_ball else 'Pose cache has no runtime video; provide --ball-track')
    if not no_ball:
        ball=None
        if ball_track:
            with np.load(ball_track,allow_pickle=False) as data:
                ball={k:data[k] for k in ('xy','status','conf')}
                if 'evidence' in data:ball['evidence']=data['evidence']
                if 'fps' in data and float(data['fps'])!=fps:
                    raise ValueError('Ball/pose fps differs; refusing to resample')
                if 'meta_json' in data:ball['meta']=json.loads(str(data['meta_json']))
            info=dict(available=True,source='numeric track cache')
        elif not cached:
            from src.ball_detect import detect_video
            from src.ball_track import track_ball
            candidates,info=detect_video(video,ball_model)
            if candidates is not None:
                if len(candidates)!=len(kp) or info['fps']!=fps:
                    raise ValueError('Ball/pose video alignment differs; refusing to resample')
                ball=track_ball(candidates,dict(kp17=kp,conf17=conf),fps)
                ball['meta']['runtime_detector']=info
        if ball is None and not cached:
            from src.ball_track import track_ball
            ball=track_ball([[] for _ in kp],dict(kp17=kp,conf17=conf),fps)
            ball['meta']['reason']=info['reason']
        if ball is not None:
            if len(ball['xy'])!=len(kp):
                raise ValueError('Ball/pose frame count differs; refusing to resample')
            from src.shot_events import detect_shot_events
            extras.update(ball=ball,ball_context=ball_context or {})
            if shooting_hand:extras['shooting_hand']=shooting_hand
            if hoop_box is not None:extras['hoop_box']=hoop_box
            extras['ball_events']=detect_shot_events(ball,dict(kp17=kp,conf17=conf),fps,
                hoop_box,shooting_hand=shooting_hand,kind='shot' if action.startswith('E') else 'departure')
    if shooting_hand:extras['shooting_hand']=shooting_hand
    video_info=extras.pop('video_info',{})        # not a rule input: reported as input-quality advice
    result=judge_action(action,kp,conf,fps,extras=extras)
    result['quality']['ball_runtime']=info
    from src.input_quality import assess
    from src.scoring import score_result
    from src.feedback import build_feedback
    if video_info.get('width') and video_info.get('height'):
        result['quality']['input']=assess(video_info['width'],video_info['height'],fps)
    build_feedback(score_result(result))
    from src.visual import attach_overlays
    attach_overlays(result,kp,conf,fps,video_info.get('width'),video_info.get('height'))
    return result


def main():
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('video')
    ap.add_argument('--action',required=True,choices=supported())
    ap.add_argument('--no-ball',action='store_true',help='disable ball inference and cached ball input')
    ap.add_argument('--ball-model',help='local single-class ONNX (default models/ball/own_best.onnx)')
    ap.add_argument('--ball-track',help='aligned numeric track NPZ, replacing runtime inference')
    ap.add_argument('--ball-context',help='JSON with verified camera/view/actor/interval context; doc16')
    ap.add_argument('--shooting-hand',choices=('left','right'))
    ap.add_argument('--tay-nem',choices=('trai','phai'),help='tay ném/dẫn (người dùng khai)')
    ap.add_argument('--camera-thang',action='store_true',help='người dùng xác nhận điện thoại đặt thẳng')
    ap.add_argument('--mot-nguoi',action='store_true',help='người dùng xác nhận chỉ một người và bóng của họ trong khung')
    ap.add_argument('--goc-ben',choices=('trai','phai'),help='quay ngang: người hướng về phía nào của màn hình')
    ap.add_argument('--chon-nguoi',nargs=2,type=float,metavar=('X','Y'),help='vị trí người cần chấm ở khung đầu, tỉ lệ 0-1 theo chiều rộng/cao (khi có nhiều người)')
    ap.add_argument('--hoop-box',nargs=4,type=float,help='rim-opening xyxy, not backboard/net box')
    args=ap.parse_args()
    ctx=json.loads(Path(args.ball_context).read_text(encoding='utf-8')) if args.ball_context else None
    from src.user_context import build_context
    hand,uctx=build_context(args.tay_nem,args.camera_thang or None,args.mot_nguoi or None,args.goc_ben)
    ctx={**uctx,**(ctx or {})}
    result=judge_video(args.video,args.action,no_ball=args.no_ball,ball_model=args.ball_model,
        ball_track=args.ball_track,ball_context=ctx or None,shooting_hand=args.shooting_hand or hand,hoop_box=args.hoop_box,subject_point=args.chon_nguoi)
    print(json.dumps(result,ensure_ascii=False,indent=2,default=float))


if __name__=='__main__':main()
