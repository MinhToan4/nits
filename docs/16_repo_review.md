# Review bốn repo: ý tưởng cho ball tracking

Đọc tĩnh bản clone tại `external/`, ngày 2026-11-30. Không import/chạy mã ngoài,
không mở weights `.pt/.pb/.onnx`, không truy cập mạng. Các nhận xét dưới đây là
kiểm chứng **source**, không phải kiểm chứng thực nghiệm hay tư vấn pháp lý.
Code mới trong NITS tự viết; không chép implementation từ repo nào.

## chonyy / AI-basketball-analysis

Nguồn: [README](../external/AI-basketball-analysis/README.md),
[LICENSE](../external/AI-basketball-analysis/LICENSE),
[utils.py](../external/AI-basketball-analysis/src/utils.py),
[app_helper.py](../external/AI-basketball-analysis/src/app_helper.py).

* Licence thực tế: OpenPose, academic/non-profit **noncommercial research only**.
  Badge MIT trong README mâu thuẫn LICENSE; không coi badge là quyền sử dụng.
* Flask upload/API, TensorFlow object detection và OpenPose. README nói Faster R-CNN
  COCO; code dùng class 1 = basketball, 2 = rim, không phải COCO class IDs. Không
  xác minh được dữ liệu fine-tune hay provenance weights từ phần source đã đọc.
* Detection score >0.5. Bỏ bóng cách đầu <=30 px (dễ bỏ bóng đang chuẩn bị ném).
  Khoảng cách bóng–cổ tay phải <120 px coi như held; không chuẩn hoá kích thước
  người, không dùng confidence cổ tay. Chọn người đầu tiên, tay phải cố định.
* Khi bóng lên trên hoop_height thì bắt đầu shooting. Hai điểm đầu dùng tính góc
  so với ngang, gập về <=90°. Đây **không** phải phát hiện release theo contact.
  Bóng xuống gần vành (30 px) và cách điểm cũ <100 px: tâm x trong box vành thì
  score, ngoài thì miss. Quỹ đạo fit bậc hai y(x) bằng curve_fit để vẽ; không có
  tracker/Kalman đã thực thi (SORT nằm trong future plans).
* Elbow/knee angle = arccos hai vector, lấy min khi held, lấy trung bình các lần.
  Không có cơ sở giáo trình cho các pixel gates. `4/fps` ở thời gian held phụ
  thuộc giả định sampling, không thể dùng như thời gian chuẩn nếu đổi loop.
* Dễ false positive từ đầu người, camera/scale, nhiều người/bóng, and missing
  detections. Không thấy test set, annotation, uncertainty hay accuracy protocol.

## ajaykaarthic / ShotSense

Nguồn: [README](../external/ShotSense/README.md),
[predict_shot.py](../external/ShotSense/predict_shot.py).
Không thấy licence file: **all rights reserved, ideas only**.

* MediaPipe Pose (detection/tracking confidence 0.5), atan2 ba điểm thành góc
  0–180°. Không có ball/hoop detector, dataset bóng, trajectory hay release event.
* Elbow trái 45–60° -> “perfect”, 60–90° -> “good”, >120° -> yêu cầu 45°.
  Code không căn phase ném và không đo bóng vào rổ; không có bằng chứng rằng
  những khoảng này dự đoán make. Không nhập các ngưỡng này vào rules NITS.
* Có code kế thừa workout pushup/squat: knee 90–160° thành progress, form >160°,
  squat >169°, pushup shoulder >40°; deque 250 majority-vote cho classifier helper.
  Những helper đó không chứng minh pipeline basketball được train hay validate.
* Phù hợp ý tưởng feedback góc theo phase + smoothing; NITS đã có kỹ thuật tốt
  hơn: NaN/confidence/view gates, torso-normalisation, citations và unknown.

## faizancodes / NBA-Pose-Estimation-Analysis

Nguồn: [README](../external/NBA-Pose-Estimation-Analysis/README.md),
`NBA Pose Estimation Research.ipynb` (chỉ parse JSON cells, không execute).
Không thấy licence file: không mặc định quyền sao chép. README nói code derived
from learnopencv/OpenPose; dependency/provenance cần kiểm tra trước tái sử dụng.

* OpenCV DNN Caffe MPI pose 15 điểm, ảnh tĩnh NBA. Lấy heatmap argmax mỗi joint,
  threshold được đổi thủ công 0.1/0.2/0.3/0.4 theo ảnh; resize network input
  và rescale về image. Không phải confidence calibration trên test set.
* `calculateAngle` dùng atan2, tuỳ ảnh `inverse` lấy 360-angle. Các điểm focus
  thay đổi (ví dụ [2,3,4] so với [2,3,7]); không phải cùng một elbow measurement
  cho mọi ví dụ. Có index/reorder giả định đủ ba keypoints, dễ lỗi khi occlusion.
* Không ball/hoop classes/dataset, không tracking, release, shot/make classifier
  hoặc báo cáo accuracy định lượng. Screenshot không phải validation.

## avishah3 / AI-Basketball-Shot-Detection-Tracker

Nguồn: [README](../external/AI-Basketball-Shot-Detection-Tracker/README.md),
[config](../external/AI-Basketball-Shot-Detection-Tracker/config.yaml),
[training](../external/AI-Basketball-Shot-Detection-Tracker/main.py),
[shot detector](../external/AI-Basketball-Shot-Detection-Tracker/shot_detector.py),
[helpers](../external/AI-Basketball-Shot-Detection-Tracker/utils.py).
Không thấy licence file: **all rights reserved, ideas only**, không dùng best.pt.

* YOLOv8n fine-tune 100 epochs, imgsz 640; config classes Basketball / Basketball
  Hoop. Hai lựa chọn Roboflow trong config: `robocon-qchql/hoops-chrie-ivyrc` v3
  (~1300 images) hoặc `034-ganesh-kumar-m-v-cs-r2lwe/basketball-lhqoe` v1 (~300).
  Số ảnh là mô tả config, không xác minh bản dataset/licence trên mạng.
* Ball confidence >0.3, hoặc >0.15 trong vùng gần hoop; hoop >0.5. Gần hoop:
  ±1 box width, từ -1 đến +0.5 box height. Là heuristic để giữ bóng nhỏ gần rổ.
* Ball cleaning: bỏ displacement >4 lần đường chéo box cũ trong <5 frames;
  aspect ratio >1.4; bỏ điểm cũ >30 frames. Hoop: displacement >0.5 diagonal
  trong <5 frames; aspect >1.3; giữ 25 điểm. Phụ thuộc FPS/pixel size, dễ loại
  bóng motion-blur hoặc vành có perspective. Không giữ explicit lost status.
* Attempt: bóng ở vùng ±4 hoop widths, -2 đến -0.5 hoop heights, sau đó xuống
  dưới +0.5 hoop height; kiểm tra/reset mỗi 10 frames. Không yêu cầu hướng xuống
  liên tục, không timeout chắc chắn, không wrist release hay pose-angle logic.
* “Regression”: thực tế polyfit degree 1 trên **hai** điểm straddle rim top
  (center_y -0.5 height), không phải fit toàn quỹ đạo. Dự đoán x tại rim; trong
  ±0.4 hoop width **hoặc thêm 10 px rebound buffer** đều được tính make.
  Near-rim projection không chứng minh bóng đi xuyên vành trong 3D.
* README tự báo score accuracy 95%, shot accuracy 97%; không có labelled test
  set, denominator, confusion matrix hay procedure để tái lập trong source.
  **Unverified claims**, không chuyển thành accuracy NITS. README cũng giới hạn
  một bóng/một rổ, outdoor phone ground camera.

## Idea -> áp dụng ở NITS

| Idea | Applicable? | Where | Effort |
|---|---|---|---|
| Basketball-specific ball+hoop fine-tune | Có, ưu tiên cao; dataset licence do người dùng kiểm tra | `tools/colab_train_ball.py`, doc 17 | vừa + GPU user |
| Temporal speed/shape cleaning | Có, đổi sang torso/second, explicit rejection | `src/ball_track.py` | vừa |
| Constant-velocity prediction + bounded gaps | Có; tự thiết kế, không copy repo | `src/ball_track.py` | vừa |
| Held prior từ wrist distance | Có như prior mềm; không bắt bóng bay phải gần tay | ball tracker, shot events | vừa |
| Stationary hoop/ball cleanup | Có cho wall-sign false positive; camera cố định | ball tracker | vừa |
| Rim crossing / local line fit | Có dưới tên projected crossing, uncertainty rõ | `src/shot_events.py` | vừa |
| Release = hai điểm trên hoop | Không: không đo contact departure | thay bằng sustained wrist separation | vừa |
| Elbow “perfect” 45° | Không, không có giáo trình/phase support | giữ unchecked khi không đo được | thấp |
| Pixel thresholds / two-point make certainty | Không port; scale/FPS/depth dependent | YAML heuristic + unknown | vừa |
| General SORT/multi-object | Chưa cần với single subject; multiple balls vẫn ambiguous | future detector phase | cao |

## Baseline trước thay đổi

`python tools/tier_audit.py docs/12_traceability_v2.csv`:

```text
downgrades: {'key not declared for action -> UNKNOWN_R': 15, 'tier B -> UNKNOWN_B': 43, 'tier R -> UNKNOWN_R': 82, 'tier H -> UNKNOWN_H': 1}
corrected status: {'PROXY': 195, 'UNKNOWN_B': 123, 'UNKNOWN_H': 60, 'UNKNOWN_R': 200, 'NOT_IN_TEXTBOOK': 1}
observable=576 faithful-after-tier-correction=195 FIDELITY=33.9%
by group: {'A': '41/73', 'B': '4/27', 'C': '20/111', 'D': '6/25', 'E': '50/192', 'F': '0/27', 'G': '39/52', 'H': '8/32', 'I': '27/37'}
```

Full suite baseline: **636 passed, 2 skipped**. Mechanical audit có 579 CSV rows,
khác audit 289 items gốc (một mục có thể tách thành nhiều rows); không tráo hai
denominator. Mục tiêu >=90% chưa đạt; thêm sensor không tự động đạt mục tiêu.
