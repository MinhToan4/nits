"""Clean-room, offline, single-ball association in original-image pixels.

Ideas: avishah3 ball motion cleaning; chonyy wrist proximity (see doc 16).
No external implementation/weights are imported. Confidence is a detector score,
NOT a probability of ball identity. A lost frame has NaN xy and zero confidence.
Requires a fixed camera for static-clutter rejection; no long-gap extrapolation.
"""
from pathlib import Path
import argparse
import json

import numpy as np
from scipy.signal import savgol_filter
import yaml

THRESHOLDS = yaml.safe_load((Path(__file__).parent / "rules/ball_thresholds.yaml").read_text(encoding="utf-8"))
L = {k: v["value"] for k, v in THRESHOLDS.items()}


def runs(mask):
    edges = np.diff(np.r_[False, mask, False].astype(int))
    return zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1))


def smooth_supported(xy, valid):
    """Savitzky-Golay only within observed contiguous runs; never fill NaNs."""
    out = np.array(xy, dtype=float, copy=True)
    for a, b in runs(valid):
        window = min(L["smooth_frames"], (b-a) if (b-a) % 2 else b-a-1)
        if window > L["smooth_order"]:
            out[a:b] = savgol_filter(out[a:b], window, L["smooth_order"], axis=0)
    return out


def subject_geometry(subject, n):
    """Accept [T,17,2] or {kp17/kp2d, conf17/conf}; mask low-confidence joints."""
    if subject is None:
        return None, None, None
    if isinstance(subject, dict):
        p = np.asarray(subject.get("kp17", subject.get("kp2d")), float).copy()
        c = subject.get("conf17", subject.get("conf"))
        if c is not None:
            c = np.asarray(c, float)
            if c.shape != (n, 17):
                raise ValueError("Subject confidence must be [T,17]")
            p[~np.isfinite(c) | (c < L["pose_conf"])] = np.nan
    else:
        p = np.array(subject, float, copy=True)
    if p.shape != (n, 17, 2):
        raise ValueError("subject_kp17 must be [T,17,2], aligned to candidates")
    for joint in range(17):
        p[:, joint] = smooth_supported(p[:, joint], np.isfinite(p[:, joint]).all(1))
    shoulders = p[:, [5, 6]].mean(1)
    hips = p[:, [11, 12]].mean(1)
    torso = np.linalg.norm(shoulders - hips, axis=1)
    good = np.isfinite(torso) & (torso >= L["min_torso"])
    scale = float(np.median(torso[good])) if good.any() else None
    return p, hips, scale


def load_candidates(top_path=None, coco_path=None, n_frames=None, own_path=None):
    """Read numeric NPZ only. YOLOX: [anchor,cx,cy,w,h,obj,10 classes].

    Ball class=0; player=4 is explicitly NOT a ball. YOLOX letterbox is top-left
    padded (verified our producer), so divide all coordinates by stored scale.
    COCO cache already contains only sports-ball xyxy in original pixels.
    """
    top = None
    caches = {}
    if top_path is not None and (hasattr(top_path, "read") or Path(top_path).exists()):
        with np.load(top_path, allow_pickle=False) as d:
            raw = np.asarray(d['top'])
            if raw.dtype.kind not in 'iuf' or np.asarray(d['scale']).dtype.kind not in 'iuf':
                raise ValueError('Non-numeric YOLOX cache')
            top = np.array(raw, float)
            scale = float(d["scale"])
        if top.ndim != 3 or top.shape[2] != 16 or not np.isfinite(scale) or scale <= 0:
            raise ValueError("Invalid YOLOX cache/letterbox ratio")
    for source, path in (("coco", coco_path), ("own", own_path)):
        if path is not None and (hasattr(path, "read") or Path(path).exists()):
            with np.load(path, allow_pickle=False) as d:
                cache = {k: np.array(d[k]) for k in ("frame", "box", "conf", "n_frames")}
            if any(v.dtype.kind not in 'iuf' for v in cache.values()):
                raise ValueError(f"Non-numeric {source} cache")
            count = cache['n_frames']
            if count.shape != () or not np.isfinite(count) or count < 0 or int(count) != count:
                raise ValueError(f"Invalid {source} frame count")
            caches[source] = cache
    lengths = ([len(top)] if top is not None else []) + [int(c['n_frames']) for c in caches.values()]
    if n_frames is not None:
        if not np.isscalar(n_frames) or not np.isfinite(n_frames) or n_frames < 0 or int(n_frames) != n_frames:
            raise ValueError('n_frames must be a nonnegative integer')
        lengths.append(int(n_frames))
    if not lengths or len(set(lengths)) != 1:
        raise ValueError("Detector/pose frame counts must match; no silent resampling")
    frames = [[] for _ in range(lengths[0])]
    if top is not None:
        for t, anchors in enumerate(top):
            for row in anchors:
                score = row[5] * row[6]
                if not np.isfinite(row).all() or np.argmax(row[6:]) != 0 or score < L["min_conf"]:
                    continue
                cx, cy, w, h = row[1:5] / scale
                frames[t].append(dict(xy=[cx, cy], box=[cx-w/2, cy-h/2, cx+w/2, cy+h/2],
                                      conf=float(score), source="yolox"))
    for source, cache in caches.items():
        if (cache['frame'].ndim != 1 or cache["box"].shape != (len(cache["frame"]), 4)
                or cache["conf"].shape != cache["frame"].shape):
            raise ValueError(f"Invalid {source} cache shapes")
        for t, box, score in zip(cache["frame"], cache["box"], cache["conf"]):
            if not np.isfinite(t) or int(t) != t or not 0 <= t < len(frames):
                raise ValueError(f"Invalid {source} frame index")
            if not np.isfinite(box).all() or not (box[2:] > box[:2]).all():
                raise ValueError(f"Invalid {source} box")
            if not np.isfinite(score) or not 0 <= score <= 1:
                raise ValueError(f"Invalid {source} confidence")
            if score >= L["min_conf"]:
                # Both exports expose bounded class scores. Retain raw scores;
                # labels do not support fitting source-specific probabilities.
                frames[int(t)].append(dict(xy=(box[:2]+box[2:])/2, box=box,
                                           conf=float(score), source=source))
    return frames


def detected_evidence(ball):
    """Measured presence only; legacy caches without evidence use status.

    Evidence can veto a detection, never upgrade interpolation to presence.
    """
    status = np.asarray(ball['status'])
    evidence = np.asarray(ball.get('evidence', np.where(
        status == 'detected', 'detected', np.where(status == 'interpolated', 'bridged', 'lost'))))
    if evidence.shape != status.shape or not set(evidence) <= {'detected', 'bridged', 'lost'}:
        raise ValueError('Ball evidence must align and be detected/bridged/lost')
    return (status == 'detected') & (evidence == 'detected')


def _subject_distance(xy, p, frame, scale):
    if p is None:
        return np.inf
    joints = p[frame, [9, 10, 11, 12, 15, 16]]
    good = np.isfinite(joints).all(1)
    return float(np.linalg.norm(joints[good]-xy, axis=1).min()/scale) if good.any() else np.inf


def _temporal_support(frames, scale, fps):
    """Offline consecutive-frame paths with speed/acceleration consistency.

    No gap filling or source duplicates may create support. Velocity changes
    allow projected arcs and bounces within the existing acceleration tolerance.
    This is motion evidence, not proof that a ball belongs to the subject.
    """
    support = set()
    k = int(L['support_frames'])
    for start in range(len(frames)-k+1):
        paths = [({(start, j)}, c['xy'], None, (start,j)) for j, c in enumerate(frames[start])]
        for t in range(start+1, start+k):
            extended = []
            for ids, prev, velocity, last_node in paths:
                for j, c in enumerate(frames[t]):
                    step = (c['xy']-prev)/scale*fps
                    if np.linalg.norm(step) > L['max_speed']:
                        continue
                    if velocity is not None and np.linalg.norm(step-velocity)*fps > L['support_acceleration']:
                        continue
                    extended.append((ids | {(t, j)}, c['xy'], step, last_node, (t,j)))
            # Cache has at most ten candidates/source; prune duplicate paths by
            # last two candidates, preserving all nodes reachable in that state.
            states = {}
            for ids, pos, velocity, previous_node, last_node in extended:
                key = (previous_node,last_node)
                if key not in states:
                    states[key] = (ids, pos, velocity,last_node)
                else:
                    states[key] = (states[key][0] | ids, pos, velocity,last_node)
            paths = list(states.values())
            if not paths:
                break
        else:
            for ids, _, _, _ in paths:
                support.update(ids)
    return support


def _wrist_distance(xy, p, frame, scale):
    if p is None:
        return np.inf
    wrist = p[frame, [9, 10]]
    good = np.isfinite(wrist).all(1)
    return float(np.linalg.norm(wrist[good]-xy, axis=1).min()/scale) if good.any() else np.inf


def _static_clutter(frames, p, hips, scale, fps):
    if hips is None:
        return set(), "No subject geometry; static rejection unavailable"
    good = np.isfinite(hips).all(1)
    if not good.any():
        return set(), "No supported subject motion"
    span = np.linalg.norm(np.percentile(hips[good], L["percentile_high"], axis=0) -
                          np.percentile(hips[good], L["percentile_low"], axis=0))/scale
    if span < L["subject_excursion"]:
        return set(), "Subject excursion too small to distinguish held ball from static clutter"
    # Greedy spatial clusters (not frame-to-frame tracks), with distinct-frame
    # occupancy; duplicated YOLO anchors cannot inflate persistence.
    clusters, grid = [], {}
    radius = L["static_radius"] * scale
    for t, candidates in enumerate(frames):
        for j, c in enumerate(candidates):
            cell = tuple(np.floor(c["xy"]/radius).astype(int))
            nearby = [idx for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                      for idx in grid.get((cell[0]+dx, cell[1]+dy), [])]
            idx = next((idx for idx in nearby if np.linalg.norm(c["xy"]-clusters[idx]["xy"]) <= radius), None)
            if idx is None:
                idx = len(clusters)
                clusters.append(dict(xy=c["xy"], members=[], near=set(), frames=set()))
                grid.setdefault(cell, []).append(idx)
            cluster = clusters[idx]
            cluster["members"].append((t, j))
            cluster["frames"].add(t)
            if _wrist_distance(c["xy"], p, t, scale) < L["wrist_radius"]:
                cluster["near"].add(t)
    rejected = set()
    for c in clusters:
        count = len(c["frames"])
        if (count >= fps*L["static_seconds"] and count >= len(frames)*L["static_fraction"]
                and len(c["near"])/count < L["static_wrist_fraction"]):
            rejected.update(c["members"])
    return rejected, "Fixed-camera occupancy; moving camera not supported"


def track_ball(candidates_per_frame, subject_kp17=None, fps=L["fallback_fps"]):
    """Fuse list[T][candidate dict(xy, conf, source, optional box)].

    Constant-velocity alpha-beta equivalent association, speed and prediction
    gates in torso lengths/s; weak wrist prior, source agreement bonus. No
    requirement for airborne ball to remain near hands. Short bounded linear
    interpolation is explicit, never labelled detected. Offline static rejection
    examines the whole clip. Multiple plausible balls -> lost rather than guess.
    """
    if not np.isfinite(fps) or fps <= 0:
        raise ValueError("fps must be finite and positive")
    frames = []
    for candidates in candidates_per_frame:
        clean = []
        for c in candidates:
            xy = np.asarray(c["xy"], float)
            score = float(c["conf"])
            box = np.asarray(c.get("box", [np.nan]*4), float)
            if xy.shape != (2,) or box.shape != (4,):
                raise ValueError("Candidate xy must have 2 and box 4 coordinates")
            if np.isfinite(xy).all() and np.isfinite(score) and L["min_conf"] <= score <= 1:
                clean.append(dict(xy=xy, conf=score, box=box, source=str(c.get("source", "unknown"))))
        frames.append(clean)
    n = len(frames)
    p, hips, scale = subject_geometry(subject_kp17, n)
    scale_source = "subject median projected torso"
    if scale is None:
        diam = [np.sqrt(np.prod(c["box"][2:]-c["box"][:2])) for cs in frames for c in cs
                if np.isfinite(c["box"]).all() and (c["box"][2:] > c["box"][:2]).all()]
        scale = float(np.median(diam)/L["diameter_torso"]) if diam else None
        scale_source = "ASSUMPTION ball diameter/torso; physical speed unverified"
    xy = np.full((n, 2), np.nan)
    status = np.full(n, "lost", dtype="U12")
    conf = np.zeros(n)
    sources = [[] for _ in range(n)]
    meta = dict(thresholds=THRESHOLDS, torso_px=scale, scale_source=scale_source,
                identity_verified=False, confidence_is_probability=False, rejected_static=0,
                rejected_shape=0, rejected_motion=0, ambiguous_frames=0,
                rejected_isolated=0, rejected_far=0)
    if scale is None:
        meta["reason"] = "No torso or positive-size boxes for normalisation"
        return dict(xy=xy, status=status, evidence=status.copy(), conf=conf, meta=meta, sources=sources)
    for cs in frames:
        for c in cs[:]:
            if np.isfinite(c["box"]).all():
                wh = (c["box"][2:]-c["box"][:2])/scale
                if (wh.min() < L["min_size"] or wh.max() > L["max_size"] or
                        wh.max()/max(wh.min(), np.finfo(float).eps) > L["max_aspect"]):
                    c["reject_shape"] = True
                    meta["rejected_shape"] += 1
    frames = [[c for c in cs if not c.get("reject_shape")] for cs in frames]
    static, meta["static_note"] = _static_clutter(frames, p, hips, scale, fps)
    meta["rejected_static"] = len(static)
    frames = [[c for j, c in enumerate(cs) if (t,j) not in static] for t,cs in enumerate(frames)]
    supported = _temporal_support(frames, scale, fps)
    velocity = np.zeros(2)
    last = None
    last_diameter = None
    segment_id = np.full(n, -1, int)
    segment = -1
    ambiguous = np.zeros(n, bool)
    for t, cs in enumerate(frames):
        filtered = []
        for j, c in enumerate(cs):
            if (_subject_distance(c['xy'], p, t, scale) > L['subject_radius']
                    and c['conf'] < L['far_conf'] and (t,j) not in supported):
                meta['rejected_far'] += 1
                continue
            filtered.append(c)
        cs = filtered
        # Fuse only nearby candidates; each detector contributes once to a group.
        groups = []
        for c in sorted(cs, key=lambda c: -c["conf"]):
            g = next((g for g in groups if np.linalg.norm(c["xy"]-g["xy"])/scale < L["fuse_radius"]), None)
            if g is None:
                diameter = float(np.sqrt(np.prod(c["box"][2:]-c["box"][:2]))) if np.isfinite(c["box"]).all() else None
                groups.append(dict(xy=c["xy"].copy(), conf=c["conf"], sources={c["source"]},
                                   weight=c["conf"], diameter=diameter))
            elif c["source"] not in g["sources"]:
                g["xy"] = (g["xy"]*g["weight"]+c["xy"]*c["conf"])/(g["weight"]+c["conf"])
                g["weight"] += c["conf"]
                g["conf"] = max(g["conf"], c["conf"])
                g["sources"].add(c["source"])
        active = last is not None and (t-last)/fps <= L["reset_gap"]
        scored = []
        for g in groups:
            score = g["conf"] + L["agreement_weight"]*(len(g["sources"])-1)
            wd = _wrist_distance(g["xy"], p, t, scale)
            # Keep a size lineage through a gap. A tiny background player's ball
            # must not replace a large foreground ball on a confidence reset.
            # Genuine scale changes near the actor's wrist can reacquire; large
            # unobserved zoom/depth changes remain uncertain instead.
            if last_diameter and g['diameter']:
                ratio=max(last_diameter/g['diameter'],g['diameter']/last_diameter)
                if ratio>L['max_size_change'] and wd>=L['wrist_radius']:
                    meta['rejected_motion'] += 1
                    continue
            # A low-score, isolated distant sports ball cannot initialise an
            # owned-ball track after an occlusion. Airborne high-score balls can.
            if (not active and g["conf"] < L["acquire_conf"] and
                    len(g["sources"]) == 1 and wd >= L["wrist_radius"]):
                continue
            score += L["wrist_weight"]*max(0, 1-wd/L["wrist_radius"])
            if active:
                dt = (t-last)/fps
                distance = np.linalg.norm(g["xy"]-xy[last])/scale
                residual = np.linalg.norm(g["xy"]-(xy[last]+velocity*dt))/scale
                gate = L["prediction_radius"]+L["acceleration"]*dt*dt/2
                if distance/dt > L["max_speed"] or residual > gate:
                    meta["rejected_motion"] += 1
                    continue
                score -= L["prediction_weight"]*residual/gate
            scored.append((score, g))
        scored.sort(key=lambda pair: -pair[0])
        if len(scored) > 1 and scored[0][0]-scored[1][0] < L["ambiguity_margin"]:
            meta["ambiguous_frames"] += 1
            ambiguous[t] = True
            continue
        if not scored:
            continue
        g = scored[0][1]
        if active:
            new_v = (g["xy"]-xy[last])/((t-last)/fps)
            velocity = L["velocity_alpha"]*new_v+(1-L["velocity_alpha"])*velocity
        else:
            velocity = np.zeros(2)
            segment += 1
        xy[t], conf[t], status[t] = g["xy"], g["conf"], "detected"
        sources[t] = sorted(g["sources"])
        segment_id[t] = segment
        last = t
        if g['diameter']:
            last_diameter = g['diameter']
    # Remove single observed points without nearby, same-lineage detections.
    # Do this before interpolation: a bridge cannot validate a false alarm.
    measured = np.flatnonzero(status == 'detected')
    for a, b in runs(status == 'detected'):
        if b-a < L['min_detection_run']:
            neighbours = measured[(measured != a) &
                (np.abs(measured-a)/fps <= L['isolation_window']) &
                (segment_id[measured] == segment_id[a])]
            if len(neighbours):
                continue
            meta['rejected_isolated'] += int(b-a)
            status[a:b] = 'lost'; xy[a:b] = np.nan; conf[a:b] = 0
            segment_id[a:b] = -1
            for t in range(a,b): sources[t] = []
    detected = np.flatnonzero(status == "detected")
    for a, b in zip(detected[:-1], detected[1:]):
        if (1 < b-a and not ambiguous[a+1:b].any() and (b-a-1)/fps <= L["max_gap"] and segment_id[a] == segment_id[b]
                and np.linalg.norm(xy[b]-xy[a])/scale/((b-a)/fps) <= L["max_speed"]):
            xy[a+1:b] = np.linspace(xy[a], xy[b], b-a+1)[1:-1]
            status[a+1:b] = "interpolated"
            conf[a+1:b] = min(conf[a], conf[b])*L["interpolation_conf"]
            segment_id[a+1:b] = segment_id[a]
    # Expose raw measurement positions: smoothing ball bounces would move their
    # extrema; downstream event detection must use actual detected support.
    meta.update(detected_fraction=float(np.mean(status == "detected")) if n else 0.,
                supported_fraction=float(np.mean(status != "lost")) if n else 0.,
                segments=segment_id.tolist(),
                reason="Coverage is not recall or technique accuracy; ball identity remains unverified")
    evidence = np.where(status == 'detected', 'detected', np.where(status == 'interpolated', 'bridged', 'lost'))
    return dict(xy=xy, status=status, evidence=evidence, conf=conf, meta=meta, sources=sources)


def evaluate(root, write_overlays=True):
    """All cached clips, reproducible coverage and candidate/track contact sheets."""
    import cv2
    root = Path(root)
    folder = root / "data/pose2/ball_overlays"
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    for pp in sorted((root / "data/pose2/subjects").glob("*.npz")):
        with np.load(pp, allow_pickle=False) as data:
            subject = {k: data[k] for k in ("kp17", "conf17")}
            fps = float(data["fps"])
            video = str(data["source_video"])
        name = pp.stem
        candidates = load_candidates(root/"data/pose2/ball3"/(name+".top.npz"),
                                     root/"data/pose2/sens"/(name+".ball.npz"), len(subject["kp17"]),
                                     own_path=root/"data/pose2/ownball"/(name+".ball.npz"))
        track = track_ball(candidates, subject, fps)
        row = dict(clip=name, frames=len(candidates),
                   own_before=float(np.mean([any(c['source']=='own' for c in cs) for cs in candidates])),
                   yolox_before=float(np.mean([any(c["source"] == "yolox" for c in cs) for cs in candidates])),
                   coco_before=float(np.mean([any(c["source"] == "coco" for c in cs) for cs in candidates])),
                   union_before=float(np.mean([bool(cs) for cs in candidates])),
                   detected_after=track["meta"]["detected_fraction"],
                   supported_after=track["meta"]["supported_fraction"],
                   rejected_static=track["meta"]["rejected_static"],
                   ambiguous=track["meta"]["ambiguous_frames"])
        rows.append(row)
        # Numeric cache only, in owned output folder; reproducible with this CLI.
        np.savez_compressed(folder/(name+".track.npz"), xy=track["xy"], status=track["status"],
                            evidence=track['evidence'], conf=track["conf"], fps=fps, meta_json=json.dumps(track["meta"]))
        if write_overlays:
            cap = cv2.VideoCapture(video)
            tiles = []
            for t in np.linspace(0, len(candidates)-1, L["overlay_samples"]).astype(int):
                cap.set(cv2.CAP_PROP_POS_FRAMES, int(t))
                ok, frame = cap.read()
                if not ok:
                    continue
                for c in candidates[t]:
                    cv2.circle(frame, tuple(np.rint(c["xy"]).astype(int)), 4,
                               (255, 160, 0) if c["source"] == "yolox" else (255, 0, 255), 1)
                for wrist in subject["kp17"][t, [9, 10]]:
                    if np.isfinite(wrist).all():
                        cv2.circle(frame, tuple(np.rint(wrist).astype(int)), 4, (255, 255, 255), 1)
                if track["status"][t] != "lost":
                    cv2.circle(frame, tuple(np.rint(track["xy"][t]).astype(int)), 9,
                               (0, 255, 0) if track["status"][t] == "detected" else (0, 255, 255), 2)
                cv2.putText(frame, f'{t}: {track["status"][t]}', (10, 24), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 1)
                width = L["overlay_width"]
                tiles.append(cv2.resize(frame, (width, round(frame.shape[0]*width/frame.shape[1]))))
            cap.release()
            if tiles:
                cv2.imwrite(str(folder/(name+".jpg")), np.vstack(tiles))
    (folder/"coverage.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluate", action="store_true")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--no-overlays", action="store_true")
    args = parser.parse_args()
    if args.evaluate:
        print(json.dumps(evaluate(args.root, not args.no_overlays), indent=2))
