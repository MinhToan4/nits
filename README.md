# NITS – Hệ thống chấm kỹ thuật bóng rổ từ video

**Đầu vào:** một đoạn video ngắn làm một động tác bóng rổ.
**Đầu ra:** `ĐÚNG` / `SAI` / `KHÔNG ĐỦ DỮ LIỆU`, kèm lỗi cụ thể (mã lỗi, khung hình, giá trị đo, ngưỡng, dòng giáo trình) và mức bằng chứng.

Tiêu chí lấy từ giáo trình *BG Bóng rổ BAS 1107*, chương 2 (kỹ thuật): mục "phân tích kỹ thuật" là tiêu chí đúng, mục "những sai lầm thường mắc" là nhãn lỗi.

## Mục lục

1. [Tổng quan](#1-tổng-quan)
2. [Kiến trúc](#2-kiến-trúc)
3. [Cài đặt](#3-cài-đặt)
4. [Cách dùng](#4-cách-dùng)
   - [Máy chủ và ứng dụng](#41-máy-chủ-chạy-gpu-và-giao-diện-web)
5. [Định dạng kết quả](#5-định-dạng-kết-quả)
6. [Các động tác được hỗ trợ](#6-các-động-tác-được-hỗ-trợ)
7. [Đánh giá và kết quả đo được](#7-đánh-giá-và-kết-quả-đo-được)
8. [Nguyên tắc thiết kế](#8-nguyên-tắc-thiết-kế)
9. [Giới hạn và điều chưa biết](#9-giới-hạn-và-điều-chưa-biết)
10. [Cấu trúc repo](#10-cấu-trúc-repo)
11. [Chạy nặng trên Colab](#11-chạy-nặng-trên-colab)
12. [Lộ trình](#12-lộ-trình)
13. [Nguồn thành phần và dữ liệu](#13-nguồn-thành-phần-và-dữ-liệu)

---

## 1. Tổng quan

Không có bộ dữ liệu công khai nào gán nhãn "đúng/sai kỹ thuật" bóng rổ. Vì vậy dự án không huấn luyện một bộ phân loại hộp đen, mà dùng cách **bộ quy tắc có thể kiểm chứng**:

1. Lấy khung xương 2D của người tập từ video.
2. Tính các đại lượng đo được (góc khuỷu, độ rộng chân, độ cao khuỷu so với vai, thời điểm so với đỉnh nhảy…).
3. So với ngưỡng lấy từ giáo trình (hoặc đánh dấu rõ là ước lượng cần hiệu chỉnh).
4. Trả kết quả kèm bằng chứng và phần **chưa kiểm tra được**, để người dùng biết kết luận dựa trên bao nhiêu tiêu chí.

Mô hình học máy chỉ dùng cho phần "nhìn": khung xương (RTMPose) và phát hiện bóng (YOLO11s tinh chỉnh).

## 2. Kiến trúc

```
                ┌──────────── người dùng khai: tay ném, camera thẳng, một người ────────────┐
                ▼                                                                            │
video ─► khung xương (RTMPose, Halpe26) ─► theo dõi một người (chọn theo chuyển động)        │
                                         │                                                   │
                                         ├─► dò bóng (YOLO11s) ─► theo dõi bóng ─► sự kiện ──┤
                                         │      (chân rời sàn, tiếp đất, bóng rời tay)       │
                                         ▼                                                   ▼
                                  cắt đoạn động tác ─► bộ quy tắc giáo trình (54 động tác) ─► phán quyết
```

| Tầng | Vai trò | Mã nguồn |
|---|---|---|
| Khung xương | RTMPose (Halpe26: 17 khớp COCO + đầu, cổ, hông, mũi chân, gót) qua onnxruntime | `src/pose_track.py` |
| Chọn người | Chọn một người theo chuyển động, bỏ qua người đứng yên và hình trên tường | `src/pose_track.py` |
| Dò bóng | YOLO11s một lớp `Basketball`, xuất ONNX | `src/ball_detect.py` |
| Theo dõi bóng | Gộp ứng viên, loại bóng tĩnh, nối quãng ngắn, đánh dấu `detected/bridged/lost` | `src/ball_track.py` |
| Sự kiện | Chân rời sàn, tiếp đất, bóng rời tay (ước từ khung xương và bóng) | `src/events.py`, `src/shot_events.py` |
| Đoạn động tác | Tự chọn đoạn quanh đỉnh nhảy / đỉnh cổ tay trước khi kiểm tra | `src/action_window.py` |
| Ngữ cảnh người dùng | Bốn câu hỏi đơn giản thay cho điều mô hình không tự khẳng định được | `src/user_context.py` |
| Bộ quy tắc | 54 động tác, ngưỡng YAML, chính sách phán quyết | `src/rules/` |
| Điểm vào | Video → khung xương → bóng → sự kiện → quy tắc → điểm → gợi ý | `src/judge_video.py` |
| Chấm điểm | Điểm theo tiêu chí giáo trình, độ phủ, khoảng điểm; ngưỡng/trọng số trong `src/rules/score_weights.yaml` | `src/scoring.py` |
| Phản hồi dạy | Lỗi chính/phụ, điểm tốt, hướng dẫn quay lại | `src/feedback.py` |
| Máy chủ | FastAPI, hàng đợi một worker GPU, SQLite, giao diện web | `src/server/` |

Bốn bậc bằng chứng cho mỗi tiêu chí: **P** (khung xương), **B** (cần bóng), **H** (cần bàn tay), **R** (cần sự kiện hoặc ngữ cảnh). Tiêu chí thuộc bậc nào mà chưa quan sát được thì ghi `unknown` kèm lý do, không đoán.

## 3. Cài đặt

Yêu cầu: Python 3.12. Mới chỉ kiểm trên Windows 11.

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt      # Windows
```

Trọng số mô hình, video và giáo trình được lưu cục bộ, không được Git theo dõi. Cần chuẩn bị:

| Thành phần | Đặt ở đâu | Ghi chú |
|---|---|---|
| RTMPose-m Halpe26 + YOLOX-m | `~/.cache/rtmlib/hub/checkpoints` hoặc biến `POSE_WEIGHTS_DIR` | chế độ mặc định `balanced`; chế độ nặng `POSE_MODE=performance` (RTMPose-x 384×288 + YOLOX-x) |
| Mô hình bóng ONNX | `models/ball/own_best.onnx` | không có thì chạy với `--no-ball` |

Biến môi trường: `POSE_DEVICE=cuda` dùng GPU cho khung xương; `POSE_MODE=performance` dùng khung xương nặng.

## 4. Cách dùng

```bash
# Ném tại chỗ (E2), người ném tay phải
python -m src.judge_video clip.mp4 --action E2 --tay-nem phai

# Bật các kiểm tra liên quan bóng khi đã xác nhận ngữ cảnh
python -m src.judge_video clip.mp4 --action E2 --tay-nem phai --camera-thang --mot-nguoi

# Quay ngang từ bên, người hướng về phía phải màn hình
python -m src.judge_video clip.mp4 --action E3 --tay-nem phai --camera-thang --mot-nguoi --goc-ben phai

# Không dùng bóng (chỉ khung xương)
python -m src.judge_video clip.mp4 --action G3 --no-ball
```

| Tuỳ chọn | Ý nghĩa |
|---|---|
| `--action` | mã động tác (bắt buộc), xem [mục 6](#6-các-động-tác-được-hỗ-trợ) |
| `--tay-nem trai\|phai` | tay ném/dẫn do người dùng khai; giải quyết trường hợp hai cổ tay cao ngang nhau |
| `--camera-thang` | xác nhận điện thoại đặt thẳng, không nghiêng |
| `--mot-nguoi` | xác nhận chỉ một người cùng quả bóng của người đó trong khung |
| `--goc-ben trai\|phai` | quay ngang: người hướng về phía nào của màn hình |
| `--no-ball` | tắt dò bóng và mọi kiểm tra cần bóng |
| `--chon-nguoi X Y` | khi có nhiều người: vị trí người cần chấm ở khung đầu, tỉ lệ 0–1 theo chiều rộng/cao |
| `--ball-model`, `--ball-track`, `--hoop-box`, `--ball-context` | mô hình bóng, đường bóng tính sẵn, hộp rổ, ngữ cảnh JSON đầy đủ |

Dùng từ Python:

```python
from src.judge_video import judge_video
from src.user_context import build_context

hand, ctx = build_context(tay_nem="phai", camera_thang=True, mot_nguoi=True)
result = judge_video("clip.mp4", "E2", ball_context=ctx, shooting_hand=hand)
print(result["verdict"], result["message_vi"])
```

`judge_video` cũng nhận trực tiếp file khung xương lưu sẵn (`*.pose2.npz`), tiện cho việc đánh giá không chạy lại mô hình.

### 4.1 Máy chủ chạy GPU và giao diện web

Người dùng gửi clip lên máy chủ, máy chủ chấm bằng GPU rồi trả JSON (điểm, lỗi, gợi ý sửa). Không chạy mô hình nặng trên điện thoại.

```bash
pip install -r requirements.txt -r requirements-server.txt
# GPU: chỉ giữ MỘT gói onnxruntime
pip uninstall -y onnxruntime && pip install onnxruntime-gpu
set POSE_DEVICE=cuda            # Windows; Linux: export POSE_DEVICE=cuda
set NITS_API_KEYS=khoa1,khoa2   # để trống = không khoá (chỉ khi thử)
uvicorn src.server.app:app --host 0.0.0.0 --port 8000
```

Mở `http://<máy chủ>:8000/` bằng điện thoại để dùng giao diện web (chọn động tác, tải clip, xem điểm và gợi ý). Hoặc dùng Docker (`Dockerfile`, `docker-compose.yml`; **chưa thử trên máy GPU thật**).

| Đường dẫn | Việc |
|---|---|
| `POST /v1/jobs` | gửi clip (`file`, `action`, `tay_nem`, `camera_thang`, `mot_nguoi`, `goc_ben`, `subject_x`/`subject_y` = vị trí người cần chấm theo tỉ lệ 0–1 ở khung đầu, khi có nhiều người; tuỳ chọn header `Idempotency-Key`); trả `job_id` ngay |
| `GET /v1/jobs/{id}` | hỏi trạng thái `queued/running/done/failed`; khi xong có `result` |
| `GET /v1/meta` | danh sách động tác (mã + tên tiếng Việt), phiên bản lược đồ |
| `GET /v1/reference/{action}` | tư thế mẫu (khung xương chuẩn hoá theo độ dài thân) cho E2, E3, E4, lấy từ video PLOS ONE 2015 (CC BY 4.0), kèm nguồn; 404 nếu động tác chưa có |
| `GET /healthz` | kiểm tra, có CUDA hay không |

Cấu hình bằng biến môi trường: `NITS_DATA_DIR`, `NITS_API_KEYS`, `NITS_MAX_MB`, `NITS_KEEP_HOURS`, `POSE_DEVICE`, `POSE_MODE`. Video tải lên bị xoá ngay sau khi xử lý; chỉ giữ kết quả theo thời hạn cấu hình. Tuỳ chọn tăng tốc `POSE_FP16=1` và `POSE_DET_INTERVAL=N` mặc định tắt vì làm đổi việc chọn người ở vài clip nhiều người (số đo: `docs/19_gpu_server_plan.md`).

## 5. Định dạng kết quả

Kết quả là một JSON (đã rút gọn):

```json
{
  "action": "E2",
  "verdict": "DUNG",
  "errors": [],
  "coverage_P": 0.67,
  "coverage_all": 0.31,
  "evidence_level": "thap",
  "message_vi": "ĐÚNG theo 4/6 tiêu chí đo được bằng khung xương đã đánh giá, chưa bảo đảm toàn bộ kỹ thuật; chưa kiểm tra: khung xương hoặc góc nhìn, bóng, bàn tay/ngón tay, bối cảnh hoặc thời điểm sự kiện.",
  "unchecked": [{"check": "ball_release", "tier": "B", "reason": "…", "textbook_lines": [..]}],
  "metrics": {"shooting_arm": "right", "torso_px": 102.2, "…": "…"},
  "quality": {"checks": {"elbow_height": {"status": "pass", "tier": "P"}, "…": "…"}}
}
```

| Trường | Ý nghĩa |
|---|---|
| `verdict` | `DUNG`, `SAI` hoặc `KHONG_DU_DU_LIEU` |
| `errors[]` | mỗi lỗi: `code`, `name_vi`, `frame`, `value`, `threshold` (có `source`), `evidence`, `textbook_lines` |
| `coverage_P`, `coverage_all` | tỷ lệ tiêu chí cốt lõi đã đánh giá được (chỉ khung xương / tất cả) |
| `evidence_level` | mức bằng chứng, bị chặn bởi độ phủ thấp nhất |
| `unchecked[]` | tiêu chí chưa kiểm tra được và lý do |
| `message_vi` | câu giải thích cho người dùng, nói rõ phạm vi của kết luận |
| `schema_version` | phiên bản lược đồ kết quả (hiện `1.2`) |
| `score` | điểm `nits-weighted-v1`: `value_10`, `range_10`, `band_vi`, `display` (`value`, `band_only`, `coverage_low`, `withheld`), `summary_vi`. Tiêu chí không quan sát được **không** bị tính 0; độ phủ dưới 50 % thì không xếp loại. Điểm là bản thử nghiệm chưa hiệu chỉnh (`provisional_uncalibrated`) |
| `criteria[]` | từng tiêu chí cốt lõi: `id`, `tier`, `weight`, `status` (`pass`, `fail`, `near_threshold` = góc đo nằm trong sai số đo quanh ngưỡng nên chưa kết luận, `not_observable`), `value`, `textbook_lines` |
| `feedback` | gợi ý dạy: một lỗi chính, tối đa một lỗi phụ, một điểm làm tốt có thật, hướng dẫn quay lại cho phần chưa đo được (dựng từ mẫu + số đo + trích giáo trình, không dùng mô hình ngôn ngữ). Mỗi lỗi có `fix_vi` = **phương pháp sửa chữa nguyên văn giáo trình** (nếu giáo trình có) và `visual` = khung xương của người tập ở khung hình đó (toạ độ theo tỉ lệ khung) để app vẽ chồng lên video |

**Chính sách phán quyết** (`src/rules/verdict.py`): `SAI` nếu bất kỳ tiêu chí cốt lõi nào đã đánh giá mà không đạt. `DUNG` nếu không có tiêu chí nào không đạt **và** độ phủ khung xương đủ ngưỡng. Còn lại là `KHONG_DU_DU_LIEU`. `DUNG` nghĩa là "các tiêu chí đo được đều đạt", không phải đảm bảo toàn bộ kỹ thuật.

## 6. Các động tác được hỗ trợ

54 mã động tác trong 9 nhóm (phân nhóm đầy đủ, tiêu chí đúng/sai và proxy đo được: [`docs/01_taxonomy_dong_tac.md`](docs/01_taxonomy_dong_tac.md)):

| Nhóm | Nội dung | Mã |
|---|---|---|
| A | Di chuyển không bóng (chạy, nhảy, dừng, quay người) | A0–A10 |
| B | Bắt bóng | B1–B2 |
| C | Chuyền bóng | C1–C9 |
| D | Dẫn bóng | D1–D3 |
| E | Ném rổ (tại chỗ, nhảy ném, lên rổ…) | E1–E9 |
| F | Đột phá cá nhân | F1–F2 |
| G | Di chuyển phòng thủ (trượt ngang…) | G1–G5 |
| H | Cướp, phá, cắt bóng | H1–H6 |
| I | Phòng thủ cá nhân (tư thế phòng thủ cao/trung bình/thấp) | I1–I4, `I1_HIGH/MEDIUM/LOW` |

Động tác ưu tiên (đã làm kỹ nhất): `E2` ném tại chỗ, `E3` nhảy ném, `E4` lên rổ, `D1` dẫn bóng, `C1` chuyền ngực, `G3` trượt ngang phòng thủ, `I1` tư thế phòng thủ.

Mỗi tiêu chí được truy vết về dòng giáo trình; bài test `tests/test_textbook_citations.py` bảo vệ việc trích dẫn này.

## 7. Đánh giá và kết quả đo được

Các công cụ đánh giá:

| Công cụ | Đo gì |
|---|---|
| `tools/eval_ball_own.py` | bóng: tỷ lệ đúng vị trí và báo giả so với nhãn người dùng (có tập giữ riêng) |
| `tools/eval_events.py` | sự kiện: lệch khung của chân rời sàn, tiếp đất, bóng rời tay |
| `tools/eval_false_sai.py` | số lần báo SAI trên clip mẫu công khai |
| `tools/tier_audit.py`, `tools/verify_traceability.py` | độ bám giáo trình, đo cơ học |

Kết quả hiện tại:

| Thành phần | Kết quả | Đo bằng |
|---|---|---|
| Vị trí bóng | **74,7 %** đúng, báo giả **10,3 %** | 150 khung do người dùng gán nhãn (tập giữ riêng 77,8 %) |
| Chân rời sàn | 8/10 clip, lệch trung vị **0,5 khung** | nhãn sự kiện của người dùng, 30 fps |
| Tiếp đất | 8/10 clip, lệch trung vị **2 khung** | như trên |
| Bóng rời tay (ước từ khung xương) | 9/11 clip, lệch trung vị **1 khung** | như trên |
| Bóng rời tay (từ bóng) | 4/11 clip (gần nhất), 2/11 (duy nhất) | như trên |
| Độ bám giáo trình | khoảng **33 %** (nhóm 7 động tác ưu tiên ~38 %) | bảng truy vết, đo cơ học |
| 14 clip mẫu công khai | 2 ĐÚNG, 1 SAI, 11 không đủ dữ liệu | `eval_false_sai.py` |

Khung xương nặng (RTMPose-x) so với bản cân bằng: tỷ lệ khung có cổ tay tin cậy ở clip nhảy ném tăng từ 0 % lên 100 %, thân người ở clip lên rổ từ 34 % lên 100 %. Thử dò bóng ở độ phân giải 1280 và dò nhiều lần cho kết quả **không tốt hơn** 960, nên giữ 960.

Lưu ý: dòng "14 clip mẫu công khai" chỉ cho biết hệ thống không báo SAI bừa trên clip kỹ thuật tốt (một kết luận SAI do khai nhầm tay). Nó **không phải độ chính xác**.

## 8. Nguyên tắc thiết kế

- **Thà từ chối còn hơn đoán.** Thiếu khung xương, bóng hoặc ngữ cảnh thì trả `KHONG_DU_DU_LIEU` và nêu lý do.
- **Ngưỡng có nguồn.** Mỗi ngưỡng trong YAML ghi `textbook: … (dòng N)` hoặc `heuristic - needs calibration`. Không bịa nguồn.
- **Ngữ cảnh do người xác nhận.** Camera thẳng, một người, tay ném là những điều điểm tin cậy của mô hình không khẳng định được.
- **Kiểm chứng cơ học.** Mọi tuyên bố về độ bám giáo trình phải qua công cụ đo, không tin lời tự đánh giá.
- **Lõi thuần tính toán**, vào ra JSON, ngưỡng nằm ngoài mã, mô hình dạng ONNX: để sau này có thể chạy trên điện thoại.

## 9. Giới hạn và điều chưa biết

- **Chưa đo được độ chính xác ĐÚNG/SAI.** Cần clip quay thật có nhãn của huấn luyện viên để đánh giá (kịch bản quay: [`QUAY_VIDEO_NHANH.md`](QUAY_VIDEO_NHANH.md)).
- **Ngưỡng chưa hiệu chỉnh.** Phần lớn là ước lượng và đo trên khung xương bản cân bằng; chưa chỉnh lại cho bản nặng.
- **Chỉ khoảng một phần ba tiêu chí giáo trình quan sát được** từ khung xương 2D. Lỗi cần thấy bàn tay hoặc bóng gần như bị bỏ sót, nên `ĐÚNG` là kết luận kém tin cậy nhất.
- **Điều kiện đầu vào:** clip một người, camera cố định và thẳng. Clip dài nhiều động tác, nhiều người, người quá nhỏ trong khung (thân dưới khoảng 30 px) hoặc camera nghiêng sẽ bị từ chối.
- **Dò bóng:** còn bóng giả (khoảng 10 %) và bóng chưa gắn chắc với tay người ném, nên nhiều kiểm tra cần bóng vẫn `unknown`.

## 10. Cấu trúc repo

| Thư mục / file | Nội dung |
|---|---|
| `src/` | pipeline: `judge_video.py`, `pose_track.py`, `ball_detect.py`, `ball_track.py`, `events.py`, `shot_events.py`, `action_window.py`, `user_context.py` |
| `src/rules/` | quy tắc theo nhóm động tác, ngưỡng YAML, `registry.py`, `verdict.py`, kiểm tra bóng/sự kiện |
| `tests/` | test đơn vị, hồi quy, kiểm tra trích dẫn giáo trình |
| `tools/` | bộ chấm `eval_*`, công cụ gán nhãn trên trình duyệt, script huấn luyện và chạy trên Colab |
| `docs/` | phân nhóm động tác, nghiên cứu, truy vết giáo trình, bóng và sự kiện, lộ trình di động |
| `data/*.json` | nhãn do người dùng gán (vị trí bóng, sự kiện) cho các bộ chấm |
| `COLAB_HUONG_DAN.md` | hướng dẫn dùng Google Colab |

Tài liệu đáng đọc: `docs/22_nang_cap_mo_hinh.md` (thử mô hình mới, đối chiếu bài báo, vùng gần ngưỡng), `docs/19_gpu_server_plan.md` (GPU, server, số đo tốc độ), `docs/20_cham_diem_va_day_hoc.md` (chấm điểm và dạy), `docs/01_taxonomy_dong_tac.md` (động tác), `docs/16_ball_tracking.md` (bóng), `docs/14_events.md` (sự kiện), `docs/10_traceability.md` (truy vết giáo trình), `docs/18_mobile_roadmap.md` (lộ trình di động).

## 11. Chạy nặng trên Colab

Các script `tools/colab_pipeline_*.sh` chạy huấn luyện và trích xuất trên Google Colab: tạo phiên, tải lên, cài thư viện, chạy, tải kết quả về và tắt phiên. Xem [`COLAB_HUONG_DAN.md`](COLAB_HUONG_DAN.md).

```bash
bash tools/colab_pipeline_posex.sh        # khung xương nặng cho mọi clip
bash tools/colab_pipeline_ownball.sh      # dò bóng bằng mô hình tinh chỉnh
```

Cần Colab CLI đã đăng nhập tài khoản Google của bạn (không nằm trong repo).

## 12. Lộ trình

Đã có: chạy GPU (đo trên T4), lõi chấm điểm và phản hồi, máy chủ, giao diện web. Việc còn lại, theo thứ tự (chi tiết: `docs/19_gpu_server_plan.md`, `docs/20_cham_diem_va_day_hoc.md`):

1. **Mô hình bóng:** thử mô hình có sẵn (RF-DETR, E-BARD) so với YOLO11s hiện có; chỉ đổi nếu hơn rõ.
2. **Mở rộng phần đo được của giáo trình:** sự kiện/pha và logic bóng–tay–chân cho nhóm R và B; thử bàn tay có cổng chặn; giao thức quay chuẩn (60 khung/giây, chân máy, nhìn nghiêng).
3. **Kiểm chứng điểm** (cần giáo viên TDTT): ổn định theo góc quay, đồng thuận giữa người chấm, rồi mới hiệu chỉnh ngưỡng và trọng số.
4. **Triển khai:** thử Docker trên server GPU riêng, TensorRT, hàng đợi nhiều worker nếu cần.
5. **App di động** dùng đúng các đường dẫn máy chủ ở mục 4.1.

## 13. Nguồn thành phần và dữ liệu

- RTMPose, rtmlib, YOLOX, MediaPipe: Apache-2.0.
- Mô hình bóng YOLO11: AGPL-3.0; cấu hình và dữ liệu huấn luyện tại [`models/ball/README.md`](models/ball/README.md).
- Bộ dữ liệu bóng/rổ Roboflow (CC BY 4.0), clip mẫu PLOS ONE (CC BY 4.0) và Wikimedia Commons (CC BY-SA): xem `docs/03_sources_open.md`.
- Danh mục video hướng dẫn và giấy phép nguồn: [`docs/03_sources_tutorial.md`](docs/03_sources_tutorial.md).
- Chưa chọn giấy phép cho mã nguồn của repo này.
