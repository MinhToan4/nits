r"""Build the BALL labelling set (browser tool) from our own clips.

- 10 'train' clips x 15 frames + 4 held-out clips x 10 frames (held-out clips are NEVER used for training:
  they give an honest recall measurement for the fine-tuned detector).
- frames are spread evenly in time (not only 'hard' frames, so the label set matches real footage), >= 6 frames apart.
- each frame carries SUGGESTED boxes from the two existing detectors (pretrained basketball YOLOX cls0 and YOLO11x
  COCO sports-ball). The human decides; suggestions are NOT labels.
Output: data/label_ball/{images/*.jpg, items.json, label_ball.html}
Open data/label_ball/label_ball.html in Chrome/Edge, label, press 'Tải nhãn (JSON)', then run tools/import_ball_labels.py."""
import csv
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\NITS"); OUT = ROOT / "data" / "label_ball"; (OUT / "images").mkdir(parents=True, exist_ok=True)
HOLDOUT = {"clips/D1/mart570_dribble_protect.mp4", "clips/E2/plos_pone_s001_set_shot.ogv",
           "clips/E4/plos_pone_s006_layup_2leg.ogv", "clips/D1/bball_youth_dribble_01.ogv"}
rows = list(csv.DictReader(open(ROOT / "data/open/clips/MANIFEST.csv", encoding="utf-8")))
seen, clips = set(), []
for r in rows:
    if r["file"] in seen: continue
    seen.add(r["file"]); clips.append(r["file"])
items = []
for rel in clips:
    f = ROOT / "data/open/clips" / rel; hold = ("clips/" + rel) in HOLDOUT
    tag = rel.replace("/", "_"); n_want = 10 if hold else 15
    cap = cv2.VideoCapture(str(f)); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    W, H = int(cap.get(3)), int(cap.get(4))
    idx = np.linspace(int(0.05 * n), int(0.95 * n) - 1, n_want).astype(int)
    b3 = ROOT / "data/pose2/ball3" / f"clips_{tag}.top.npz"; b11 = ROOT / "data/pose2/sens" / f"clips_{tag}.ball.npz"
    top = np.load(b3) if b3.exists() else None; yo = np.load(b11) if b11.exists() else None
    for i in idx:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i)); ok, fr = cap.read()
        if not ok: continue
        name = f"{tag}_{int(i):04d}.jpg"; cv2.imwrite(str(OUT / "images" / name), fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
        cands = []
        if top is not None and i < len(top["top"]):
            sc = float(top["scale"]); o = top["top"][i][:, 1:]; s = o[:, 4] * o[:, 5]
            k = int(np.argmax(s))
            if s[k] >= 0.1:
                cx, cy, w, h = (o[k, :4] / sc); cands.append(dict(x0=float(cx - w / 2), y0=float(cy - h / 2), x1=float(cx + w / 2), y1=float(cy + h / 2), src="YOLOX", score=float(s[k])))
        if yo is not None:
            m = np.where(yo["frame"] == i)[0]
            if len(m):
                j = m[int(np.argmax(yo["conf"][m]))]; x0, y0, x1, y1 = yo["box"][j]
                cands.append(dict(x0=float(x0), y0=float(y0), x1=float(x1), y1=float(y1), src="YOLO11x", score=float(yo["conf"][j])))
        items.append(dict(id=name[:-4], img="images/" + name, w=W, h=H, clip=rel, split="holdout" if hold else "train", frame=int(i), cands=cands))
(OUT / "items.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")

HTML = r"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Gán nhãn bóng</title>
<style>body{font-family:system-ui,Segoe UI,sans-serif;background:#16181d;color:#e8e8ea;margin:0}
#top{padding:8px 14px;background:#20242c;position:sticky;top:0;z-index:2;display:flex;gap:14px;align-items:center;flex-wrap:wrap}
button{background:#3a6df0;color:#fff;border:0;border-radius:6px;padding:7px 12px;cursor:pointer;font-size:14px}button.g{background:#444}
canvas{display:block;margin:8px auto;cursor:crosshair;max-width:100%}.help{font-size:13px;color:#b7bcc7;padding:0 14px 10px}
b{color:#ffd166}.ok{color:#7be495}.no{color:#ff9f6b}</style></head><body>
<div id="top"><span id="prog"></span><span id="info"></span><span id="state"></span>
<button class="g" onclick="go(-1)">&larr; Truoc</button><button onclick="go(1)">Sau &rarr;</button>
<button onclick="save()">Tải nhãn (JSON)</button></div>
<div class="help"><b>Kéo chuột</b> để vẽ khung quanh QUẢ BÓNG (khung sát bóng). <b>1/2</b> = nhận gợi ý (khung vàng). <b>N</b> = không thấy bóng / bóng bị che hơn nửa. <b>X</b> = xóa. <b>Mũi tên / Space</b> = chuyển ảnh. Tự động lưu trong trình duyệt.</div>
<canvas id="c"></canvas>
<script>
const ITEMS=__ITEMS__; let i=0, lab=JSON.parse(localStorage.getItem('ballLab')||'{}'), drag=null, img=new Image(), S=1;
const cv=document.getElementById('c'), cx=cv.getContext('2d');
function load(){const it=ITEMS[i]; img=new Image(); img.onload=draw; img.src=it.img;}
function draw(){const it=ITEMS[i]; S=Math.min(1500,window.innerWidth-40)/it.w; cv.width=it.w*S; cv.height=it.h*S;
 cx.drawImage(img,0,0,cv.width,cv.height);
 it.cands.forEach((c,k)=>{cx.strokeStyle='#ffd166';cx.setLineDash([6,4]);cx.lineWidth=2;cx.strokeRect(c.x0*S,c.y0*S,(c.x1-c.x0)*S,(c.y1-c.y0)*S);
  cx.setLineDash([]);cx.fillStyle='#ffd166';cx.font='bold 15px sans-serif';cx.fillText((k+1)+' '+c.src+' '+c.score.toFixed(2),c.x0*S,Math.max(14,c.y0*S-4));});
 const L=lab[it.id]; if(L&&L.box){const b=L.box;cx.strokeStyle='#ff3b3b';cx.lineWidth=3;cx.strokeRect(b[0]*S,b[1]*S,(b[2]-b[0])*S,(b[3]-b[1])*S);}
 if(drag){cx.strokeStyle='#4dd';cx.lineWidth=2;cx.strokeRect(drag.x0,drag.y0,drag.x1-drag.x0,drag.y1-drag.y0);}
 const n=Object.keys(lab).length;
 document.getElementById('prog').textContent='Ảnh '+(i+1)+'/'+ITEMS.length+'  | đã xử lý '+n;
 document.getElementById('info').textContent=it.clip+' (frame '+it.frame+', '+it.split+')';
 const st=document.getElementById('state'); st.className=L?(L.box?'ok':'no'):''; st.textContent=L?(L.box?'CÓ bóng':'KHÔNG có bóng'):'chưa gán';}
function go(d){i=Math.max(0,Math.min(ITEMS.length-1,i+d)); load();}
function setL(v){lab[ITEMS[i].id]=v; localStorage.setItem('ballLab',JSON.stringify(lab)); draw();}
cv.onmousedown=e=>{const r=cv.getBoundingClientRect();drag={x0:e.clientX-r.left,y0:e.clientY-r.top,x1:e.clientX-r.left,y1:e.clientY-r.top};};
cv.onmousemove=e=>{if(!drag)return;const r=cv.getBoundingClientRect();drag.x1=e.clientX-r.left;drag.y1=e.clientY-r.top;draw();};
cv.onmouseup=e=>{if(!drag)return;const d=drag;drag=null;const x0=Math.min(d.x0,d.x1)/S,x1=Math.max(d.x0,d.x1)/S,y0=Math.min(d.y0,d.y1)/S,y1=Math.max(d.y0,d.y1)/S;
 if(x1-x0>3&&y1-y0>3)setL({box:[x0,y0,x1,y1]}); else draw();};
document.onkeydown=e=>{const it=ITEMS[i];
 if(e.key>='1'&&e.key<='3'){const c=it.cands[+e.key-1]; if(c)setL({box:[c.x0,c.y0,c.x1,c.y1]});}
 else if(e.key==='n'||e.key==='N')setL({box:null});
 else if(e.key==='x'||e.key==='X'){delete lab[it.id];localStorage.setItem('ballLab',JSON.stringify(lab));draw();}
 else if(e.key==='ArrowRight'||e.key===' '){e.preventDefault();go(1);} else if(e.key==='ArrowLeft')go(-1);};
function save(){const out=ITEMS.filter(t=>lab[t.id]).map(t=>({id:t.id,clip:t.clip,split:t.split,frame:t.frame,w:t.w,h:t.h,box:lab[t.id].box}));
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,1)],{type:'application/json'}));a.download='ball_labels.json';a.click();}
window.onresize=draw; load();
</script></body></html>"""
(OUT / "label_ball.html").write_text(HTML.replace("__ITEMS__", json.dumps(items, ensure_ascii=False)), encoding="utf-8")
tr = sum(1 for t in items if t["split"] == "train"); ho = len(items) - tr
print(f"{len(items)} frames ({tr} train, {ho} holdout) from {len(clips)} clips -> {OUT / 'label_ball.html'}")
