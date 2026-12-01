"""Conservative ball adapter before apply_verdict. Never promotes B to P.

Only complete measurable predicates may replace an existing unknown check.
Source clauses read directly: 227/244/280/302/339 (preparation), 488/493/496
(E3 late), 511 (E4 waist to shoulder). Larger grip/spin/path predicates stay
unknown when only a partial positional observation is available.
"""
from pathlib import Path
import numpy as np
import yaml
from scipy.signal import find_peaks

from src.ball_track import subject_geometry, detected_evidence, runs
from src.shot_events import detect_shot_events, L as EVENT_LIMIT
from src.events import C, THRESHOLDS as POSE_EVENT_THRESHOLDS

THRESHOLDS=yaml.safe_load(Path(__file__).with_name('ball_rules_thresholds.yaml').read_text(encoding='utf-8'))
L={k:v['value'] for k,v in THRESHOLDS.items()}
LAYUP_THRESHOLDS=yaml.safe_load(Path(__file__).with_name('layup_thresholds.yaml').read_text(encoding='utf-8'))
PREPARATION={'C1':'abdomen','C2':'abdomen','C4':'waist','C6':'chest','C8':'chest'}


def _interval(value,n):
    return (isinstance(value,(list,tuple)) and len(value)==2 and
            all(isinstance(v,(int,np.integer)) and not isinstance(v,(bool,np.bool_)) for v in value)
            and 0<=value[0]<value[1]<=n)


def enrich_ball(out,kp,conf,fps,extras,lines,core,tiers):
    """Use extras['ball'], optional ['ball_events'], ['ball_context'].

    Context is explicit evidence: camera_upright, subject_ball_verified, profile
    view + forward_sign, preparation_interval/path_interval. Do not infer actor
    identity or depth from detector confidence. Event caches are recomputed to
    prevent stale/misaligned release frames from affecting a verdict.
    """
    action=out['action']
    core,tiers=dict(core),dict(tiers)
    checks=out['quality']['checks']
    if action=='E4' and lines.get('ball_path'):
        # Fixed per-action denominator, even when no track was supplied.
        core['ball_path']='B'; tiers['ball_path']='B'
        checks.setdefault('ball_path',dict(status='unknown',reason='No measured ball path supplied',
                                           tier='B',textbook_lines=lines['ball_path']))
    if not extras or extras.get('ball') is None: return core,tiers
    ball=extras['ball']
    n=len(kp)
    xy=np.asarray(ball['xy'],float)
    status=np.asarray(ball['status'])
    confidence=np.asarray(ball['conf'],float)
    if xy.shape!=(n,2) or status.shape!=(n,) or confidence.shape!=(n,):
        raise ValueError('extras ball must align exactly with subject pose')
    ctx=extras.get('ball_context') or {}
    p,_,scale=subject_geometry(dict(kp17=kp,conf17=conf),n)
    events=detect_shot_events(ball,dict(kp17=kp,conf17=conf),fps,
                              extras.get('hoop_box'),shooting_hand=extras.get('shooting_hand'),
                              kind='shot' if action.startswith('E') else 'departure')
    out['metrics']['ball_events']=events
    out['quality']['ball_event_cache_recomputed']=extras.get('ball_events') is not None
    valid=detected_evidence(ball)&np.isfinite(xy).all(1)&np.isfinite(confidence)&(confidence>=EVENT_LIMIT['event_conf'])
    out['metrics']['ball_detected_fraction']=float(valid.mean()) if n else 0.
    out['quality']['ball_identity_verified']=ctx.get('subject_ball_verified') is True
    out['quality']['ball_prerequisites']=dict(
        supported_torso_scale=scale is not None,
        camera_upright=ctx.get('camera_upright') is True,
        subject_ball_verified=ctx.get('subject_ball_verified') is True,
        observed_unique_departure=events['release']['status']=='observed',
        labelled_path_interval=_interval(ctx.get('path_interval'),n),
        rim_opening_supplied=extras.get('hoop_box') is not None,
        note='Rim opening is needed for crossing/outcome, not lift, elbow height or body-apex timing')

    def unknown(key,reason):
        if key not in lines or not lines[key]: return
        checks[key]=dict(status='unknown',reason=reason,tier=tiers.get(key,'B'),textbook_lines=lines[key])
        out['errors'][:]=[e for e in out['errors'] if e['evidence'].get('rule',e['evidence'].get('check'))!=key]

    def record(key,value,limit,bad,frame,detail,code=None,thresholds=THRESHOLDS,**evidence):
        if not lines.get(key):
            raise ValueError(f'No textbook citation for {action}/{key}')
        unknown(key,'')
        tier=tiers.get(key,'B')
        core[key]=tiers[key]=tier
        threshold=thresholds[limit].copy()
        checks[key]=dict(status='fail' if bad else 'pass',value=float(value),frame=int(frame),
                         threshold=threshold,textbook_lines=lines[key],tier=tier,detail=detail,**evidence)
        if bad:
            out['errors'].append(dict(code=code or action+'_'+key+'_proxy',name_vi=detail,
                 frame=int(frame),value=float(value),threshold=threshold,textbook_lines=lines[key],
                 evidence=dict(rule=key,detail=detail,tier=tier,ball_proxy=True,textbook_lines=lines[key],**evidence)))

    def context_reason():
        if scale is None: return 'No supported torso scale'
        if ctx.get('camera_upright') is not True:
            return 'Upright fixed-camera evidence not supplied; image-y is not established vertical'
        if ctx.get('subject_ball_verified') is not True:
            return 'Ball-to-subject identity unverified (multiple players/balls may be present)'
        return ''

    def supported_interval(interval,duration):
        if not _interval(interval,n): return 'Independently segmented interval not supplied/invalid'
        a,b=interval
        if (b-a)/fps<duration: return 'Segment too short for this ball criterion'
        if not valid[a:b].all(): return 'Segment has lost/interpolated/low-score ball frames; actual detections required'
        if not np.isfinite(p[a:b][:,[5,6,11,12]]).all(): return 'Missing/low-confidence torso during ball segment'
        length=np.linalg.norm(p[a:b,[5,6]].mean(1)-p[a:b,[11,12]].mean(1),axis=1)
        if length.min()<=0 or length.max()/length.min()>L['max_torso_ratio']:
            return 'Changing/foreshortened torso scale; ball height normalisation unreliable'
        seg=ball.get('meta',{}).get('segments')
        if seg is not None and len(set(np.asarray(seg)[a:b]))!=1:
            return 'Ball track reinitialises inside measurement interval'
        wrist=p[a:b][:,[9,10]]
        distance=np.linalg.norm(wrist-xy[a:b,None],axis=2)/scale
        distance[~np.isfinite(distance)]=np.inf
        if not np.all(distance.min(1)<=EVENT_LIMIT['held_distance']):
            return 'Ball not continuously associated with a visible wrist in the held-path interval'
        return ''

    def path_interval():
        """Use labelled phases, or the whole terminal held run before departure.

        A release threshold crossing is not the start of a lift. In particular,
        an observed run beginning after a missing frame cannot certify its
        preparation endpoint. Never search for favourable chest/head samples.
        """
        if ctx.get('path_interval') is not None:
            return ctx['path_interval'], 'caller-labelled path'
        release=events['release']
        if release['status']!='observed':
            return None, 'Automatic path needs a unique measured departure: '+release['reason']
        held=[h for h in events['held_intervals'] if h['hand']==release['hand']
              and h['end']-1==release['interval'][0]]
        if len(held)!=1:
            return None, 'No unique terminal held-proximity interval for this departure'
        a,b=held[0]['start'],held[0]['end']
        if a and not valid[a-1]:
            return None, 'Terminal held path starts after missing ball evidence; preparation truncated'
        window=max(1,int(np.ceil(fps*L['preparation_seconds'])))
        if b-a<2*window or not np.isfinite(p[a:a+window,[5,6]]).all():
            return None, 'Terminal held path lacks sustained preparation and set-point endpoints'
        relative=(xy[a:a+window,1]-p[a:a+window,[5,6]].mean(1)[:,1])/scale
        if np.ptp(relative)>EVENT_LIMIT['distance_jitter']*max(1,window-1):
            return None, 'Terminal held run begins in motion; preparation endpoint not established'
        band='chest' if action=='E2' else 'waist'
        if not L[band+'_low']<=float(np.median(relative))<=L[band+'_high']:
            return None, 'Terminal held run has no observed '+band+' preparation; full lift is truncated/unsegmented'
        return [a,b], 'whole terminal held run with supported stationary preparation before measured departure'

    if action in ('E2','E3','E4'):
        if action=='E4':
            interval=ctx.get('path_interval')
            path_reason='Waist-to-shoulder preparation interval required; terminal pre-release hold includes the later shooting extension'
        else:
            interval,path_reason=path_interval() if scale else (None,'No supported torso scale')
        out['metrics']['ball_path_selection']=dict(interval=interval,reason=path_reason)

    if action=='E4':
        release=events['release']
        why=context_reason()
        if not why and release['status']!='observed': why=release['reason']
        if why:
            unknown('apex_timing',why)
            unknown('elbow_raise',why)
            if checks.get('thigh_lowering',{}).get('status')=='unknown': unknown('thigh_lowering',why)
        else:
            left,right=release['interval']
            jump=out['metrics'].get('foot_events',{}).get('primary_jump')
            if not jump or not jump['start']<=left<=right<jump['end']:
                unknown('apex_timing','Measured departure must lie inside an independently supported body rise/fall flight; ball apex cannot substitute')
            else:
                apex=jump['hip_apex_frame']
                low=(left-apex)/fps-L['body_apex_uncertainty']
                high=(right-apex)/fps+L['body_apex_uncertainty']
                nearest=0. if low<=0<=high else min(abs(low),abs(high))
                farthest=max(abs(low),abs(high))
                tolerance=LAYUP_THRESHOLDS['apex_lag']['value']
                if nearest<=tolerance<farthest:
                    unknown('apex_timing','Departure/body-apex uncertainty straddles existing layup timing tolerance')
                else:
                    record('apex_timing',farthest if farthest<=tolerance else nearest,'apex_lag',
                           nearest>tolerance,right,'Measured ball departure versus supported layup body apex',
                           'E4b',thresholds=LAYUP_THRESHOLDS,release_interval=[left,right],
                           lag_interval_s=[float(low),float(high)],contact_verified=False)
            hand=extras.get('shooting_hand')
            sh,el=(5,7) if hand=='left' else (6,8)
            arm=p[left:right+1][:,[sh,el]]
            torso=p[left:right+1][:,[5,6,11,12]]
            if hand not in ('left','right'):
                unknown('elbow_raise','Declared shooting hand required; a unique wrist departure may belong to the guide hand')
            elif not np.isfinite(arm).all() or not np.isfinite(torso).all():
                unknown('elbow_raise','Shooting shoulder/elbow or torso occluded inside departure uncertainty interval')
            else:
                lengths=np.linalg.norm(torso[:,:2].mean(1)-torso[:,2:].mean(1),axis=1)
                if (lengths.min()<=0 or lengths.max()/lengths.min()>L['max_torso_ratio'] or
                        np.min(np.linalg.norm(arm[:,1]-arm[:,0],axis=1)/scale)<C['min_foot_length']):
                    unknown('elbow_raise','Changing torso scale or foreshortened upper arm at measured departure')
                else:
                    heights=(arm[:,1,1]-arm[:,0,1])/scale
                    tolerance=LAYUP_THRESHOLDS['elbow_height']['value']
                    if heights.min()<=tolerance<heights.max():
                        unknown('elbow_raise','Elbow height crosses tolerance within departure uncertainty interval')
                    else:
                        bad=bool(np.all(heights>tolerance))
                        record('elbow_raise',float(heights.min() if bad else heights.max()),'elbow_height',
                               bad,right,'Projected shooting elbow height throughout measured departure interval',
                               'E4b',thresholds=LAYUP_THRESHOLDS,release_interval=[left,right],
                               contact_verified=False,scope='Elbow height proxy only; finger release and force unobserved')
            if checks.get('thigh_lowering',{}).get('status')=='unknown':
                why='Declared shooting hand, resolved opposite support foot and measured departure inside flight required'
                if (hand in ('left','right') and jump and jump.get('foot_specific') and
                        jump.get('takeoff_foot')==('right' if hand=='left' else 'left') and
                        jump['start']<=left<=right<jump['end']):
                    a,b=jump['start'],jump['end']
                    h,k=(11,13) if hand=='left' else (12,14)
                    thigh=(p[a:b,k]-p[a:b,h])/scale
                    width=np.linalg.norm(p[a:b,6]-p[a:b,5],axis=1)/scale
                    torso=p[a:b,[5,6,11,12]]
                    lengths=np.linalg.norm(torso[:,:2].mean(1)-torso[:,2:].mean(1),axis=1)
                    if (not np.isfinite(thigh).all() or not np.isfinite(width).all() or
                            not np.isfinite(torso).all() or np.any(width>=C['profile_width']) or
                            lengths.min()<=0 or lengths.max()/lengths.min()>L['max_torso_ratio'] or
                            np.min(np.linalg.norm(thigh,axis=1))<C['min_foot_length']):
                        why='Swing thigh/torso occluded, foreshortened or non-profile during supported flight'
                    else:
                        y=thigh[:,1];peak=int(np.argmin(y))
                        onset=np.flatnonzero(y[peak:]-y[peak]>=C['thigh_lowering'])
                        why='No observed swing-thigh lowering onset during flight'
                        if len(onset):
                            frame=a+peak+int(onset[0])
                            low,high=(left-frame)/fps,(right-frame)/fps
                            near=0. if low<=0<=high else min(abs(low),abs(high))
                            far=max(abs(low),abs(high))
                            if near<=C['thigh_lag']<far:
                                why='Departure uncertainty straddles existing thigh/release coordination tolerance'
                            else:
                                record('thigh_lowering',far if far<=C['thigh_lag'] else near,'thigh_lag',
                                       near>C['thigh_lag'],frame,'Swing-thigh lowering versus measured ball departure interval',
                                       'E4b',thresholds=POSE_EVENT_THRESHOLDS,release_interval=[left,right],
                                       lag_interval_s=[float(low),float(high)],contact_verified=False)
                                why=''
                if why: unknown('thigh_lowering',why)

    # E3a only identifies LATE release. Never use abs(lag) for this error.
    if action=='E3':
        why=context_reason()
        release=events['release']
        jump=out['metrics'].get('foot_events',{}).get('primary_jump')
        if not why and release['status']!='observed': why=release['reason']
        if not why and (not jump or checks.get('jump_apex',{}).get('status')!='pass'):
            why='No independently supported flight/body apex from foot events; ball apex is not body apex'
        if why:
            unknown('apex_timing',why)
        else:
            left,right=release['interval']
            if not jump['start']<=left<=right<jump['end']:
                unknown('apex_timing','Ball-wrist departure interval lies outside supported shot flight')
            else:
                apex=jump['hip_apex_frame']
                lag_min=(left-apex)/fps-L['body_apex_uncertainty']
                lag_max=(right-apex)/fps+L['body_apex_uncertainty']
                if lag_min<=L['late_release']<lag_max:
                    unknown('apex_timing','Release/body-apex uncertainty straddles late-release tolerance')
                else:
                    record('apex_timing',lag_min,'late_release',lag_min>L['late_release'],right,
                           'Bóng rời tay muộn so với đỉnh nhảy (ước lượng bóng–cổ tay; E3a chỉ phạt muộn)',
                           'E3a',release_interval=[left,right],body_apex_frame=int(apex),
                           lag_interval_s=[float(lag_min),float(lag_max)],contact_verified=False)

    if action in PREPARATION:
        key='preparation_ball'
        interval=ctx.get('preparation_interval')
        why=context_reason() or supported_interval(interval,L['preparation_seconds'])
        # "Trước bụng/ngực" includes a fore-aft predicate; frontal image-y alone
        # cannot establish it. Require independently known profile direction.
        if not why and (ctx.get('view')!='profile' or ctx.get('forward_sign') not in (-1,1)):
            why='Preparation says IN FRONT of body: known profile view and forward_sign required'
        if not why:
            a,b=interval
            widths=np.linalg.norm(p[a:b,6]-p[a:b,5],axis=1)/scale
            if np.any(widths>L['profile_width']): why='Pose not sufficiently profile to measure front-of-body position'
        if why:
            unknown(key,why)
        else:
            shoulders=p[a:b,[5,6]].mean(1)
            height=float(np.median((xy[a:b,1]-shoulders[:,1])/scale))
            band=PREPARATION[action]
            front=float(np.min((xy[a:b,0]-shoulders[:,0])*ctx['forward_sign']/scale))
            low,high=L[band+'_low'],L[band+'_high']
            bad=height<low or height>high or front < -L['front_margin']
            # The reported threshold carries the full band and front tolerances.
            record(key,height,band+'_high',bad,a,
                   'Vị trí bóng chuẩn bị trước '+{'chest':'ngực','abdomen':'bụng trên','waist':'thắt lưng'}[band],
                   height_band=[low,high],height_low_threshold=THRESHOLDS[band+'_low'].copy(),
                   front_torso=front,front_threshold=THRESHOLDS['front_margin'].copy())

    if action=='E4':
        why=context_reason() or (path_reason if interval is None else '') or supported_interval(interval,L['path_seconds'])
        if why: unknown('ball_path',why)
        else:
            a,b=interval
            window=max(1,int(np.ceil(fps*L['preparation_seconds'])))
            waist=p[a:a+window,[11,12]].mean(1)
            shoulder=p[b-window:b,[5,6]].mean(1)
            start=float(np.median((xy[a:a+window,1]-waist[:,1])/scale))
            end=float(np.median((xy[b-window:b,1]-shoulder[:,1])/scale))
            rise=float((np.median(xy[a:a+window,1])-np.median(xy[b-window:b,1]))/scale)
            deviation=max(abs(start),abs(end))
            bad=deviation>L['path_endpoint_tolerance'] or rise<L['path_min_rise']
            record('ball_path',deviation,'path_endpoint_tolerance',bad,b-1,
                   'Bóng chưa đi từ thắt lưng lên vai trước ném (đường chiếu 2D, dòng 511)',
                   waist_offset=start,shoulder_offset=end,rise_torso=rise,
                   rise_threshold=THRESHOLDS['path_min_rise'].copy())

    if action in ('E1','E2','E3'):
        key='ball_ascent' if action=='E1' else 'ball_lift'
        if action=='E1': interval,path_reason=ctx.get('path_interval'),''
        why=context_reason() or (path_reason if interval is None else '') or supported_interval(interval,L['path_seconds'])
        if not why:
            a,b=interval
            window=max(1,int(np.ceil(fps*L['preparation_seconds'])))
            shoulder=p[a:b,[5,6]].mean(1)
            relative=(xy[a:b,1]-shoulder[:,1])/scale
            start=float(np.median(relative[:window]));end=float(np.median(relative[-window:]))
            rise=start-end
            if action=='E1':
                record(key,rise,'chest_shot_ascent',rise<L['chest_shot_ascent'],b-1,
                       'Bóng chưa được đưa từ dưới lên trên so với thân người (thành phần đường chiếu, dòng 435–436)',
                       scope='Vertical ascent only; not full arc/grip compliance')
            elif not np.isfinite(p[b-window:b,0]).all():
                why='Visible head/nose required for the head-height component of ball lift'
            else:
                band='chest' if action=='E2' else 'waist'
                head=float(np.median((xy[b-window:b,1]-p[b-window:b,0,1])/scale))
                bad=(not L[band+'_low']<=start<=L[band+'_high'] or
                     head>L['head_margin'] or rise<L['path_min_rise'])
                record(key,head,'head_margin',bad,b-1,
                       'Đường nâng bóng chưa từ '+('ngực' if action=='E2' else 'thắt lưng')+' lên vùng đầu bên tay ném (thành phần độ cao 2D)',
                       start_height=start,height_band=[L[band+'_low'],L[band+'_high']],rise_torso=rise,
                       start_thresholds=[THRESHOLDS[band+'_low'].copy(),THRESHOLDS[band+'_high'].copy()],
                       rise_threshold=THRESHOLDS['path_min_rise'].copy(),
                       scope='Height component only; lateral hand placement, 5cm distance and grip remain unknown')
        if why: unknown(key,why)

    # These existing predicates combine more than a ball centre can establish.
    if action in ('E2','E3'):
        unknown('ball_set','Ball track supplied; full criterion also needs grip, ball-hand support and forehead distance calibration; partial positions are not full compliance')
        unknown('ball_release','Ball-wrist departure may be measured; spin, secure hold and finger contact are still unmeasured')
        reasons=dict(
            stance='Basket-facing stance needs independently known basket/court bearing; a rim box alone does not calibrate depth',
            weight_transfer='Actual front-foot loading/weight transfer cannot be established from ball centres and 2D joints',
            gaze='Eye gaze needs eye/face orientation and target bearing; COCO-17 nose position is insufficient',
            wrist_flexion_ball='COCO-17 lacks palm/finger orientation, wrist flexion, finger roll and spin',
            guide_hand='Guide-hand proximity/departure is not physical ball contact or its timing against shooting extension',
            kinetic_chain='E3 simultaneous push/arm force cannot be established from ball centres and projected joint timing',
            foot_push='Ground reaction force is unobserved; foot departure is not a force measurement',
            drift='Court-relative jump drift needs calibrated court/body bearing; allowed backward fadeaway must not be penalised',
            preparation_speed='Quick preparation has no textbook numeric cutoff and needs an independently established preparation onset',
            balance='Physical aerial balance/weight distribution cannot be established from a ball centre and uncalibrated 2D pose')
        for key,reason in reasons.items():
            if checks.get(key,{}).get('status')=='unknown' and tiers.get(key) in ('B','R','H'):
                unknown(key,reason)
    if action=='E1':
        unknown('ball_path','Ball track supplied; full chest hold + small preparatory arc requires labelled preparation/path and view; no wrist substitution')
    if action in ('C2','C8'):
        unknown('bounce_location','Need verified ball-floor contact, calibrated court distances, receiver/passer and defender context; C2 line 245 also allows bounce beside a distant defender')
        bounce=ctx.get('bounce') or {}
        # A reversal of image-y is NOT floor contact. These positions must be
        # independently verified floor-plane measurements in one court system.
        # No homography is ever applied to an airborne ball centre here.
        why=context_reason()
        t=bounce.get('frame')
        if not why and (not isinstance(t,int) or isinstance(t,bool) or not 0<=t<n or not valid[t]):
            why='Bounce requires a detected ball at an independently verified contact frame'
        if not why and bounce.get('floor_contact_verified') is not True:
            why='Ball-floor contact unverified; trajectory minimum alone cannot establish contact'
        points=[]
        for name in ('ball_court_xy','passer_court_xy','receiver_court_xy'):
            point=np.asarray(bounce.get(name,[]),float)
            if point.shape!=(2,) or not np.isfinite(point).all():
                why=why or 'Need independently calibrated ball contact, passer and receiver floor positions'
            points.append(point)
        if not why and action=='C2' and not isinstance(bounce.get('defender_far'),bool):
            why='C2 needs defender context: distant defender permits a different bounce point (line 245)'
        if not why:
            hit,passer,receiver=points
            delta=receiver-passer;distance=float(np.linalg.norm(delta))
            if distance<=0:why='Passer/receiver court distance is zero'
        if not why:
            if action=='C2' and bounce['defender_far']:
                foot=np.asarray(bounce.get('defender_foot_court_xy',[]),float)
                if foot.shape!=(2,) or not np.isfinite(foot).all():
                    why='Distant-defender exception needs independently measured defender foot position'
                else:
                    offset=float(np.linalg.norm(hit-foot)/distance)
                    record('bounce_location',offset,'defender_bounce_radius',offset>L['defender_bounce_radius'],t,
                           'Điểm bật đất chưa ở cạnh chân người phòng thủ ở xa (ngoại lệ dòng 245)',
                           branch='distant defender; 2/3 rule not applied',contact_verified=True)
            else:
                ratio=float(np.dot(hit-passer,delta)/(distance*distance))
                off_axis=float(np.linalg.norm(hit-(passer+ratio*delta))/distance)
                if off_axis>L['court_collinearity']:
                    why='Court bounce lies off passer-receiver line; simple distance fraction is unreliable'
                else:
                    target=THRESHOLDS['c2_bounce_fraction' if action=='C2' else 'c8_bounce_fraction'].copy()
                    error=abs(ratio-target['value'])
                    record('bounce_location',error,'bounce_fraction_tolerance',error>L['bounce_fraction_tolerance'],t,
                           'Điểm bật đất chưa gần 2/3 từ người chuyền (1/3 từ người nhận)',
                           measured_fraction=ratio,target=target,contact_verified=True,
                           branch='ordinary pass; C2 defender exception excluded by supplied context')
        if why:unknown('bounce_location',why)
    if action=='D1':
        unknown('ball_position','2D centre cannot distinguish in-front-of-body depth from lateral ball without court/body bearing. Line 377 allows forward AND beside-foot bounce; line 389 rejects central in-front handling')
        out['metrics'].pop('ball_height_above_hip_torso',None)
        out['metrics']['ball_cycles']=dict(cycles=[],scope='No complete measured image-y cycle; floor contact remains unverified',textbook_lines=[376,377,389])
        if scale and valid.any():
            ids=np.flatnonzero(valid&np.isfinite(p[:,[11,12]]).all(axis=(1,2)))
            if len(ids):
                hip=p[:,[11,12]].mean(1)
                out['metrics']['ball_height_above_hip_torso']=dict(
                    min=float(np.min((hip[ids,1]-xy[ids,1])/scale)),
                    max=float(np.max((hip[ids,1]-xy[ids,1])/scale)),
                    scope='Detected positions only; not cycle apex/bounce height. Low/high variants and full cycles unsegmented',
                    textbook_lines=[376,377])
            cycles=[]
            # Image-y extrema are kinematic cycles, never confirmed floor
            # contacts. No interpolated sample or ID reset may complete one.
            for a,b in runs(valid & np.isfinite(p[:,[11,12,13,14]]).all(axis=(1,2))):
                distance=max(1,int(np.ceil(fps*EVENT_LIMIT['apex_window'])))
                troughs,_=find_peaks(xy[a:b,1],prominence=scale*EVENT_LIMIT['apex_prominence'],distance=distance)
                for t1,t2 in zip(troughs[:-1]+a,troughs[1:]+a):
                    seg=ball.get('meta',{}).get('segments')
                    if seg is not None and len(set(seg[t1:t2+1]))!=1: continue
                    apex=t1+int(np.argmin(xy[t1:t2+1,1]))
                    if min(apex-t1,t2-apex)<distance: continue
                    if min(xy[t1,1]-xy[apex,1],xy[t2,1]-xy[apex,1])<scale*EVENT_LIMIT['apex_prominence']: continue
                    cycles.append(dict(interval=[int(t1),int(t2)+1],apex_frame=int(apex),
                        above_hip_torso=float((p[apex,[11,12],1].mean()-xy[apex,1])/scale),
                        above_knee_torso=float((p[apex,[13,14],1].mean()-xy[apex,1])/scale)))
            out['metrics']['ball_cycles']=dict(cycles=cycles,
                scope='Observed image-y cycles only; camera, actor identity, low/high intent and physical floor contact are unverified',
                textbook_lines=[376,377,389])
    return core,tiers
