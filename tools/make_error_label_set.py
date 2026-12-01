r"""Error-segment labelling set (browser). Cuts short windows out of the 4 long tutorial videos (data/tutorials_long) around the
catalogue's verified correct/incorrect segments; the USER judges each window (the catalogue hint is hidden behind a button).
Output: data/label_errors/{frames/<id>/*.jpg, items.json, label_errors.html}; data/error_clips/<id>.mp4 (full-res cut for later pose analysis;
YouTube-derived => research only). The page downloads error_labels.json."""
import json
from pathlib import Path

import cv2

ROOT = Path(r"D:\NITS"); OUT = ROOT / "data" / "label_errors"; CLIPS = ROOT / "data" / "error_clips"
OUT.mkdir(parents=True, exist_ok=True); CLIPS.mkdir(parents=True, exist_ok=True)
cat = json.loads((ROOT / "data/tutorial_catalog.json").read_text(encoding="utf-8"))
sec = lambda t: (lambda p: p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2])([int(x) for x in t.split(":")])
WIN = 6.0; items = []
for idx in (0, 1, 9, 10):
    video = ROOT / "data/tutorials_long" / f"t{idx:02d}.mp4"; cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0; W = int(cap.get(3)); H = int(cap.get(4)); step = max(1, round(fps / 12))
    for k, s in enumerate(cat[idx]["segs"]):
        a, b = sec(s["a"]), sec(s["b"])
        for j, frac in enumerate((0.25, 0.70)):
            t0 = a + frac * max(0.0, (b - a) - WIN)
            cid = f"t{idx:02d}_s{k}_{j}"; fdir = OUT / "frames" / cid; fdir.mkdir(parents=True, exist_ok=True)
            cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000); n = int(WIN * fps)
            vw = cv2.VideoWriter(str(CLIPS / f"{cid}.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H)); saved = 0
            for f in range(n):
                ok, fr = cap.read()
                if not ok: break
                vw.write(fr)
                if f % step == 0:
                    sm = cv2.resize(fr, (640, int(H * 640 / W)), interpolation=cv2.INTER_AREA)
                    cv2.imwrite(str(fdir / f"{saved:03d}.jpg"), sm, [cv2.IMWRITE_JPEG_QUALITY, 72]); saved += 1
            vw.release()
            items.append(dict(id=cid, video=f"t{idx:02d}", title=cat[idx]["title"], t0=round(t0, 1), n=saved, fps=fps / step,
                              hint_kind=s["kind"], hint_verified=s["v"], hint_note=s["note"], hint_range=f"{s['a']}-{s['b']}"))
(OUT / "items.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
HTML = r"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Gán nhãn lỗi kỹ thuật</title>
<style>body{font-family:system-ui,Segoe UI,sans-serif;background:#16181d;color:#e8e8ea;margin:0}
#top{padding:8px 14px;background:#20242c;position:sticky;top:0;z-index:3;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
button{background:#3a6df0;color:#fff;border:0;border-radius:6px;padding:7px 12px;cursor:pointer;font-size:14px}button.g{background:#444}
#wrap{display:flex;gap:16px;padding:10px 16px;flex-wrap:wrap}#left{flex:1 1 560px}#right{flex:1 1 380px;font-size:14px;line-height:1.5}
img{max-width:100%;border-radius:6px;background:#000}fieldset{border:1px solid #444;border-radius:8px;margin:0 0 10px;padding:8px 12px}legend{color:#ffd166}
label{display:block;cursor:pointer}.hint{background:#2a2f3a;border-radius:6px;padding:8px;margin-top:6px;display:none}.ok{color:#7be495}b{color:#ffd166}
select,textarea{background:#20242c;color:#e8e8ea;border:1px solid #555;border-radius:4px;font-size:14px;width:100%}</style></head><body>
<div id="top"><span id="prog"></span><button class="g" onclick="go(-1)">&larr; Truoc</button><button onclick="go(1)">Sau &rarr;</button>
<button onclick="play()">&#9654;/&#10074;&#10074; (Space)</button><button class="g" onclick="spd()">Tốc độ: <span id="sp">1x</span></button><button onclick="save()">Tải nhãn (JSON)</button></div>
<div id="wrap"><div id="left"><img id="im"><div id="meta" style="color:#b7bcc7;font-size:13px;margin-top:6px"></div></div>
<div id="right">
<fieldset><legend>1. Có thấy rõ MỘT người (toàn thân) đang làm động tác không?</legend><label><input type="radio" name="u" value="1"> Có, thấy rõ</label><label><input type="radio" name="u" value="0"> Không (chỉ thấy người nói chuyện, cắt cảnh, che khuất...) - bỏ qua đoạn này</label></fieldset>
<fieldset><legend>2. Động tác đang làm</legend><select id="act"><option value="">-- chọn --</option><option>E2 Ném 1 tay tại chỗ</option><option>E3 Nhảy ném</option><option>G3 Trượt ngang phòng thủ</option><option>I1 Tư thế phòng thủ (đứng yên)</option><option>Khác / không rõ</option></select></fieldset>
<fieldset><legend>3. Kỹ thuật trong đoạn này</legend><label><input type="radio" name="v" value="dung"> ĐÚNG</label><label><input type="radio" name="v" value="sai"> SAI (có lỗi)</label><label><input type="radio" name="v" value="khong_chac"> KHÔNG CHẮC</label></fieldset>
<fieldset><legend>4. Nếu SAI: lỗi nào (chọn nhiều được)</legend><div id="errs"></div><textarea id="note" rows="2" placeholder="Ghi chú / lỗi khác (tùy chọn)"></textarea></fieldset>
<button class="g" onclick="hint()">Xem gợi ý của danh mục (có thể SAI, chỉ xem sau khi đã chọn)</button><div class="hint" id="hint"></div>
</div></div>
<script>
const IT=__ITEMS__; const ERR=["Khuỷu tay mở ra ngoài","Khuỷu tay thấp / bóng ngang ngực","Chân sai (chân đối bên tay ném ở trước)","Tay phụ đẩy bóng / ngón cái bật","Thiếu vòng cung (đẩy phẳng) / kéo bóng ra sau đầu","Ra bóng muộn / dừng ở đỉnh / đứt chuỗi động tác","Mất thăng bằng / ngả người","Đứng quá cao (gối gần thẳng)","Bắt chéo chân khi trượt","Nhấp nhô lên xuống mỗi bước","Chân lao nhao, không đẩy (choppy)","Xoay hông sớm / gối cụp vào trong","Không thấy lỗi nào rõ","Lỗi khác (ghi chú)"];
let i=0,fr=0,playing=true,speed=1,timer=null,L=JSON.parse(localStorage.getItem('errLab')||'{}');
document.getElementById('errs').innerHTML=ERR.map((e,k)=>'<label><input type="checkbox" name="e" value="'+k+'"> '+e+'</label>').join('');
function pad(n){return String(n).padStart(3,'0');}
function showFrame(){const it=IT[i]; document.getElementById('im').src='frames/'+it.id+'/'+pad(fr)+'.jpg';}
function tick(){const it=IT[i]; if(playing){fr=(fr+1)%it.n; showFrame();} timer=setTimeout(tick,1000/(it.fps*speed));}
function play(){playing=!playing;} function spd(){speed=speed===1?0.5:(speed===0.5?0.25:1); document.getElementById('sp').textContent=speed+'x';}
function load(){const it=IT[i]; fr=0; showFrame(); const d=L[it.id]||{};
 document.querySelectorAll('input[name=u]').forEach(r=>r.checked=(d.u===r.value)); document.querySelectorAll('input[name=v]').forEach(r=>r.checked=(d.v===r.value));
 document.getElementById('act').value=d.act||''; document.getElementById('note').value=d.note||''; document.querySelectorAll('input[name=e]').forEach(c=>c.checked=(d.e||[]).includes(+c.value));
 document.getElementById('hint').style.display='none'; document.getElementById('hint').innerHTML='<b>'+it.hint_kind.toUpperCase()+'</b> ('+it.hint_range+', độ tin cậy: '+it.hint_verified+')<br>'+it.hint_note+'<br><i>'+it.title+'</i>';
 document.getElementById('meta').textContent=it.id+'  |  video '+it.video+'  |  '+it.title.slice(0,60); upd();}
function cur(){const g=n=>{const r=document.querySelector('input[name='+n+']:checked');return r?r.value:null;};
 return {u:g('u'),v:g('v'),act:document.getElementById('act').value,note:document.getElementById('note').value,e:[...document.querySelectorAll('input[name=e]:checked')].map(c=>+c.value)};}
function store(){const it=IT[i]; L[it.id]=cur(); localStorage.setItem('errLab',JSON.stringify(L)); upd();}
function upd(){const n=Object.keys(L).filter(k=>L[k].u!==null).length; document.getElementById('prog').textContent='Đoạn '+(i+1)+'/'+IT.length+'  | đã xử lý '+n;}
function go(d){store(); i=Math.max(0,Math.min(IT.length-1,i+d)); load();}
function hint(){document.getElementById('hint').style.display='block';}
document.addEventListener('change',store); document.getElementById('note').addEventListener('input',store);
document.onkeydown=e=>{if(e.target.tagName==='TEXTAREA'||e.target.tagName==='SELECT')return; if(e.key===' '){e.preventDefault();play();} else if(e.key==='ArrowRight')go(1); else if(e.key==='ArrowLeft')go(-1);};
function save(){store(); const out=IT.filter(t=>L[t.id]&&L[t.id].u!==null).map(t=>({id:t.id,video:t.video,t0:t.t0,usable:L[t.id].u==='1',action:L[t.id].act,verdict:L[t.id].v,errors:L[t.id].e.map(k=>ERR[k]),note:L[t.id].note,catalogue_hint:t.hint_kind}));
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,1)],{type:'application/json'}));a.download='error_labels.json';a.click();}
load(); tick();
</script></body></html>"""
(OUT / "label_errors.html").write_text(HTML.replace("__ITEMS__", json.dumps(items, ensure_ascii=False)), encoding="utf-8")
print(len(items), "windows ->", OUT / "label_errors.html")
