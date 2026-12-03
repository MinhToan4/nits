"""CPU, single-image YOLO11 single-class ONNX inference; no ultralytics/.pt.

The export is decoded [1,5,N]: cx,cy,w,h and class score (already sigmoid).
Coordinates are in the centred square letterbox, not original-image pixels.
No network or automatic model download. Candidate schema matches ball_track.
"""
import os
from pathlib import Path
import numpy as np
import yaml

THRESHOLDS = yaml.safe_load(Path(__file__).with_name('rules').joinpath(
    'ball_detect_thresholds.yaml').read_text(encoding='utf-8'))
L = {k:v['value'] for k,v in THRESHOLDS.items()}
DEFAULT_MODEL = Path(__file__).resolve().parents[1]/'models/ball/own_best.onnx'


def letterbox(frame, size=None):
    """BGR uint8 -> RGB NCHW float32 plus exact scale and integer padding.

    Resize uses OpenCV bilinear sampling; canvas/padding/normalisation are numpy.
    Fixed ONNX shape requires square padding (no variable rectangular inputs).
    """
    import cv2
    size = int(L['imgsz'] if size is None else size)
    frame = np.asarray(frame)
    if frame.ndim != 3 or frame.shape[2] != 3 or not min(frame.shape[:2]):
        raise ValueError('Expected nonempty BGR image [H,W,3]')
    if frame.dtype != np.uint8:
        raise ValueError('Expected uint8 BGR pixels')
    h,w = frame.shape[:2]
    ratio = min(size/h, size/w)
    nw,nh = round(w*ratio),round(h*ratio)
    left = round((size-nw)/2-L['round_offset'])
    top = round((size-nh)/2-L['round_offset'])
    resized = cv2.resize(frame,(nw,nh),interpolation=cv2.INTER_LINEAR) if (nw,nh)!=(w,h) else frame
    canvas = np.full((size,size,3),int(L['letterbox_value']),dtype=np.uint8)
    canvas[top:top+nh,left:left+nw] = resized
    tensor = np.ascontiguousarray(canvas[:,:,::-1].transpose(2,0,1)[None],dtype=np.float32)
    tensor /= L['pixel_max']
    return tensor,ratio,(left,top)


def box_iou(box, others):
    box,others = np.asarray(box,float),np.asarray(others,float).reshape(-1,4)
    intersection = np.prod(np.maximum(0,np.minimum(box[2:],others[:,2:])-np.maximum(box[:2],others[:,:2])),axis=1)
    a = np.prod(np.maximum(0,box[2:]-box[:2]))
    b = np.prod(np.maximum(0,others[:,2:]-others[:,:2]),axis=1)
    return intersection/np.maximum(a+b-intersection,np.finfo(float).eps)


def nms(boxes, scores, iou=None, max_det=None):
    """Stable, single-class greedy NMS, with no offset-class or objectness math."""
    limit = L['iou'] if iou is None else iou
    max_det = int(L['max_det'] if max_det is None else max_det)
    order = np.argsort(-scores,kind='stable'); keep=[]
    while len(order) and len(keep)<max_det:
        idx=int(order[0]);keep.append(idx)
        rest=order[1:]
        order=rest[box_iou(boxes[idx],boxes[rest])<=limit]
    return np.asarray(keep,dtype=int)


def decode(output, ratio, padding, image_shape):
    out=np.asarray(output)
    if out.ndim!=3 or out.shape[0]!=1 or out.shape[1]!=5:
        raise ValueError('Expected single-class decoded YOLO11 output [1,5,N]')
    pred=out[0].T
    valid=np.isfinite(pred).all(1)&(pred[:,4]>=L['conf'])&(pred[:,4]<=1)&(pred[:,2:4]>0).all(1)
    pred=pred[valid]
    if not len(pred): return []
    boxes=np.c_[pred[:,:2]-pred[:,2:4]/2,pred[:,:2]+pred[:,2:4]/2]
    keep=nms(boxes,pred[:,4]);boxes=boxes[keep].astype(float)
    boxes[:,[0,2]]=(boxes[:,[0,2]]-padding[0])/ratio
    boxes[:,[1,3]]=(boxes[:,[1,3]]-padding[1])/ratio
    h,w=image_shape[:2]
    boxes[:,[0,2]]=np.clip(boxes[:,[0,2]],0,w)
    boxes[:,[1,3]]=np.clip(boxes[:,[1,3]],0,h)
    return [dict(xy=(b[:2]+b[2:])/2,box=b,conf=float(pred[i,4]),source='own')
            for b,i in zip(boxes,keep) if (b[2:]>b[:2]).all()]


def providers_for(device):
    """ONNX Runtime providers for POSE_DEVICE ('cuda' -> GPU first, CPU fallback only listed for unsupported ops)."""
    return ['CUDAExecutionProvider','CPUExecutionProvider'] if device=='cuda' else ['CPUExecutionProvider']


class BallDetector:
    def __init__(self, model_path=None):
        path=Path(DEFAULT_MODEL if model_path is None else model_path)
        if not path.is_file(): raise FileNotFoundError(f'Local ball ONNX missing: {path}')
        import onnxruntime as ort
        opts=ort.SessionOptions();opts.intra_op_num_threads=int(L['threads'])
        device=os.environ.get('POSE_DEVICE')       # same switch as the pose models: one setting for the whole pipeline
        self.session=ort.InferenceSession(str(path),sess_options=opts,providers=providers_for(device))
        if device=='cuda' and 'CUDAExecutionProvider' not in self.session.get_providers():
            raise RuntimeError(f'POSE_DEVICE=cuda but CUDAExecutionProvider is not active (providers: {self.session.get_providers()})')
        inputs=self.session.get_inputs();outputs=self.session.get_outputs()
        expected=[1,3,int(L['imgsz']),int(L['imgsz'])]
        if len(inputs)!=1 or inputs[0].shape!=expected or inputs[0].type!='tensor(float)':
            raise ValueError(f'Ball model input must be float32 {expected}')
        if len(outputs)!=1 or outputs[0].shape[:2]!=[1,5]:
            raise ValueError('Ball model must be the single-class decoded export [1,5,N]')
        self.input_name=inputs[0].name

    def __call__(self, frame):
        tensor,ratio,padding=letterbox(frame)
        output=self.session.run(None,{self.input_name:tensor})[0]
        return decode(output,ratio,padding,frame.shape)


_DETECTORS = {}


def cached_detector(model_path=None):
    """One loaded ball model per process, model file and device (reloading per clip wastes seconds on a server)."""
    key = (str(DEFAULT_MODEL if model_path is None else model_path), os.environ.get('POSE_DEVICE'))
    if key not in _DETECTORS:
        _DETECTORS.clear()
        _DETECTORS[key] = BallDetector(model_path)
    return _DETECTORS[key]


def detect_video(path, model_path=None):
    """Return list[T][candidate] and metadata; missing model yields a reason.

    Caller creates an all-lost aligned track if candidates is None. Decode/read
    failures are explicit errors, never silently resampled to match pose length.
    """
    try:
        detector=cached_detector(model_path)
    except (FileNotFoundError,ImportError) as exc:
        return None,dict(available=False,reason=str(exc),source='own')
    import cv2
    cap=cv2.VideoCapture(str(path))
    if not cap.isOpened(): raise ValueError(f'Cannot open video: {path}')
    frames=[];fps=float(cap.get(cv2.CAP_PROP_FPS))
    try:
        while True:
            ok,frame=cap.read()
            if not ok: break
            frames.append(detector(frame))
    finally: cap.release()
    return frames,dict(available=True,source='own',fps=fps,n_frames=len(frames),
                       model=str(DEFAULT_MODEL if model_path is None else model_path),
                       identity_verified=False,thresholds=THRESHOLDS)
