"""Ball/wrist events, with explicit missing-data and projection limits.

Clean-room ideas: wrist proximity (chonyy), local trajectory regression
(avishah3). No code/weights from external repos. Held = proximity, NOT physical
contact. Release is a bounded ball-wrist departure estimate, not finger release.
"""
from pathlib import Path
import numpy as np
import yaml

from src.ball_track import runs, subject_geometry, detected_evidence

THRESHOLDS=yaml.safe_load((Path(__file__).parent/'rules/shot_events_thresholds.yaml').read_text(encoding='utf-8'))
L={k:v['value'] for k,v in THRESHOLDS.items()}


def unknown(reason):
    return dict(status='unknown',frame=None,reason=reason)


def _observed(frame,confidence,**kwargs):
    return dict(status='observed',frame=int(frame),confidence=float(confidence),**kwargs)


def detect_shot_events(ball,subject_kp17,fps,hoop_box=None,*,shooting_hand=None,kind='shot'):
    """Return held_intervals, releases, release, apex, hoop_crossing/outcome.

    `release` always means detected ball departure. `release_estimate` prefers
    that observation, otherwise offers a clearly marked pose-only proxy for
    shots with supplied joint confidences. A proxy never unlocks ball-only
    technique checks, ball flight, rim outcomes or true finger-release claims.

    Track arrays must align exactly. Interpolated/lost positions never establish
    a release or apex. Held intervals are half-open [start,end), per wrist.
    kind='shot' requires upward flight; kind='departure' allows passes/dribbles.
    A single event is selected only if unique (or given shooting_hand). Hoop box
    MUST describe the rim opening, not a backboard/net detector's entire box.
    All times are original frame indices. Image y points down, upright camera.
    """
    if not np.isfinite(fps) or fps<=0: raise ValueError('fps must be finite and positive')
    if shooting_hand not in (None,'left','right'): raise ValueError('shooting_hand must be left/right')
    if kind not in ('shot','departure'): raise ValueError('kind must be shot/departure')
    xy=np.asarray(ball['xy'],float)
    status=np.asarray(ball['status'])
    confidence=np.asarray(ball['conf'],float)
    if xy.ndim!=2 or xy.shape[1:]!=(2,) or status.shape!=(len(xy),) or confidence.shape!=(len(xy),):
        raise ValueError('Ball track must be xy [T,2], status/conf [T]')
    if not set(status)<= {'detected','interpolated','lost'}: raise ValueError('Invalid track status')
    n=len(xy)
    p,_,scale=subject_geometry(subject_kp17,n)
    observed=detected_evidence(ball)&np.isfinite(xy).all(1)&np.isfinite(confidence)&(confidence>=L['event_conf'])
    segments=ball.get('meta',{}).get('segments')
    if segments is not None:
        segments=np.asarray(segments)
        if segments.shape!=(n,): raise ValueError('Track segment IDs must align')
    reason='No contiguous detected ball/wrist support for a unique sustained departure'
    out=dict(held_intervals=[],releases=[],release=unknown(reason),apex=unknown('Release/flight not supported'),
             hoop_crossing=unknown('No rim-opening box supplied'),outcome=unknown('No rim-opening box supplied'),
             entry_angle=unknown('No rim-opening box supplied'),
             physical_make=unknown('2D ball centres cannot prove passage through a 3D rim'),
             meta=dict(thresholds=THRESHOLDS,detected_fraction=float(observed.mean()) if n else 0.,
                       torso_px=scale,contact_verified=False,kind=kind))
    def finish():
        if out['release']['status']=='observed':
            out['release_estimate']=dict(out['release'],is_proxy=False,method='ball_wrist_departure')
        elif kind=='shot' and isinstance(subject_kp17,dict) and subject_kp17.get('conf17',subject_kp17.get('conf')) is not None:
            from src.events import release_proxy
            raw=subject_kp17.get('kp17',subject_kp17.get('kp2d'))
            cf=subject_kp17.get('conf17',subject_kp17.get('conf'))
            proxy=release_proxy(raw,cf,fps,shooting_hand=shooting_hand)
            out['release_estimate']=dict(proxy,status='proxy' if proxy['frame'] is not None else 'unknown')
        else:
            out['release_estimate']=dict(unknown('Pose fallback needs a shot and supplied joint confidences'),is_proxy=True)
        return out
    if p is None or scale is None or not n:
        out['release']=unknown('No supported subject torso/wrists or empty clip')
        return finish()
    if not observed.any():
        out['release']=unknown('No measured ball above event confidence; bridged/lost frames cannot establish presence')
        return finish()
    hold_count=max(1,int(np.ceil(fps*L['held_seconds'])))
    sustain=max(1,int(np.ceil(fps*L['release_window'])))
    transition=max(1,int(np.ceil(fps*L['transition_window'])))
    for hand,j in [('left',9),('right',10)]:
        valid=observed&np.isfinite(p[:,j]).all(1)
        distance=np.linalg.norm(xy-p[:,j],axis=1)/scale
        held=valid&(distance<=L['held_distance'])
        for a,b in runs(held):
            if b-a<hold_count: continue
            out['held_intervals'].append(dict(start=int(a),end=int(b),hand=hand,
                         confidence=float(confidence[a:b].min()),contact_verified=False))
            # Search a strictly observed transition. At most one departure per
            # held interval; no bridging an occlusion or a track-ID reset.
            for t in range(b,min(n-sustain,b+transition)):
                end=t+sustain+1
                if not valid[b-1:end].all(): break
                if segments is not None and len(set(segments[b-1:end]))!=1: break
                d=distance[b-1:end]
                if distance[t]<L['release_distance']: continue
                if (np.diff(d)<-L['distance_jitter']).any(): continue
                if distance[end-1]-distance[t]<L['release_growth']: continue
                if kind=='shot' and xy[t,1]-xy[end-1,1]<scale*L['shot_ascent']: continue
                if shooting_hand is None or shooting_hand==hand:
                    out['releases'].append(_observed(t,confidence[b-1:end].min(),hand=hand,
                        interval=[int(b-1),int(t)],support=[int(b-1),int(end)],
                        contact_verified=False,reason='Sustained detected ball departure from the same wrist'))
                break
    if len(out['releases'])!=1:
        if out['releases']:
            out['release']=unknown('Multiple wrist departures/hands; supply shooting hand or a single-shot segment')
        elif not out['held_intervals']:
            out['release']=unknown('No sustained detected ball proximity to a visible wrist; holding/contact not established')
        else:
            out['release']=unknown('Held proximity observed, but departure lacks contiguous same-track detections, sustained distance growth or shot ascent')
        if hoop_box is not None:
            out['hoop_crossing']=unknown('Unique release missing; cannot assign a rim crossing to this shot')
            out['entry_angle']=unknown('Unique release missing')
            out['outcome']=unknown('Unique release missing')
        return finish()
    release=out['release']=out['releases'][0]
    start=release['frame']
    stop=start
    while stop<n and observed[stop] and (segments is None or segments[stop]==segments[start]): stop+=1
    window=max(1,int(np.ceil(fps*L['apex_window'])))
    if stop-start>=2*window+1:
        apex=start+int(np.argmin(xy[start:stop,1]))
        if (apex-start>=window and stop-apex>window and
                np.max(xy[start:apex-window+1,1])-xy[apex,1]>=scale*L['apex_prominence'] and
                np.max(xy[apex+window:stop,1])-xy[apex,1]>=scale*L['apex_prominence']):
            out['apex']=_observed(apex,confidence[apex-window:apex+window+1].min(),
                                 reason='Interior image-y minimum with observed ascent and descent; ball apex, not body apex')
        else:
            out['apex']=unknown('Ball minimum lacks observed ascent/descent prominence on both sides')
    else:
        out['apex']=unknown('Contiguous detected flight too short; no interpolation used to invent apex')
    if hoop_box is None: return finish()
    hoop=np.asarray(hoop_box,float)
    if hoop.shape==(4,): hoop=np.broadcast_to(hoop,(n,4))
    if hoop.shape!=(n,4): raise ValueError('hoop_box must be [4] or [T,4] rim-opening xyxy')
    out['hoop_crossing']=unknown('No fully observed descending crossing of supplied rim height')
    out['entry_angle']=unknown('Supported local rim-crossing fit absent')
    out['outcome']=unknown('Supported rim crossing absent')
    fit_half=max(1,int(np.ceil(fps*L['rim_fit_seconds'])))
    # Parameterise both x and y by time, so vertical trajectories are well posed.
    for t in range(start+1,stop):
        rim=hoop[t]
        if not np.isfinite(rim).all() or np.any(rim[2:]<=rim[:2]): continue
        y=(rim[1]+rim[3])/2
        if not (xy[t-1,1]<y<=xy[t,1]): continue
        a,b=t-fit_half,t+fit_half+1
        if a<start or b>stop or not observed[a:b].all(): continue
        if not np.isfinite(hoop[a:b]).all() or not np.allclose(hoop[a:b],rim):
            out['hoop_crossing']=unknown('Moving/unstable hoop coordinates; camera motion not compensated')
            continue
        times=(np.arange(a,b)-t)/fps
        coef=np.polyfit(times,xy[a:b],1)
        vx,vy=coef[0]
        fitted=times[:,None]*coef[0]+coef[1]
        width=rim[2]-rim[0]
        residual=float(np.max(np.linalg.norm(fitted-xy[a:b],axis=1))/width)
        if vy<=0 or residual>L['rim_residual']:
            out['hoop_crossing']=unknown('Local trajectory is non-descending/nonlinear or fit residual too large')
            continue
        dt=(y-coef[1,1])/vy
        if not times[0]<=dt<=times[-1]: continue
        x=float(coef[1,0]+vx*dt)
        out['hoop_crossing']=_observed(t,confidence[a:b].min(),x=x,y=float(y),fit_residual_rim=residual,
                                       reason='Local x(t),y(t) regression bracketed by detected descending points')
        out['entry_angle']=dict(status='proxy',frame=int(t),value=float(np.degrees(np.arctan2(vy,abs(vx)))),
                                unit='degrees in image plane',reason='Not a calibrated 3D entry angle')
        margin=width*L['rim_edge_margin']
        if min(abs(x-rim[0]),abs(x-rim[2]))<=margin:
            out['outcome']=unknown('Projected centre too close to rim edge; ball radius/depth unobserved')
        else:
            out['outcome']=dict(status='proxy',frame=int(t),value='MAKE' if rim[0]<x<rim[2] else 'MISS',
                                reason='Projected centre crossing only; physical make remains unknown')
        break
    return finish()


shot_events=detect_shot_events
