"""Extract COCO-17 keypoints (rtmlib RTMPose, CPU) for the 9 CC-BY PLOS ONE clips -> data/open/plos/sXXX_pose.npz"""
import glob, time, cv2, numpy as np
from rtmlib import Body
body = Body(mode='balanced', to_openpose=False, backend='onnxruntime', device='cpu')
for f in sorted(glob.glob(r"D:\NITS\data\open\plos\s00?.ogv")):
    cap = cv2.VideoCapture(f); fps = cap.get(5); K=[]; S=[]; t0=time.time()
    while True:
        ok, fr = cap.read()
        if not ok: break
        h, w = fr.shape[:2]; sc = 960 / w
        k, s = body(cv2.resize(fr, (960, int(h*sc))))
        if len(k):
            i = int(np.argmax(s.mean(1))); K.append(k[i]/sc); S.append(s[i])
        else:
            K.append(np.full((17,2), np.nan)); S.append(np.zeros(17))
    out = f.replace(".ogv", "_pose.npz")
    np.savez(out, kp2d=np.array(K), conf=np.array(S), fps=fps, width=w, height=h, source="PLOS ONE 2015 doi:10.1371/journal.pone.0128885 CC BY 4.0")
    print(out.split("\\")[-1], len(K), "frames", "%.0fs" % (time.time()-t0), flush=True)
