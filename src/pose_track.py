"""Conservative single-subject Halpe26 extraction. No technique verdicts here.

CONFIG_YAML is embedded because this task owns no separate YAML path. All
decision thresholds are heuristic; coordinates remain full-frame pixels.
"""
from pathlib import Path
import os
import time

import cv2
import numpy as np
import yaml
from scipy.signal import savgol_filter
from scipy.optimize import linear_sum_assignment


CONFIG_YAML = """
confidence: {value: 0.3, unit: score, source: heuristic - needs calibration}
small_torso: {value: 80, unit: px, source: heuristic - needs calibration}
target_torso: {value: 150, unit: px, source: heuristic - needs calibration}
max_width: {value: 1920, unit: px, source: heuristic - needs calibration}
max_jump: {value: 1.5, unit: torso lengths per observation, source: heuristic - needs calibration}
keypoint_gate: {value: 1.5, unit: torso lengths, source: heuristic - needs calibration}
ambiguity_margin: {value: 0.15, unit: matching cost, source: heuristic - needs calibration}
interpolate_seconds: {value: 0.1, unit: seconds, source: heuristic - needs calibration}
roi_padding: {value: 1.4, unit: bbox side multiplier, source: heuristic - needs calibration}
max_upscale: {value: 6, unit: scale factor, source: heuristic - needs calibration}
smooth_window: {value: 5, unit: frames, source: heuristic - needs calibration}
smooth_order: {value: 2, unit: polynomial degree, source: heuristic - needs calibration}
minimum_bbox_points: {value: 6, unit: keypoints, source: heuristic - needs calibration}
position_weight: {value: 1.0, unit: matching cost weight, source: heuristic - needs calibration}
shape_weight: {value: 1.0, unit: matching cost weight, source: heuristic - needs calibration}
iou_weight: {value: 0.25, unit: matching cost weight, source: heuristic - needs calibration}
fallback_fps: {value: 30, unit: frames per second, source: heuristic - needs calibration}
inference_threads: {value: 2, unit: CPU threads per model, source: heuristic - needs calibration}
track_gap_seconds: {value: 2, unit: seconds, source: heuristic - needs calibration}
motion_lag_seconds: {value: 0.2, unit: seconds, source: heuristic - needs calibration}
motion_noise_floor: {value: 0.15, unit: torso lengths per second, source: heuristic - needs calibration}
static_excursion: {value: 0.15, unit: torso lengths, source: heuristic - needs calibration}
motion_cap: {value: 10, unit: torso lengths per second, source: heuristic - needs calibration}
partial_torso_ratio: {value: 0.35, unit: bbox height fraction, source: heuristic - needs calibration}
framing_min_fraction: {value: 0.8, unit: fraction of clip frames, source: heuristic - needs calibration}
selection_margin: {value: 0.25, unit: relative score margin, source: heuristic - needs calibration}
minimum_track_seconds: {value: 0.5, unit: seconds, source: heuristic - needs calibration}
excursion_percentile_low: {value: 10, unit: percentile, source: heuristic - needs calibration}
excursion_percentile_high: {value: 90, unit: percentile, source: heuristic - needs calibration}
tap_window_seconds: {value: 1.0, unit: seconds after first detection a tapped person may first appear, source: heuristic - needs calibration}
"""
SETTINGS = yaml.safe_load(CONFIG_YAML)
C = {k: v['value'] for k, v in SETTINGS.items()}
TORSO = [5, 6, 11, 12]


def _fp16_model(path):
    """float16 copy of an ONNX model (needs onnx + onnxconverter-common).

    Cached in POSE_FP16_CACHE (default ~/.cache/nits/fp16): the weights directory may be
    read-only (Docker volume). Written to a temp file then renamed, so an interrupted
    conversion never leaves a truncated file that later runs would trust.
    """
    cache = Path(os.environ.get('POSE_FP16_CACHE') or Path.home() / '.cache/nits/fp16')
    out = cache / Path(path).name
    if not out.is_file():
        import onnx
        from onnxconverter_common import float16
        cache.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix('.tmp')
        onnx.save(float16.convert_float_to_float16(onnx.load(str(path)), keep_io_types=True), str(tmp))
        os.replace(tmp, out)
    return out


def local_body():
    """Explicit local files only: missing weights fail before rtmlib is imported."""
    # POSE_WEIGHTS_DIR / POSE_DEVICE=cuda let a GPU host (Colab) reuse this module; defaults unchanged.
    cache = Path(os.environ.get('POSE_WEIGHTS_DIR') or Path.home() / '.cache/rtmlib/hub/checkpoints')
    # POSE_MODE=performance (RTMPose-x 384x288 + YOLOX-x) is for heavy GPU/CPU hosts such as Colab; default stays balanced.
    mode = os.environ.get('POSE_MODE', 'balanced')
    if mode == 'performance':
        det = cache / 'yolox_x_8xb8-300e_humanart-a39d44ed.onnx'
        pose = cache / 'rtmpose-x_simcc-body7_pt-body7-halpe26_700e-384x288-7fb6e239_20230606.onnx'
    elif mode == 'balanced':
        det = cache / 'yolox_m_8xb8-300e_humanart-c2c7a14a.onnx'
        pose = cache / 'rtmpose-m_simcc-body7_pt-body7-halpe26_700e-256x192-4d3e73dd_20230605.onnx'
    else:
        raise ValueError('POSE_MODE must be balanced or performance')
    for path in (det, pose):
        if not path.is_file():
            raise FileNotFoundError(f'Local weights required (downloads disabled): {path}')
    from rtmlib import BodyWithFeet
    # Optional GPU speed-ups, both OFF by default (behaviour unchanged unless validated):
    #   POSE_FP16=1          float16 weights (CUDA only; ~1.3-2x faster, drift measured on Colab)
    #   POSE_DET_INTERVAL=N  run the person detector every N frames, propagate boxes in between
    fp16 = os.environ.get('POSE_FP16') == '1' and os.environ.get('POSE_DEVICE') == 'cuda'  # fp16 only pays off on GPU
    interval = max(1, int(os.environ.get('POSE_DET_INTERVAL', '1')))

    class DetectedBody(BodyWithFeet):
        _boxes = None
        _count = 0

        def __call__(self, image):
            boxes = self.det_model(image)
            # RTMPose otherwise fabricates a full-image ROI on zero detections.
            if not len(boxes):
                return np.empty((0, 26, 2)), np.empty((0, 26))
            return self.pose_model(image, bboxes=boxes)

        def reset(self):
            self._boxes, self._count = None, 0

        def sparse(self, image):
            """Sequential-video variant of __call__: detector every `interval` frames.

            Between detections the previous keypoint extent (+margin) is the ROI.
            Any propagated person with too few confident joints forces a fresh
            detection on the same frame. A NEW person entering mid-interval is only seen at the
            next detection frame, so this mode is meant for single-subject clips.
            """
            reuse = interval > 1 and self._boxes is not None and self._count % interval != 0
            self._count += 1
            if reuse:
                kp, sc = self.pose_model(image, bboxes=self._boxes)
                good = ((np.asarray(sc) >= C['confidence']).sum(1) >= C['minimum_bbox_points']).all()
                if not good:
                    reuse = False
            if not reuse:
                kp, sc = self(image)
            self._boxes = self._next_boxes(kp, sc, image.shape)
            return kp, sc

        def _next_boxes(self, kp, sc, shape):
            if not len(kp):
                return None
            h, w = shape[:2]
            out = []
            for p, q in zip(np.asarray(kp, float), np.asarray(sc, float)):
                ok = np.isfinite(p).all(1) & (q >= C['confidence'])
                if ok.sum() < C['minimum_bbox_points']:
                    return None
                lo, hi = p[ok].min(0), p[ok].max(0)
                pad = (hi - lo) * 0.12
                out.append(np.r_[np.maximum(lo - pad, 0), np.minimum(hi + pad, [w, h])])
            return np.asarray(out)

    body = DetectedBody(det=str(det), pose=str(pose), mode=mode,
                        pose_input_size=(288, 384) if mode == 'performance' else (192, 256),
                        backend='onnxruntime', device='cpu', to_openpose=False)
    providers = (['CUDAExecutionProvider', 'CPUExecutionProvider']
                 if os.environ.get('POSE_DEVICE') == 'cuda' else ['CPUExecutionProvider'])
    # rtmlib exposes no SessionOptions. Replace its default sessions locally to
    # avoid two large spinning thread pools competing on this CPU.
    import onnxruntime as ort
    options = ort.SessionOptions()
    options.intra_op_num_threads = C['inference_threads']
    options.inter_op_num_threads = 1
    for model, path in ((body.det_model, det), (body.pose_model, pose)):
        del model.session
        model.session = ort.InferenceSession(str(_fp16_model(path) if fp16 else path),
                                             sess_options=options, providers=providers)
    if os.environ.get('POSE_DEVICE') == 'cuda':
        for model in (body.det_model, body.pose_model):
            if 'CUDAExecutionProvider' not in model.session.get_providers():
                raise RuntimeError('POSE_DEVICE=cuda but CUDAExecutionProvider is not active '
                                   f'(providers: {model.session.get_providers()})')
    return body


_BODY_CACHE = {}


def cached_body():
    """One loaded model set per process and configuration (a server must not reload ~0.5 GB per job)."""
    key = tuple(os.environ.get(k) for k in ('POSE_MODE', 'POSE_DEVICE', 'POSE_FP16', 'POSE_DET_INTERVAL',
                                            'POSE_WEIGHTS_DIR', 'POSE_FP16_CACHE'))
    if key not in _BODY_CACHE:
        _BODY_CACHE.clear()                     # keep only the current configuration in memory
        _BODY_CACHE[key] = local_body()
    return _BODY_CACHE[key]


def torso_size(k):
    return np.linalg.norm(k[..., [5, 6], :].mean(-2) -
                          k[..., [11, 12], :].mean(-2), axis=-1)


def _candidates(k, s, boxes=None):
    k, s = np.asarray(k, float), np.asarray(s, float)
    if not k.size:
        return []
    if k.ndim != 3 or k.shape[1:] != (26, 2) or s.shape != k.shape[:2]:
        raise ValueError('body must return Halpe26 [N,26,2], [N,26]')
    out = []
    for index, (p, q) in enumerate(zip(k, s)):
        good = np.isfinite(p).all(1) & np.isfinite(q) & (q >= C['confidence'])
        if good.sum() < C['minimum_bbox_points']:
            continue
        p, q = p.copy(), np.where(good, q, 0)
        p[~good] = np.nan
        box = np.r_[p[good].min(0), p[good].max(0)]
        if boxes is not None and np.isfinite(boxes[index]).all() and np.all(boxes[index, 2:] > boxes[index, :2]):
            box = np.asarray(boxes[index], float)
        measured = bool(good[TORSO].all())
        size = float(torso_size(p)) if measured else float((box[3]-box[1])*C['partial_torso_ratio'])
        if not np.isfinite(size) or size <= 0:
            continue
        # A bbox anchor is available even when the head/shoulders are cropped.
        center = (box[:2]+box[2:])/2
        out.append(dict(k=p, s=q, box=box, center=center, size=size,
                        torso_measured=measured, detection_index=index))
    return out


def _iou(a, b):
    overlap = np.maximum(0, np.minimum(a[2:], b[2:]) - np.maximum(a[:2], b[:2]))
    inter = np.prod(overlap)
    union = np.prod(a[2:] - a[:2]) + np.prod(b[2:] - b[:2]) - inter
    return inter / union if union > 0 else 0.0


def _match(candidates, last, prediction):
    """Greedy one-track association; indistinguishable candidates are unknown."""
    costs = []
    shift = prediction - last['center']
    predicted_box = last['box'] + np.tile(shift, 2)
    for c in candidates:
        distance = np.linalg.norm(c['center'] - prediction) / last['size']
        common = np.isfinite(c['k'][:17]).all(1) & np.isfinite(last['k'][:17]).all(1)
        shape = np.median(np.linalg.norm(
            c['k'][:17][common] - (last['k'][:17][common] + shift), axis=1)) / last['size']
        if distance > C['max_jump'] or shape > C['keypoint_gate']:
            continue
        cost = (C['position_weight'] * distance + C['shape_weight'] * shape +
                C['iou_weight'] * (1 - _iou(c['box'], predicted_box)))
        costs.append((cost, c))
    costs.sort(key=lambda x: x[0])
    if not costs:
        return None, 'gate'
    if len(costs) > 1 and costs[1][0] - costs[0][0] < C['ambiguity_margin']:
        return None, 'ambiguous'
    return costs[0][1], None


def _smooth(a):
    """Smooth each finite run; never propagate values across a long gap."""
    out = a.copy()
    flat = out.reshape(len(a), -1) if len(a) else out
    if not len(a):
        return out
    for col in flat.T:
        valid = np.isfinite(col)
        edges = np.diff(np.r_[False, valid, False].astype(int))
        for lo, hi in zip(np.where(edges == 1)[0], np.where(edges == -1)[0]):
            window = min(C['smooth_window'], (hi-lo) if (hi-lo) % 2 else (hi-lo-1))
            if window > C['smooth_order']:
                col[lo:hi] = savgol_filter(col[lo:hi], window, C['smooth_order'])
    return out


def _mask_bounds(k, s, width, height):
    """A confident model prediction outside the image is still unobservable."""
    visible = (np.isfinite(k).all(-1) & (k[..., 0] >= 0) &
               (k[..., 0] < width) & (k[..., 1] >= 0) & (k[..., 1] < height))
    k[~visible] = np.nan
    s[~visible] = 0


def _interpolate(k, boxes, limit):
    observed = np.isfinite(k[:, TORSO]).all(axis=(1, 2))
    filled = np.zeros(len(k), bool)
    ids = np.flatnonzero(observed)
    for left, right in zip(ids[:-1], ids[1:]):
        gap = right-left-1
        if not 0 < gap <= limit:
            continue
        # Endpoint agreement is essential: do not fill a reacquisition jump.
        if np.linalg.norm(k[right, TORSO].mean(0)-k[left, TORSO].mean(0)) / torso_size(k[left]) > C['max_jump']:
            continue
        for i in range(left+1, right):
            alpha = (i-left)/(right-left)
            k[i] = (1-alpha)*k[left] + alpha*k[right]
            boxes[i] = (1-alpha)*boxes[left] + alpha*boxes[right]
            filled[i] = True
    return filled


def _crop(frame, box, torso):
    """Padded square ROI, including image-edge padding; exact inverse mapping."""
    center = (box[:2]+box[2:])/2
    side = max(1, int(np.ceil(max(box[2:]-box[:2])*C['roi_padding'])))
    origin = np.floor(center-side/2).astype(int)
    crop = np.zeros((side, side, 3), frame.dtype)
    h, w = frame.shape[:2]
    lo, hi = np.maximum(origin, 0), np.minimum(origin+side, [w, h])
    if np.any(hi <= lo):
        return None
    offset = lo-origin
    crop[offset[1]:offset[1]+hi[1]-lo[1], offset[0]:offset[0]+hi[0]-lo[0]] = frame[lo[1]:hi[1], lo[0]:hi[0]]
    target = max(side, round(side*min(C['max_upscale'], C['target_torso']/torso)))
    return cv2.resize(crop, (target, target), interpolation=cv2.INTER_CUBIC), origin, target/side


def build_tracks(frame, kp, sc, box, fps, width, height, *, diagnostics=None):
    """First pass: globally assign each frame to all active geometric tracks.

    No appearance identity guarantee. Near ties abstain; tracklets survive
    bounded losses, including exits/re-entry near the last location.
    """
    tracks = []
    frame = np.asarray(frame, int)
    order = np.argsort(frame, kind='stable')
    times, starts = np.unique(frame[order], return_index=True)
    for t, indices in zip(times, np.split(order, starts[1:])):
        k, s = np.array(kp[indices], float), np.array(sc[indices], float)
        _mask_bounds(k, s, width, height)
        candidates = _candidates(k, s, np.asarray(box)[indices])
        active = [tr for tr in tracks if t-tr['frames'][-1] <= C['track_gap_seconds']*fps]
        cost = np.full((len(active), len(candidates)), np.inf)
        for row, tr in enumerate(active):
            last = tr['observations'][-1]
            dt = t-tr['frames'][-1]
            shift = tr['velocity']*dt
            for col, c in enumerate(candidates):
                # Use prediction, or the previous position after a genuine loss.
                shifts = [shift] if dt == 1 else [shift, np.zeros(2)]
                for delta in shifts:
                    distance = np.linalg.norm(c['center']-last['center']-delta)/last['size']
                    common = np.isfinite(c['k'][:17]).all(1) & np.isfinite(last['k'][:17]).all(1)
                    if not common.any():
                        continue
                    shape = np.median(np.linalg.norm(c['k'][:17][common]-last['k'][:17][common]-delta, axis=1))/last['size']
                    if distance <= C['max_jump'] and shape <= C['keypoint_gate']:
                        value = (C['position_weight']*distance + C['shape_weight']*shape +
                                 C['iou_weight']*(1-_iou(c['box'], last['box']+np.tile(delta, 2))))
                        cost[row, col] = min(cost[row, col], value)
        # Do not turn an uncertain crossing into a confident identity switch.
        blocked = set()
        for row in cost:
            finite = np.sort(row[np.isfinite(row)])
            if len(finite) > 1 and finite[1]-finite[0] < C['ambiguity_margin']:
                blocked.update(np.flatnonzero(row <= finite[0]+C['ambiguity_margin']))
        for col in range(cost.shape[1]):
            finite = np.sort(cost[:, col][np.isfinite(cost[:, col])])
            if len(finite) > 1 and finite[1]-finite[0] < C['ambiguity_margin']:
                blocked.add(col)
        if blocked:
            cost[:, list(blocked)] = np.inf
            if diagnostics is not None:
                diagnostics['ambiguous_frames'] += 1
        elif active and candidates and not np.isfinite(cost).any() and diagnostics is not None:
            diagnostics['rejected_jump_frames'] += 1
        matched = set()
        if cost.size:
            # Finite sentinel is solely a Hungarian API requirement, not a gate.
            finite = cost[np.isfinite(cost)]
            sentinel = (finite.max()+1)*(cost.shape[0]+cost.shape[1]+1) if finite.size else 1
            rows, cols = linear_sum_assignment(np.where(np.isfinite(cost), cost, sentinel))
            for row, col in zip(rows, cols):
                if not np.isfinite(cost[row, col]):
                    continue
                tr, c = active[row], candidates[col]
                tr['velocity'] = (c['center']-tr['observations'][-1]['center'])/(t-tr['frames'][-1])
                tr['frames'].append(int(t)); tr['observations'].append(c)
                matched.add(col)
        for col, c in enumerate(candidates):
            if col not in matched and col not in blocked:
                tracks.append(dict(id=len(tracks), frames=[int(t)], observations=[c], velocity=np.zeros(2)))
    return tracks


def _track_metrics(track, fps, width, height):
    observations = track['observations']
    frames = np.array(track['frames'])
    dense = np.full((frames[-1]-frames[0]+1,26,2), np.nan)
    dense[frames-frames[0]] = np.stack([c['k'] for c in observations])
    k = _smooth(dense)[frames-frames[0]]
    sizes = np.array([c['size'] for c in observations])
    # Compare a temporal baseline rather than amplifying framewise detector jitter.
    lag = max(1, round(C['motion_lag_seconds']*fps))
    speeds, excursions = [], []
    for i in range(len(k)):
        j = np.searchsorted(frames, frames[i]+lag)
        if j >= len(k) or frames[j]-frames[i] > C['track_gap_seconds']*fps:
            continue
        common = np.isfinite(k[i, :17]).all(1) & np.isfinite(k[j, :17]).all(1)
        if not common.any():
            continue
        displacement = np.median(np.linalg.norm(k[j, :17][common]-k[i, :17][common], axis=1))/np.mean(sizes[[i,j]])
        speeds.append(displacement*fps/(frames[j]-frames[i]))
    # Static murals get an additional excursion penalty, independently of confidence.
    for joint in range(17):
        points = k[:, joint]
        points = points[np.isfinite(points).all(1)]
        if len(points):
            excursions.append(np.linalg.norm(np.percentile(points, C['excursion_percentile_high'], axis=0)-
                                              np.percentile(points, C['excursion_percentile_low'], axis=0))/np.median(sizes))
    excursion = float(np.median(excursions)) if excursions else 0.
    mean_motion = float(np.mean(np.minimum(speeds, C['motion_cap']))) if speeds else 0.
    energy = max(0., mean_motion-C['motion_noise_floor'])
    static_penalty = min(1., excursion/C['static_excursion'])
    duration = len(frames)/fps
    area = np.mean([np.prod(c['box'][2:]-c['box'][:2]) for c in observations])
    confidence = float(np.mean([c['s'][:17].mean() for c in observations]))
    measured = [c['size'] for c in observations if c['torso_measured']]
    return dict(track_id=track['id'], duration_seconds=duration,
                start_frame=int(frames[0]), end_frame=int(frames[-1]), observed_frames=len(frames),
                mean_motion=mean_motion, motion_energy=energy, excursion_torso=excursion,
                static_penalty=static_penalty, mean_torso_px=float(np.mean(measured)) if measured else None,
                torso_measured_frac=len(measured)/len(frames),
                mean_confidence=confidence, mean_area_px=float(area),
                score=float(duration*energy*np.sqrt(area/(width*height))*confidence*static_penalty))


def select_subject(frame, kp, sc, box, fps, width, height, n_frames, *, initial_point=None):
    """Two-pass offline selection; same entry point used by live extraction.

    Coordinates are Halpe26 full-frame pixels. No ball/action labels are inferred.
    All-static / tied candidates are reported uncertain, never certified actors.
    """
    if not np.isfinite(fps) or fps <= 0 or width <= 0 or height <= 0 or n_frames < 0:
        raise ValueError('positive fps/image dimensions and nonnegative n_frames required')
    if initial_point is not None:
        initial_point = np.asarray(initial_point, float)
        if initial_point.shape != (2,) or not np.isfinite(initial_point).all():
            raise ValueError('initial_point must contain two finite full-frame coordinates')
    diagnostics = dict(ambiguous_frames=0, rejected_jump_frames=0)
    tracks = build_tracks(np.asarray(frame), np.asarray(kp), np.asarray(sc), np.asarray(box), fps, width, height,
                          diagnostics=diagnostics)
    metrics = [_track_metrics(tr, fps, width, height) for tr in tracks]
    ranking = sorted(range(len(tracks)), key=lambda i: metrics[i]['score'], reverse=True)
    chosen = ranking[0] if ranking else None
    reasons = []
    if initial_point is not None:
        # The tap refers to the opening frames. Tracks that begin within tap_window_seconds of the first
        # detection are eligible (the tapped person may be detected a few frames after someone else);
        # later arrivals (passers-by) never are. Distance is measured at each track's first observation.
        first = min((tr['frames'][0] for tr in tracks), default=None)
        window = round(C['tap_window_seconds']*fps)
        eligible = [(np.linalg.norm(tr['observations'][0]['k'][TORSO].mean(0)-initial_point)/tr['observations'][0]['size'],
                     tr['frames'][0], i)
                    for i, tr in enumerate(tracks)
                    if tr['frames'][0] - first <= window and tr['observations'][0]['torso_measured']]
        eligible = [e for e in eligible if e[0] <= C['max_jump']]
        chosen = min(eligible)[2] if eligible else None
        if chosen is None:
            reasons.append('initial_point has no nearby observed torso in the opening frames')
    elif chosen is not None:
        if metrics[chosen]['score'] <= 0:
            reasons.append('no motion above noise floor; intended actor unknown')
        elif len(ranking) > 1 and metrics[ranking[1]]['score'] >= metrics[chosen]['score']*(1-C['selection_margin']):
            reasons.append('competing moving tracks have similar scores')
    k = np.full((n_frames,26,2), np.nan)
    s = np.zeros((n_frames,26))
    boxes = np.full((n_frames,4), np.nan)
    ids = np.full(n_frames, -1, int)
    if chosen is not None:
        tr = tracks[chosen]
        for t, c in zip(tr['frames'], tr['observations']):
            k[t], s[t], boxes[t], ids[t] = c['k'], c['s'], c['box'], tr['id']
        if metrics[chosen]['duration_seconds'] < C['minimum_track_seconds']:
            reasons.append('short track; insufficient duration for reliable motion selection')
    else:
        reasons.append('no selected track')
    # Fractions use original observations, never interpolated/hallucinated joints.
    framing = {}
    for region, joints in dict(head=list(range(5)), torso=TORSO, legs=list(range(11,17))).items():
        visible = np.isfinite(k[:,joints]).all((1,2)) & (s[:,joints] >= C['confidence']).all(1)
        fraction = float(visible.mean()) if n_frames else 0.
        framing[region+'_visible_frac'] = fraction
        framing[region+'_limited'] = fraction < C['framing_min_fraction']
        if framing[region+'_limited']:
            reasons.append(region+' insufficiently observed (cropping, occlusion, confidence or track loss)')
    selected_metrics = metrics[chosen] if chosen is not None else {}
    if selected_metrics.get('mean_torso_px') is not None and selected_metrics['mean_torso_px'] < C['small_torso']:
        reasons.append('tiny subject; pose resolution unreliable')
    observed = np.isfinite(k[:,TORSO]).all((1,2))
    filled = _interpolate(k, boxes, int(C['interpolate_seconds']*fps))
    k, boxes = _smooth(k), _smooth(boxes)
    _mask_bounds(k, s, width, height)
    meta = dict(selected_metrics, candidates=metrics, framing=framing, unsure=bool(reasons), uncertainty_reasons=reasons,
                selected_track_id=tracks[chosen]['id'] if chosen is not None else None,
                actor_identity_verified=False,
                valid_frac=float(observed.mean()) if n_frames else 0.,
                torso_px_median=float(np.nanmedian(torso_size(k))) if observed.any() else None,
                initial_point=initial_point.tolist() if initial_point is not None else None,
                id_switches=None, id_switches_reason='No identity annotations; geometry cannot establish identity',
                interpolated_frames=int(filled.sum()), **diagnostics,
                missing_track_frames=int(np.sum(ids < 0)), visibility_masked=True, thresholds=SETTINGS)
    return dict(kp17=k[:,:17], conf17=s[:,:17], feet=k[:,20:26], feet_conf=s[:,20:26],
                fps=float(fps), width=int(width), height=int(height), subject_bbox=boxes, track_ids=ids, meta=meta)


def extract_subject(video_path, *, body=None, refine=True, max_frames=None,
                    initial_point=None, initial_point_norm=None):
    """Detect all people, associate whole-clip tracks, then select by motion.

    initial_point: full-frame pixel (x, y) of the intended person at the first detection.
    initial_point_norm: the same as a fraction of the frame width/height in [0, 1] (what a phone
    app sends after the user taps the person); converted here once the frame size is known.

    Refinement is a subsequent optional ROI pass on the selected track only.
    Full-clip buffering is deliberate; this API does not commit online to an ID.
    """
    start = time.perf_counter()
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        cap.release()
        raise OSError(f'Cannot open video: {video_path}')
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not np.isfinite(fps) or fps <= 0:
        fps = C['fallback_fps']
    width, height = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if initial_point_norm is not None:
        if initial_point is not None:
            cap.release()
            raise ValueError('give initial_point or initial_point_norm, not both')
        norm = np.asarray(initial_point_norm, float)
        if norm.shape != (2,) or not np.isfinite(norm).all() or ((norm < 0) | (norm > 1)).any():
            cap.release()
            raise ValueError('initial_point_norm must be two fractions in [0, 1]')
        initial_point = norm * [width, height]
    all_k, all_s, all_b, all_t = [], [], [], []
    n = 0
    try:
        body = cached_body() if body is None else body
        if hasattr(body, 'reset'):
            body.reset()
        main_pass = getattr(body, 'sparse', body)
        while max_frames is None or n < max_frames:
            ok, image = cap.read()
            if not ok:
                break
            h, w = image.shape[:2]
            scale = min(1., C['max_width']/w)
            resized = cv2.resize(image, (round(w*scale), round(h*scale))) if scale < 1 else image
            pk, ps = main_pass(resized)
            pk = np.asarray(pk, float).reshape(-1,26,2)/[resized.shape[1]/w, resized.shape[0]/h]
            ps = np.asarray(ps, float).reshape(-1,26)
            _mask_bounds(pk, ps, width, height)
            for c in _candidates(pk, ps):
                all_k.append(c['k']); all_s.append(c['s']); all_b.append(c['box']); all_t.append(n)
            n += 1
    finally:
        cap.release()
    result = select_subject(np.array(all_t), np.asarray(all_k).reshape(-1,26,2),
                            np.asarray(all_s).reshape(-1,26), np.asarray(all_b).reshape(-1,4),
                            fps, width, height, n, initial_point=initial_point)
    k = np.full((n,26,2), np.nan)
    s = np.zeros((n,26))
    k[:,:17], s[:,:17] = result['kp17'], result['conf17']
    k[:,20:26], s[:,20:26] = result['feet'], result['feet_conf']
    boxes = result['subject_bbox']
    observed = (result['track_ids'] >= 0) & np.isfinite(k[:, TORSO]).all(axis=(1, 2))
    roi_boxes = _smooth(boxes)
    upscaled = np.zeros(len(k), bool)
    accepted = np.zeros(len(k), bool)
    if refine and observed.any():
        cap = cv2.VideoCapture(str(video_path))
        try:
            for t in range(len(k)):
                ok, frame = cap.read()
                if not ok:
                    break
                size = torso_size(k[t])
                if not observed[t] or size >= C['small_torso']:
                    continue
                image, origin, scale = _crop(frame, roi_boxes[t], size)
                upscaled[t] = scale > 1
                pk, ps = body(image)
                candidates = _candidates(np.asarray(pk, float)/scale+origin, ps)
                prior = dict(k=k[t], s=s[t], box=boxes[t], center=(boxes[t,:2]+boxes[t,2:])/2, size=size)
                chosen, _ = _match(candidates, prior, prior['center'])
                if chosen is not None:
                    k[t], s[t], boxes[t] = chosen['k'], chosen['s'], chosen['box']
                    accepted[t] = True
        finally:
            cap.release()
    if accepted.any():
        k, boxes = _smooth(k), _smooth(boxes)
    _mask_bounds(k, s, width, height)
    elapsed = time.perf_counter()-start
    result.update(kp17=k[:,:17], conf17=s[:,:17], feet=k[:,20:26],
                  feet_conf=s[:,20:26], subject_bbox=boxes)
    result['meta'].update(upscaled_frac=float(upscaled.mean()) if n else 0.,
                          refined_frames=int(accepted.sum()), elapsed_seconds=elapsed,
                          seconds_per_frame=elapsed/n if n else None)
    return result
