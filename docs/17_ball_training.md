# Ball detector training và đánh giá offline

Chưa train model mới trong phiên này: sandbox không mạng/GPU. Không sử dụng
weights từ `external/`. Script mới dùng Ultralytics trên Colab do người dùng chạy;
model đã train và ONNX export **chưa được kiểm chứng thực nghiệm** ở đây.

## Dataset người dùng chuẩn bị

Theo `external/AI-Basketball-Shot-Detection-Tracker/config.yaml`, hai lựa chọn:

* [hoops-chrie-ivyrc v3](https://universe.roboflow.com/robocon-qchql/hoops-chrie-ivyrc/dataset/3), khoảng 1300 ảnh theo config.
* [basketball-lhqoe v1](https://universe.roboflow.com/034-ganesh-kumar-m-v-cs-r2lwe/basketball-lhqoe/dataset/1), khoảng 300 ảnh theo config.

**Người dùng phải kiểm tra licence trên trang dataset trước khi download/sử dụng**,
bao gồm quyền train và phân phối weights. Phiên này không truy cập các trang đó.
Licence code của repo không quyết định licence dataset. Kiểm tra cả điều khoản
Ultralytics/model trước triển khai; phiên này không xác minh điều khoản online.

Export YOLO detection format, đặt tại `data/datasets/<name>/`:

```text
data.yaml
train/images/*  train/labels/*.txt
valid/images/*  valid/labels/*.txt
test/images/*   test/labels/*.txt
```

Class IDs bắt buộc: `0 Basketball`, `1 Basketball Hoop`, optional `2 Player`.
Đổi tên **và remap labels** nếu export có order khác; đổi tên đơn thuần là sai.
Ảnh âm tính có `.txt` rỗng, không được âm thầm coi missing label là negative.
Script kiểm tra readable images, đủ splits/labels, class IDs, finite boxes,
normalised bounds, đường dẫn trong dataset root, exact-byte duplicates giữa
splits. Không execute YAML download stanza. Cần tự kiểm tra near duplicates và
chia theo **video/source recording**, không chia ngẫu nhiên các frame liên tiếp.

```powershell
Set-Location D:\NITS
.\.venv\Scripts\python tools\colab_train_ball.py --dataset data\datasets\basketball --validate-only
```

Đổi `basketball` thành tên thật. `--validate-only` không import Ultralytics, không
load/download model. Settings/provenance nằm trong
`src/rules/ball_training_thresholds.yaml`; tất cả đều **heuristic - needs calibration**.

## Colab pipeline qua tools/colab.py

Các lệnh dưới đây để **người dùng chạy khi đã có dataset và mạng**, không được
thực thi trong sandbox offline. CLI syntax được đối chiếu với package local.
Không gọi `colab.exe` và không thay đổi Windows App Control.

Tạo payload bằng allowlist (không kèm `external`, credentials hay weights):

```powershell
@'
from pathlib import Path
import zipfile
root=Path('D:/NITS')
dataset=root/'data/datasets/basketball'
files=[root/'tools/colab_train_ball.py', root/'src/rules/ball_training_thresholds.yaml']
files += [p for p in dataset.rglob('*') if p.is_file()]
files += [p for p in (root/'data/open').rglob('*') if p.suffix.lower() in {'.ogv','.mp4','.mov'}]
output=root/'data/pose2/ball_overlays/ball_training_payload.zip'
with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as z:
    for p in files: z.write(p,p.relative_to(root))
print(output)
'@ | .\.venv\Scripts\python -

$ballColabPython = 'D:\NITS\tools\colabenv\Scripts\python.exe'
& $ballColabPython tools\colab.py new --gpu T4 -s nits-ball
& $ballColabPython tools\colab.py upload -s nits-ball data\pose2\ball_overlays\ball_training_payload.zip /content/ball_training_payload.zip
& $ballColabPython tools\colab.py install -s nits-ball ultralytics onnx onnxslim opencv-python-headless PyYAML
@'
from pathlib import Path
import zipfile, subprocess, sys
with zipfile.ZipFile('/content/ball_training_payload.zip') as z:
    dest=Path('/content/nits').resolve()
    for item in z.infolist():
        if not (dest/item.filename).resolve().is_relative_to(dest):
            raise ValueError('Payload path traversal')
    z.extractall(dest)
subprocess.run([sys.executable,'/content/nits/tools/colab_train_ball.py',
    '--dataset','/content/nits/data/datasets/basketball',
    '--settings','/content/nits/src/rules/ball_training_thresholds.yaml',
    '--clips','/content/nits/data/open','--output','/content/ball_training'],check=True)
'@ | & $ballColabPython tools\colab.py exec -s nits-ball --timeout 14400
& $ballColabPython tools\colab.py download -s nits-ball /content/ball_training/small_artifacts.zip data\pose2\ball_overlays\small_artifacts.zip
& $ballColabPython tools\colab.py download -s nits-ball /content/ball_training/best.onnx data\pose2\ball_overlays\best.onnx
& $ballColabPython tools\colab.py download -s nits-ball /content/ball_training_results.zip data\pose2\ball_overlays\ball_training_results.zip
& $ballColabPython tools\colab.py stop -s nits-ball
```

Nếu CLI yêu cầu login, hoàn thành flow hiện có của CLI. Không in/copy token vào
log. Nếu mất VM, phần base64 giữa `SMALL_ARTIFACTS_B64_START/END` khôi phục zip
báo cáo nhỏ; **không** chứa ONNX lớn. Download ONNX/full zip trước khi stop.
Các lệnh là sequential: khi một bước lỗi, sửa lỗi đó trước khi chạy bước tiếp.

Train mặc định YOLO11s, optional `--model yolov8s.pt` / `yolov8n.pt` / `yolo11n.pt`.
imgsz 960, 100 epochs, batch 8, mosaic 1.0, close_mosaic 10 epochs, scale 0.5,
hsv 0.015/0.5/0.4, translate 0.1, rotation 5°, fliplr 0.5, mixup 0.0. Đây là
khởi điểm engineering, chưa tối ưu. Blur nhỏ/motion blur trong tập train phải
được thu thập/annotate thật; settings này **không** bảo đảm model học được blur.
GPU OOM: giảm batch trong YAML (giữ provenance heuristic), không đổi metric để
làm kết quả đẹp. Script lưu version Ultralytics và toàn bộ settings vào report.

## Đọc kết quả cho đúng

* `val_map`, `test_map`: Ultralytics mAP50/mAP50-95, precision/recall trên labels
  dataset; threshold PR sweep 0.001, khác score cutoff dùng cho coverage.
* `before`/`after`: trên **mọi frame decode được của mọi own clip**, số frame có
  ít nhất một ball detection score >=0.10 / tổng số frame. Đây là cùng **raw
  candidate coverage** trong doc16. Baseline official `yolo11x.pt`, COCO class 32,
  imgsz 1280 (protocol cache cũ); fine-tuned class 0, imgsz 960. Có thêm
  `before_matched_resolution` tại 960 để tách ảnh hưởng độ phân giải.
* Đây chỉ là proxy “ball-present/ball-visible-frame rate”, **không phải true
  ball visibility recall**, không mAP và không accuracy. Bóng người khác/false
  positive vẫn tăng rate. Muốn true visible-frame recall cần labels visibility.
* Own-clips mAP cần annotate thủ công own frames thành một YOLO folder khác,
  cùng class order, có `data.yaml` trỏ `val` vào ảnh đã annotate, rồi thêm
  `--own-labels /content/nits/data/datasets/own_manual`. Bundle folder đó vào zip.
  Không có labels thì `own_map.status=unknown` với lý do; không bịa mAP.
* Sparse NPZ trước/sau được giữ trong full zip. Coverage raw không tương đương
  accepted detected/interpolated track. Chạy lại tracker/overlays sau khi adapter
  mapping class0 detections về own clip ID; không tự load model mới trong rules.
* PLOS aliases trong `data/open/clips` trùng clip gốc; đánh giá per clip được,
  nhưng không cộng chúng như các thử nghiệm độc lập.

## Optional pseudolabels: self-training

```powershell
.\.venv\Scripts\python tools\make_pseudolabels.py --output data\datasets\SELF_TRAINING_ball --dry-run
.\.venv\Scripts\python tools\make_pseudolabels.py --output data\datasets\SELF_TRAINING_ball --exclude-clips plos_s009.ogv clips_E3_plos_pone_s009_jump_shot.ogv
```

Hai detector phải **mỗi detector score >=0.5**, box IoU >=0.5, tâm bóng cách cổ
tay có pose confidence >=0.3 không quá 0.65 torso; lấy mỗi 5 frames. Đánh dấu
`SELF_TRAINING_NOT_GROUND_TRUTH`, deduplicate decoded pixel hash, lưu manifest.
Không tự thêm vào dataset. **Review từng ảnh và annotate mọi hoop/player** trước
train multiclass: chỉ ball box tự sinh khiến hoop/player không gán nhãn trở thành
false background. Hai detector có thể cùng sai; proximity không chứng minh contact.
Không dùng vào val/test. Exclude **mọi alias cùng video** của held-out clips;
guard exact duplicates không thể phát hiện mọi near duplicate hay cùng recording.

Sau review mới thêm `--append-pseudo-train /content/nits/data/datasets/SELF_TRAINING_ball/images`
vào lệnh train (và bundle folder). Script chỉ append vào train, kiểm tra exact
byte leakage với val/test; không tự đổi splits. Cần giữ một run không pseudo
để so sánh hiệu quả self-training bằng cùng valid/test thủ công.
