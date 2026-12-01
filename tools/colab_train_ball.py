"""Self-contained Colab training/evaluation (no imports from src or external).

See docs/17_ball_training.md. --validate-only is offline, never loads a model.
Requires the accompanying YAML settings. Only official Ultralytics pretrained
models or weights produced by YOUR training belong here; never external/*.pt.
"""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import shutil
import zipfile

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
VIDEO_EXT = {".mp4", ".ogv", ".mov", ".avi", ".mkv"}


def settings(path):
    cfg = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    for key, item in cfg.items():
        if not isinstance(item, dict) or set(item) != {"value", "unit", "source"}:
            raise ValueError(f"Missing provenance for {key}")
        if item["source"] != "heuristic - needs calibration":
            raise ValueError(f"Training setting is not a textbook threshold: {key}")
    return cfg, {k: v["value"] for k, v in cfg.items()}


def class_names(names):
    if isinstance(names, dict):
        if sorted(map(int, names)) != list(range(len(names))):
            raise ValueError("Class IDs must be contiguous from zero")
        names = [names.get(i, names.get(str(i))) for i in range(len(names))]
    if not isinstance(names, list):
        raise ValueError("names must be a list or ID mapping")
    expected = ["basketball", "basketball hoop"]
    folded = [str(s).strip().lower() for s in names]
    if folded not in (expected, expected+["player"]):
        raise ValueError("Classes must be Basketball, Basketball Hoop, optional Player, in that order")
    return names


def validate_labels(text, nc, where="label"):
    counts = [0]*nc
    for line_no, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = np.array([float(x) for x in line.split()])
        except ValueError as exc:
            raise ValueError(f"{where}:{line_no}: nonnumeric YOLO label") from exc
        if row.shape != (5,) or not np.isfinite(row).all():
            raise ValueError(f"{where}:{line_no}: expected class cx cy width height, all finite")
        cls, x, y, w, h = row
        if cls != int(cls) or not 0 <= cls < nc or not (0 <= x <= 1 and 0 <= y <= 1 and 0 < w <= 1 and 0 < h <= 1):
            raise ValueError(f"{where}:{line_no}: invalid class/normalised box")
        if x-w/2 < 0 or x+w/2 > 1 or y-h/2 < 0 or y+h/2 > 1:
            raise ValueError(f"{where}:{line_no}: box extends outside image; clip/review annotation")
        counts[int(cls)] += 1
    return counts


def _contained(root, path):
    resolved = path.resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError(f"Dataset path escapes root: {path}")
    return resolved


def validate_dataset(folder, *, require_test=True):
    """YOLO directories only; no arbitrary Python YAML, no auto-download stanza.

    Detect byte-identical image leakage across splits. Near-duplicates and clips
    from the same recording still require a manual, video-level split review.
    Every image needs a label file (empty file explicitly marks negative).
    """
    import cv2
    folder = Path(folder).resolve()
    raw = yaml.safe_load((folder/"data.yaml").read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or "download" in raw:
        raise ValueError("data.yaml must be a mapping without download scripts")
    names = class_names(raw.get("names"))
    if raw.get("nc", len(names)) != len(names):
        raise ValueError("nc differs from names")
    # Exported Roboflow relative paths may be relative to split directories.
    # Normalise to user's dataset root; do not trust an export's old absolute path.
    normalised = dict(path=str(folder), names=names, nc=len(names))
    summary, seen = {}, {}
    for split in ("train", "val", "test") if require_test else ("val",):
        value = raw.get(split)
        if not isinstance(value, str):
            raise ValueError(f"{split} must name an images directory")
        candidate = folder/value
        if not candidate.is_dir():
            # Common Roboflow export ../train/images; only this safe local layout.
            candidate = folder/("valid" if split == "val" else split)/"images"
        candidate = _contained(folder, candidate)
        if not candidate.is_dir() or candidate.name != "images":
            raise ValueError(f"Missing {split}/images directory")
        images = sorted(p for p in candidate.rglob("*") if p.suffix.lower() in IMAGE_EXT)
        if not images:
            raise ValueError(f"Empty split: {split}")
        counts = np.zeros(len(names), int)
        for image_path in images:
            _contained(folder, image_path)
            if cv2.imread(str(image_path)) is None:
                raise ValueError(f"Unreadable image: {image_path}")
            digest = hashlib.sha256(image_path.read_bytes()).hexdigest()
            if digest in seen and seen[digest] != split:
                raise ValueError(f"Identical image leaks between {seen[digest]} and {split}: {image_path}")
            seen[digest] = split
            label = candidate.parent/"labels"/image_path.relative_to(candidate).with_suffix(".txt")
            _contained(folder, label)
            if not label.is_file():
                raise ValueError(f"Missing annotation (use empty file for negative): {label}")
            counts += validate_labels(label.read_text(encoding="utf-8"), len(names), str(label))
        normalised[split] = str(candidate)
        summary[split] = dict(images=len(images), objects=counts.tolist())
        if split == "train" and np.any(counts == 0):
            raise ValueError("Every requested class must have training examples")
    return normalised, summary


def frame_coverage(model, clips, ball_class, cfg, *, imgsz, save_dir):
    """Same raw candidate metric as doc16: frames with >=1 ball score >=0.10.

    ALL decoded frames in denominator; no frame subsampling. Not recall, mAP,
    visibility ground truth, or ownership. Save sparse NPZ for later tracking.
    """
    import cv2
    save_dir = Path(save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for clip in clips:
        cap = cv2.VideoCapture(str(clip))
        frames, boxes, scores = [], [], []
        n = 0
        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                result = model.predict(frame, classes=[ball_class], conf=cfg["eval_conf"],
                                       iou=cfg["iou"], imgsz=imgsz, verbose=False)[0]
                for box, conf in zip(result.boxes.xyxy.cpu().numpy(), result.boxes.conf.cpu().numpy()):
                    frames.append(n); boxes.append(box); scores.append(float(conf))
                n += 1
        finally:
            cap.release()
        if n == 0:
            raise ValueError(f"Cannot decode clip {clip}; do not report a zero as a valid score")
        # basename collisions handled by digest of relative path, not overwrite.
        key = clip.name+"_"+hashlib.sha256(str(clip).encode()).hexdigest()[:8]
        np.savez_compressed(save_dir/(key+".ball.npz"), frame=np.asarray(frames, int),
                            box=np.asarray(boxes, float).reshape(-1, 4), conf=np.asarray(scores), n_frames=n)
        rows.append(dict(clip=str(clip), frames=n, ball_present_frames=len(set(frames)),
                         ball_present_rate=len(set(frames))/n, confidence_cutoff=cfg["eval_conf"], imgsz=imgsz))
    return rows


def metric_dict(result):
    return {str(k):float(v) for k,v in result.results_dict.items()}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--settings", type=Path, default=ROOT/"src/rules/ball_training_thresholds.yaml")
    parser.add_argument("--clips", type=Path, default=ROOT/"data/open")
    parser.add_argument("--own-labels", type=Path, help="optional manually annotated own-frames YOLO folder")
    parser.add_argument("--model", choices=["yolov8n.pt", "yolov8s.pt", "yolo11n.pt", "yolo11s.pt"], default="yolo11s.pt")
    parser.add_argument("--baseline", choices=["yolo11x.pt"], default="yolo11x.pt")
    parser.add_argument("--output", type=Path, default=Path("/content/ball_training"))
    parser.add_argument("--device", default="0")
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--append-pseudo-train", type=Path, help="REVIEWED pseudo images directory; train only")
    args=parser.parse_args(argv)
    provenance,cfg=settings(args.settings)
    normal,summary=validate_dataset(args.dataset)
    own=None
    if args.own_labels:
        own,own_summary=validate_dataset(args.own_labels,require_test=False)
        if own["names"] != normal["names"]:
            raise ValueError("Own-frame class order must match training class order")
        print("OWN_ANNOTATIONS",json.dumps(own_summary))
        heldout_hashes={hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in Path(own['val']).rglob('*') if p.suffix.lower() in IMAGE_EXT}
        for p in Path(normal['train']).rglob('*'):
            if p.suffix.lower() in IMAGE_EXT and hashlib.sha256(p.read_bytes()).hexdigest() in heldout_hashes:
                raise ValueError('Own evaluation image is present in the training split')
    else:
        heldout_hashes=set()
    # Pseudo images remain separate. Validate their labels and forbid exact byte
    # overlap with valid/test; user must still exclude same-video/near duplicates.
    if args.append_pseudo_train:
        pseudo=args.append_pseudo_train.resolve()
        if pseudo.name != "images" or not pseudo.is_dir():
            raise ValueError("Pseudo train path must be an images directory")
        hashes={hashlib.sha256(p.read_bytes()).hexdigest() for split in ("val","test")
                for p in Path(normal[split]).rglob("*") if p.suffix.lower() in IMAGE_EXT}
        hashes.update(heldout_hashes)
        pseudo_images=[p for p in pseudo.rglob("*") if p.suffix.lower() in IMAGE_EXT]
        if not pseudo_images:
            raise ValueError("Pseudo images directory is empty")
        for image in pseudo_images:
            if hashlib.sha256(image.read_bytes()).hexdigest() in hashes:
                raise ValueError("Pseudo image leaks into validation/test")
            label=pseudo.parent/"labels"/image.relative_to(pseudo).with_suffix(".txt")
            validate_labels(label.read_text(encoding="utf-8"),len(normal["names"]),str(label))
        normal["train"]=[normal["train"],str(pseudo)]
    print("DATASET_VALIDATED",json.dumps(summary),flush=True)
    if args.validate_only:
        return
    clips=sorted(p for p in args.clips.rglob("*") if p.suffix.lower() in VIDEO_EXT)
    if not clips:
        raise ValueError("No own clips: before/after comparison is required")
    from ultralytics import YOLO
    import ultralytics
    args.output.mkdir(parents=True,exist_ok=True)
    data_path=args.output/"normalised_data.yaml"
    data_path.write_text(yaml.safe_dump(normal,allow_unicode=True),encoding="utf-8")
    report=dict(dataset=summary,settings=provenance,ultralytics_version=ultralytics.__version__,
                model=args.model,baseline=args.baseline,
                metric_warning="Ball-present rate is detector coverage, not recall/accuracy. Multiple balls/false positives count.",
                own_map=dict(status="unknown",reason="Manual own-frame annotations not supplied"))
    baseline=YOLO(args.baseline)
    report["before"]=frame_coverage(baseline,clips,32,cfg,imgsz=cfg["baseline_imgsz"],save_dir=args.output/"before")
    del baseline
    model=YOLO(args.model)
    train_keys=("epochs","imgsz","batch","patience","workers","seed","mosaic","close_mosaic",
                "scale","hsv_h","hsv_s","hsv_v","translate","fliplr","degrees","mixup")
    model.train(data=str(data_path),device=args.device,project=str(args.output),name="train",
                exist_ok=False,**{k:cfg[k] for k in train_keys})
    best=Path(model.trainer.best)
    model=YOLO(str(best))  # only our freshly trained artifact
    for split in ("val","test"):
        report[split+"_map"]=metric_dict(model.val(data=str(data_path),split=split,imgsz=cfg["imgsz"],
                                                   conf=cfg["map_conf"],iou=cfg["iou"],device=args.device))
    report["after"]=frame_coverage(model,clips,0,cfg,imgsz=cfg["imgsz"],save_dir=args.output/"after")
    # Also same-resolution comparison: separates task fine-tuning from input-size effects.
    baseline=YOLO(args.baseline)
    report["before_matched_resolution"]=frame_coverage(baseline,clips,32,cfg,imgsz=cfg["imgsz"],
                                                       save_dir=args.output/"before_matched")
    del baseline
    if own:
        own_path=args.output/"own_manual_data.yaml"
        own_path.write_text(yaml.safe_dump(own),encoding="utf-8")
        report["own_map"]=dict(status="evaluated",after=metric_dict(model.val(data=str(own_path),split="val",
                       imgsz=cfg["imgsz"],conf=cfg["map_conf"],iou=cfg["iou"],device=args.device)))
    exported=Path(model.export(format="onnx",imgsz=cfg["imgsz"],opset=cfg["onnx_opset"],simplify=False,dynamic=False))
    onnx=args.output/"best.onnx"
    if exported.resolve()!=onnx.resolve(): shutil.copy2(exported,onnx)
    report["onnx_sha256"]=hashlib.sha256(onnx.read_bytes()).hexdigest()
    (args.output/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    (args.output/"settings.yaml").write_text(yaml.safe_dump(provenance),encoding="utf-8")
    small=io.BytesIO()
    with zipfile.ZipFile(small,"w",zipfile.ZIP_DEFLATED) as z:
        for name in ("report.json","settings.yaml","normalised_data.yaml"):
            z.write(args.output/name,name)
        for p in args.output.rglob("results.csv"):
            z.write(p,str(p.relative_to(args.output)))
    (args.output/"small_artifacts.zip").write_bytes(small.getvalue())
    if len(small.getvalue())<=cfg["base64_max_bytes"]:
        encoded=base64.b64encode(small.getvalue()).decode("ascii")
        print("SMALL_ARTIFACTS_B64_START",flush=True)
        for i in range(0,len(encoded),cfg["base64_line"]): print(encoded[i:i+cfg["base64_line"]])
        print("SMALL_ARTIFACTS_B64_END",flush=True)
    archive=shutil.make_archive(str(args.output.parent/(args.output.name+"_results")),"zip",args.output)
    print("DOWNLOAD",archive,"ONNX",str(onnx),flush=True)
    print("Before/after coverage and mAP in report.json; no result is claimed until this job actually runs.")


if __name__=="__main__":
    main()
