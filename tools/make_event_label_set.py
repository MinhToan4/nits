r"""Event labelling set (browser): the user marks, per shot/layup clip, the frames of
  R = RELEASE   (first frame where the ball has fully left the shooting hand)
  T = TAKEOFF   (last frame a foot is still on the floor before both feet are in the air)
  L = LANDING   (first frame a foot touches the floor again after the jump)
Output: data/label_events/{frames/<clip>/NNNN.jpg, clips.json, label_events.html}; the page downloads event_labels.json.
These labels are the ground truth for src/shot_events.py and src/events.py (so far they could not be checked at all)."""
import json
from pathlib import Path

import cv2

ROOT = Path(r"D:\NITS"); OUT = ROOT / "data" / "label_events"
CLIPS = [("plos_s001", "data/open/plos/s001.ogv", "Ném tại chỗ (above-head shot)"),
         ("plos_s002", "data/open/plos/s002.ogv", "Ném móc (hook, 2 chân)"),
         ("plos_s003", "data/open/plos/s003.ogv", "Lên rổ (giậm nhảy 1 chân)"),
         ("plos_s004", "data/open/plos/s004.ogv", "Tip-in"),
         ("plos_s005", "data/open/plos/s005.ogv", "Dunk (úp rổ)"),
         ("plos_s006", "data/open/plos/s006.ogv", "Lên rổ (giậm nhảy 2 chân)"),
         ("plos_s007", "data/open/plos/s007.ogv", "Ném móc (1 chân)"),
         ("plos_s008", "data/open/plos/s008.ogv", "Lên rổ sau khi vượt người"),
         ("plos_s009", "data/open/plos/s009.ogv", "Dẫn bóng rồi nhảy ném"),
         ("clips_E2_bball_youth_shot_05", "data/open/clips/E2/bball_youth_shot_05.ogv", "Ném (trẻ em, ngoài trời)"),
         ("clips_E2_marianna_tolo_freethrow", "data/open/clips/E2/marianna_tolo_freethrow.ogv", "Ném phạt (truyền hình)")]
meta = []
for name, rel, desc in CLIPS:
    d = OUT / "frames" / name; d.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(ROOT / rel)); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); fps = cap.get(cv2.CAP_PROP_FPS); W = int(cap.get(3)); H = int(cap.get(4))
    s = min(1.0, 1100 / W); k = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        if s < 1: fr = cv2.resize(fr, (int(W * s), int(H * s)), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(d / f"{k:04d}.jpg"), fr, [cv2.IMWRITE_JPEG_QUALITY, 80]); k += 1
    meta.append(dict(name=name, n=k, fps=float(fps), orig_w=W, orig_h=H, desc=desc, src=rel))
(OUT / "clips.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
HTML = r"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Đánh dấu sự kiện</title>
<style>body{font-family:system-ui,Segoe UI,sans-serif;background:#16181d;color:#e8e8ea;margin:0}
#top{padding:8px 14px;background:#20242c;position:sticky;top:0;z-index:2;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
button{background:#3a6df0;color:#fff;border:0;border-radius:6px;padding:7px 12px;cursor:pointer;font-size:14px}button.g{background:#444}button.r{background:#d33}button.t{background:#2a9d8f}button.l{background:#b5651d}
select{font-size:14px;padding:5px}#img{display:block;margin:8px auto;max-width:98%}.help{font-size:13px;color:#b7bcc7;padding:2px 14px 6px;line-height:1.5}b{color:#ffd166}
#sl{width:min(900px,90%);margin:4px auto;display:block}.m{font-size:15px}.ok{color:#7be495}</style></head><body>
<div id="top"><select id="sel"></select><span id="info"></span><span class="m" id="marks"></span>
<button class="r" onclick="mark('R')">R = bóng rời tay</button><button class="t" onclick="mark('T')">T = chân rời sàn</button><button class="l" onclick="mark('L')">L = chạm sàn lại</button>
<button class="g" onclick="clr()">Xóa đánh dấu clip này</button><button onclick="save()">Tải nhãn (JSON)</button></div>
<div class="help">Dùng thanh kéo hoặc phím <b>&larr; &rarr;</b> (1 khung), <b>Shift + &larr; &rarr;</b> (5 khung). Bấm <b>R</b>, <b>T</b>, <b>L</b> trên bàn phím hoặc nút để đánh dấu KHUNG HIỆN TẠI. <b>R</b> = khung đầu tiên mà bóng đã rời hoàn toàn khỏi tay ném. <b>T</b> = khung cuối cùng còn ít nhất một chân chạm sàn trước khi cả hai chân rời sàn. <b>L</b> = khung đầu tiên có chân chạm sàn lại sau khi bay. Không thấy rõ thì ước lượng, hoặc để trống. Tự động lưu. Chuyển clip bằng ô chọn phía trên.</div>
<input type="range" id="sl" min="0" max="0" value="0"><img id="img">
<script>
const CL=__CLIPS__; let ci=0, f=0, M=JSON.parse(localStorage.getItem('evLab')||'{}');
const sel=document.getElementById('sel'), sl=document.getElementById('sl'), im=document.getElementById('img');
CL.forEach((c,i)=>{const o=document.createElement('option');o.value=i;o.textContent=(i+1)+'. '+c.name+' - '+c.desc;sel.appendChild(o);});
function pad(n){return String(n).padStart(4,'0');}
function show(){const c=CL[ci]; sl.max=c.n-1; sl.value=f; im.src='frames/'+c.name+'/'+pad(f)+'.jpg';
 const m=M[c.name]||{}; document.getElementById('info').textContent='khung '+f+'/'+(c.n-1)+' ('+(f/c.fps).toFixed(2)+' s)';
 document.getElementById('marks').innerHTML=['R','T','L'].map(k=>k+'='+(m[k]===undefined?'-':'<span class="ok">'+m[k]+'</span>')).join('  ');
 const done=Object.keys(M).filter(k=>M[k].R!==undefined).length; sel.options[ci].textContent=(ci+1)+'. '+c.name+' - '+c.desc+((M[c.name]&&M[c.name].R!==undefined)?'  [đã có R]':'');}
function mark(k){const c=CL[ci]; M[c.name]=M[c.name]||{}; M[c.name][k]=f; localStorage.setItem('evLab',JSON.stringify(M)); show();}
function clr(){delete M[CL[ci].name]; localStorage.setItem('evLab',JSON.stringify(M)); show();}
sel.onchange=()=>{ci=+sel.value;f=0;show();}; sl.oninput=()=>{f=+sl.value;show();};
document.onkeydown=e=>{const c=CL[ci];const s=e.shiftKey?5:1; if(e.key==='ArrowRight'){f=Math.min(c.n-1,f+s);show();e.preventDefault();}else if(e.key==='ArrowLeft'){f=Math.max(0,f-s);show();e.preventDefault();}
 else if(e.key==='r'||e.key==='R')mark('R'); else if(e.key==='t'||e.key==='T')mark('T'); else if(e.key==='l'||e.key==='L')mark('L');};
function save(){const out=CL.filter(c=>M[c.name]).map(c=>({clip:c.name,src:c.src,fps:c.fps,n_frames:c.n,release:M[c.name].R,takeoff:M[c.name].T,landing:M[c.name].L}));
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,1)],{type:'application/json'}));a.download='event_labels.json';a.click();}
show();
</script></body></html>"""
(OUT / "label_events.html").write_text(HTML.replace("__CLIPS__", json.dumps(meta, ensure_ascii=False)), encoding="utf-8")
print(len(meta), "clips,", sum(m["n"] for m in meta), "frames ->", OUT / "label_events.html")
