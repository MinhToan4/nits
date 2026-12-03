# 19 - Kế hoạch client-server chạy GPU (2026-12-02)

Mục tiêu: người dùng quay clip 3–10 s, đẩy lên server GPU, server trả JSON kết quả (cùng lược đồ và bộ quy tắc giáo trình hiện có). Không chạy mô hình nặng trên máy người dùng. Huấn luyện chỉ làm trên Colab.

Nguồn nghiên cứu: Roboflow (blog, 2 notebook, repo `sports`), RF-DETR, RTMPose/rtmlib, ViTPose, WASB-SBDT, tài liệu Modal/RunPod/ONNX Runtime. Mục nào chưa kiểm chứng được ghi rõ **[chưa xác minh]**.

## 1. Kết luận về tài nguyên Roboflow

| Thành phần Roboflow | Dùng được cho dự án này? |
|---|---|
| Mô hình `basketball-player-detection-3` (RF-DETR, 10 lớp: bóng, bóng vào rổ, rổ, người nhảy ném…) | **Không làm nền chính.** Huấn luyện trên video truyền hình NBA; cần Roboflow API key; giấy phép chưa xác minh (Universe chặn bot). Chỉ nên dùng như nguồn dữ liệu/so sánh. |
| Notebook "Detect, Track, Identify" | Dùng SAM2 + SigLIP + OCR số áo để phân tích **trận đấu nhiều người**, chỉ 1–2 FPS trên T4. Không cần cho một người tập. Không có khung xương. |
| Notebook "Make or Miss" + `ShotEventTracker` (MIT, nhánh `feat/basketball` của `roboflow/sports`) | **Có ích, phần logic**: máy trạng thái bắt đầu ném → vào/trượt, thuần Python. Tham khảo cho phần "bóng vào rổ" khi có phát hiện bóng + rổ. |
| RF-DETR (Apache-2.0 cho Nano/Small/Medium/Large) | **Có, đây là phần đáng lấy nhất**: thay YOLO11 (AGPL) cho phát hiện bóng + rổ, tinh chỉnh trên Colab, xuất ONNX/TensorRT. |
| Mô hình sân, OCR số áo, phân đội | Không liên quan. |

Blog "AI Basketball Shot Evaluator" của Roboflow (RF-DETR-small, bóng + rổ, mAP50 ≈ 88,8 trên ~9,8k ảnh) là bằng chứng hướng đi đúng, nhưng chỉ là blog của nhà cung cấp, 23 cú ném.

## 2. Lựa chọn mô hình

| Thành phần | Chọn | Dự phòng | Ghi chú |
|---|---|---|---|
| Khung xương | **RTMPose Halpe26** (đã có), chế độ `performance` (RTMPose-x 384×288) trên GPU qua onnxruntime-gpu | ViTPose++-L (Apache-2.0, chính xác nhất nhưng nặng, 17 khớp, không có chân) | Chỉ RTMPose có điểm chân (cần cho kiểm tra chân). Trọng số Halpe26/Body7 **chưa rõ có dùng thương mại được không** (rtmlib issue #65). Dùng cá nhân thì được. |
| Bóng + rổ | **mô hình có sẵn tốt nhất sau khi đo** (RF-DETR COCO / Roboflow / E-BARD), giữ YOLO11s hiện có nếu không ai hơn | D-FINE, RT-DETRv2 | Dữ liệu: `data/datasets/ball_hoop` + 433 khung bạn gán nhãn. Đo trên cùng 88 khung giữ riêng (YOLO11s hiện 84,4 % trúng / 10,7 % báo giả). Bóng nhỏ rất khó: một mô hình công bố chỉ đạt F1 0,47–0,67 cho bóng. |
| Theo dõi người | Người mục tiêu chọn bằng chuyển động như hiện nay | `trackers` (ByteTrack, Apache-2.0) | Không cần SAM2. |
| Bóng khi mờ/nhanh | Quỹ đạo vật lý + nội suy (đã có `ball_track.py`) | WASB-SBDT (MIT, có trọng số bóng rổ, **huấn luyện trên video NBA, chưa kiểm chứng**) | Thử sau. |
| 3D | Chưa làm | MotionBERT/MotionAGFormer | Tính góc 2D + cờ góc quay trung thực hơn. |
| Câu nhận xét cho người học | Đo bằng code, **không để mô hình ngôn ngữ tự đo** | Gemini / Qwen3-VL chỉ diễn đạt lại số liệu | Không có mô hình mở nào được kiểm chứng chấm đúng/sai kỹ thuật. |

Tránh khi định thương mại: Ultralytics YOLO (AGPL), Sapiens (CC BY-NC), RF-DETR XL/2XL (PML), SMPL (nghiên cứu), DEIMv2 (xin phép tác giả).

## 3. Nghẽn hiện tại của pipeline (đọc từ mã)

- `judge_video` đọc video **hai lần**: một lần khung xương (`extract_subject`), một lần bóng (`detect_video`).
- Khung xương: phát hiện người + RTMPose gọi từng khung. Bóng: một ảnh 960×960 mỗi lần chạy.
- `POSE_DEVICE=cuda` đã có nhưng bóng chưa có tuỳ chọn GPU; chưa kiểm tra nhà cung cấp CUDA có thật sự chạy hay lặng lẽ rơi về CPU.

Tăng tốc dự kiến theo thứ tự lợi: (1) chạy CUDA thật + khẳng định `CUDAExecutionProvider` đang hoạt động, (2) gom lô các khung cho khung xương/bóng, (3) phát hiện người mỗi N khung, (4) đọc video một lần, (5) FP16/TensorRT chỉ khi vẫn chưa đủ nhanh. Số FPS trên T4 chưa có số công bố **[chưa xác minh]**; ước tính của tôi 80–200 FPS toàn pipeline với CUDA EP, cần đo thật.

## 4. Kiến trúc server

```
điện thoại/web --nén H.264 720p--> POST /v1/jobs  (nhiều phần, giai đoạn đầu)
                                      │  trả job_id ngay
                                      ▼
                          hàng đợi trong tiến trình + SQLite
                                      ▼
                       worker GPU: giải mã → khung xương → bóng → sự kiện → quy tắc
                                      ▼
GET /v1/jobs/{id}  (hỏi mỗi 1–2 s)  ◄─ JSON có schema_version, ruleset_version, model_versions
```

- FastAPI + hàng đợi trong tiến trình + SQLite là đủ cho MVP (clip ngắn, một worker GPU). Redis/Celery chỉ khi cần nhiều worker. Triton chưa đáng.
- Hỏi trạng thái định kỳ, không cần WebSocket cho job vài giây.
- Khoá `Idempotency-Key` do client sinh để mạng di động chập chờn không tạo job trùng.
- Xoá video thô ngay khi có khung xương + kết quả; giữ khung xương/đường bóng nếu cần tái tạo. Có thông báo đồng ý trong app (clip có thể có trẻ em: cần xin ý kiến pháp lý trước khi phát hành).
- Giới hạn kích thước/thời lượng upload, giới hạn tần suất, khoá API theo thiết bị.

**Chỗ chạy server (quyết định của người dùng 2026-12-02):**

| Giai đoạn | Chỗ chạy | Cách dùng |
|---|---|---|
| Hiện tại (phát triển, đo, huấn luyện) | **Colab GPU qua CLI** | Chạy theo lô: tải clip lên, chạy dịch vụ/pipeline, tải JSON về, tắt máy (mẫu `tools/colab_pipeline_*.sh`). Không mở tunnel ra ngoài. |
| Sau này | **Server + GPU riêng của người dùng** | Cùng một mã, đóng gói Docker (NVIDIA Container Toolkit) hoặc chạy trực tiếp bằng uvicorn. |
| Không dùng | Modal, RunPod, đám mây thuê | Chỉ là phương án dự phòng nếu không có server riêng. |

Hệ quả cho thiết kế: **không gắn mã với nhà cung cấp nào**. Dịch vụ là FastAPI thuần + thư mục dữ liệu + SQLite, cấu hình bằng biến môi trường (`POSE_DEVICE`, `POSE_MODE`, đường dẫn mô hình, thư mục lưu). Trọng số nằm ngoài image, gắn vào qua volume.

**Cảnh báo Colab:** điều khoản Colab cấm dùng làm dịch vụ web/proxy (ngrok, cloudflared) cho người khác; máy có thể bị thu hồi bất kỳ lúc nào. Vì vậy trên Colab chỉ chạy theo lô cho việc của chính bạn; app thật chờ server riêng. Trong lúc đó client có thể thử với dịch vụ chạy trên máy bạn ở chế độ CPU/giả lập.

## 5. Thứ tự làm

0. **Đo trên Colab T4** (script chạy nền, không chạy trên máy bạn): cài **chỉ** `onnxruntime-gpu`, khẳng định CUDA hoạt động, đo thời gian từng tầng (giải mã, người, RTMPose-m và -x, bóng) trên một clip 10 s.
1. **Tối ưu đường đi**: đọc video một lần, gom lô, phát hiện người mỗi N khung, bóng có tuỳ chọn GPU; kiểm tra kết quả khung xương/phán quyết không đổi so với bản CPU (so trên các `*.pose2.npz` đã lưu).
2. **Bóng + rổ: thử mô hình có sẵn, không tự huấn luyện** (quyết định người dùng 2026-12-02). Chạy zero-shot RF-DETR COCO, mô hình Roboflow `basketball-player-detection-3` (cần khoá API), E-BARD, WASB bóng rổ trên 88 khung giữ riêng bằng `tools/eval_ball_own.py`; so với YOLO11s hiện có (84,4 % trúng / 10,7 % báo giả). Chỉ đổi khi có mô hình sẵn thắng; chỉ tinh chỉnh khi tất cả đều kém. Nếu thắng bằng mô hình Apache-2.0 thì cũng gỡ nút thắt AGPL.
3. **Chốt lược đồ kết quả** bằng pydantic (`schema_version`, `ruleset_version`, `model_versions`) + test hợp đồng.
4. **Dịch vụ FastAPI** (`POST /v1/jobs`, `GET /v1/jobs/{id}`), chạy thử trên máy bằng `--no-ball`/bản giả, rồi trên Colab chỉ để thử riêng.
5. **Đóng gói Docker** (`Dockerfile` + `docker-compose.yml`, trọng số gắn qua volume), gắn phiên bản `onnxruntime-gpu` khớp CUDA của máy chủ (từ bản 1.27 mặc định là CUDA 13; có thể cần bản CUDA 12.8 hoặc cài `[cuda,cudnn]`). Thử trên Colab bằng cùng lệnh chạy; triển khai thật khi có server riêng.
6. **Client**: quay H.264 720p/30 fps (iPhone mặc định HEVC, phải ép H.264), gửi, hỏi kết quả, lưu đệm; giữ thông tin xoay màn hình.
7. Sau cùng: tối ưu TensorRT, giải mã NVDEC, khoá API/giới hạn, bảng chi phí.

## 6. Việc cần từ người dùng

| Việc | Khi nào | Bắt buộc? |
|---|---|---|
| Xác nhận Colab CLI còn đăng nhập (`colab_check.py`); tài khoản chính có GPU T4 | Bước 0 | Có |
| Khi có server riêng: cho biết hệ điều hành, mẫu GPU, VRAM, có Docker không | Bước 5 | Có, lúc đó |
| Khoá **Roboflow** (miễn phí) vào `tools/roboflow_key.txt` | Bước 2 (tải thêm dữ liệu bóng/rổ) | Không bắt buộc |
| Đọc giấy phép 2 trang Universe trên trình duyệt (bị Cloudflare chặn bot) | Bước 2 | Chỉ nếu dùng dữ liệu đó |
| Chọn cách làm app: Flutter, React Native hay web | Bước 6 | Chưa cần ngay |

## 7. Điều chưa biết (không được nói quá)

- Chưa có độ chính xác ĐÚNG/SAI thật (cần clip có nhãn của huấn luyện viên); GPU chỉ làm nhanh hơn, không làm kết luận chính xác hơn. Khung xương nặng hơn và bóng tốt hơn có thể mở thêm tiêu chí kiểm tra được.
- Số FPS trên T4/L4/A100 của RTMPose-x chưa có công bố; phải đo.
- Giấy phép trọng số Halpe26/Body7 và các bộ dữ liệu Roboflow chưa rõ cho mục đích thương mại.
- Mọi ngưỡng trong YAML đo trên RTMPose-m cân bằng; đổi mô hình khung xương thì phải hiệu chỉnh lại.

## 8. Số đo thật trên Colab T4 (2026-12-02; ORT 1.32, CUDA 13, 2 vCPU)

Công cụ: `tools/colab_run_bench.py`, `colab_run_bench2.py`, `colab_run_validate.py` (kết quả trong `data/pose2/bench*_out.json`, `validate_out.json`, không đưa lên Git).

| Phép đo (clip 1080p, vài người) | CPU Colab | GPU T4 |
|---|---|---|
| Khung xương cân bằng (YOLOX-m + RTMPose-m) | 0,8 khung/s | 17 khung/s (23 khung/s ở clip 360p một người) |
| Khung xương nặng (YOLOX-x + RTMPose-x 384×288) | chưa đo | 5–6 khung/s (8 khung/s clip 360p) |
| Dò bóng YOLO11s 960 | 1,3 khung/s | 36 khung/s |
| Đầu-cuối `extract_subject` clip 4–5 s | — | cân bằng 10,4–12,6 s; nặng 27,6–28,3 s |
| Giải mã video | — | 77–110 khung/s ở 1080p; 536–794 khung/s ở 360p |

- CUDA chạy thật (đã kiểm tra nhà cung cấp). TensorRT EP với gói `tensorrt` 11.5 của pip **không kích hoạt** (kết quả trùng FP32): cần TensorRT khớp ORT; thử lại trên server riêng.
- RTMPose theo lô: 5,6 ms → 1,7 ms mỗi mẫu (lô 16, chế độ cân bằng); chưa dùng vì khung xương hiện lấy từng khung.
- Nghẽn là **mô hình dò người** (YOLOX-m 32 ms, YOLOX-x 85 ms mỗi khung), không phải RTMPose.

**Kiểm chứng tăng tốc trên cả 23 clip (chế độ nặng):**

| Cấu hình | Tốc độ TB | Lệch khớp so với bản gốc | Chọn nhầm người so với bản gốc | Phán quyết đổi |
|---|---|---|---|---|
| Gốc (FP32, dò mỗi khung) | 5,5 khung/s | 0 | — | — |
| `POSE_FP16=1` | 10,3 khung/s | trung vị 0,2–0,6 % chiều dài thân (clip một người) | 1/23 clip (đổi người, tỉ lệ khung hợp lệ giảm 0,93 → 0,49) | 0/14 |
| FP16 + dò mỗi 5 khung | 17,4 khung/s | 0,6–1,3 % | 2/23 clip | **1/14 (SAI → KHÔNG ĐỦ DỮ LIỆU)** |
| FP32 + dò mỗi 5 khung | 10,7 khung/s | 0,6–1,0 % | 2/23 clip | 0/14 |

Kết luận: ở clip sạch một người (9 clip PLOS và phần lớn clip khác) khung xương gần như không đổi. Ở clip nhiều người việc **chọn người mục tiêu vốn đã mong manh** (bản gốc cũng chỉ 0,47 khung hợp lệ ở một clip), và cả FP16 lẫn dò thưa làm nó đổi ở vài clip. Theo chính sách "chính xác trước": **mặc định giữ FP32 + dò mỗi khung**; `POSE_FP16` và `POSE_DET_INTERVAL` là chế độ tuỳ chọn chạy nhanh, chỉ bật cho clip một người hoặc sau khi sửa phần chọn người. Trên GPU mạnh hơn T4 của server riêng, bản mặc định sẽ nhanh hơn đáng kể.

## 9. Thử mô hình bóng có sẵn, không huấn luyện (2026-12-02, Colab T4)

Công cụ: `tools/colab_run_ballzs.py`. Mỗi khung trong 88 khung giữ riêng của người dùng (32 có bóng, 56 không) được dò riêng lẻ, không qua bộ theo dõi. "Trúng" = tâm khung dò nằm trong hộp nhãn nới 50 %; "báo giả" = có khung dò trên khung không bóng.

| Mô hình (có sẵn, chưa tinh chỉnh) | Trúng / báo giả ở ngưỡng 0,1 | Ở ngưỡng 0,3 | Nhận xét |
|---|---|---|---|
| **YOLO11s của dự án (`own_best.onnx`)** | **84,4 % / 16,1 %** | 81,2 % / 12,5 % | mốc so sánh |
| RF-DETR COCO (Small/Medium/Large), lớp "sports ball" | 0–3 % / 0–7 % | 0 % | không dùng được trên clip này |
| E-BARD RF-DETR Nano, lớp bóng rổ (CC BY 4.0) | 78,1 % / 44,6 % | 68,8 % / 7,1 % | kém mốc ở cùng mức báo giả |
| E-BARD YOLOv8n, lớp bóng rổ | 31,2 % / 1,8 % | 18,8 % / 0 % | trúng quá thấp |

Quyết định: **giữ YOLO11s của dự án**; không có mô hình có sẵn nào hơn, nên không đổi và không huấn luyện thêm. Mô hình COCO và mô hình huấn luyện trên video truyền hình NBA đều lệch miền so với clip tập luyện. Việc thử mô hình Roboflow `basketball-player-detection-3` cần khoá API và chưa làm (cùng lệch miền NBA, khó hơn E-BARD). Hướng cải thiện rẻ nếu cần: dùng E-BARD Nano như người xác nhận chéo để giảm báo giả của YOLO11s (cần đo thêm).

## 10. Bộ sự kiện với khung xương nặng (2026-12-02, `tools/eval_events.py data/pose2x .pose2.npz`)

Nhãn sự kiện do người dùng gán (11 clip, 30 khung/s). So khung xương cân bằng với nặng (RTMPose-x):

| Sự kiện | Cân bằng | **Nặng** |
|---|---|---|
| Chân rời sàn: số clip trả lời / lệch trung vị | 8/10 / 0,5 khung | **10/10 / 1,0 khung** |
| Tiếp đất: số clip trả lời / lệch trung vị | 8/10 / 2,0 khung | **10/10 / 1,5 khung** |
| Bóng rời tay (ước từ khung xương) | 9/11 / 1,0 khung | 10/11 / 1,5 khung |

Clip lên rổ PLOS s008, trước đây không có sự kiện nào, nay đo được. Hạn chế còn lại là clip nhiều người: ở `bball_youth_shot_05` khung xương nặng chọn người khác (lệch 37–52 khung). Biện pháp: người dùng **chạm vào người cần chấm** ở khung đầu (`subject_x/subject_y`, dùng cơ chế `initial_point` có sẵn). Vì vậy server GPU nên chạy `POSE_MODE=performance` (đã là mặc định trong `docker-compose.yml`). Ngưỡng YAML đo trên bản cân bằng nên cần hiệu chỉnh lại khi có clip có nhãn.

## 11. Độ ổn định của điểm khi chất lượng video giảm (2026-12-02, Colab T4)

Công cụ: `tools/colab_run_stability.py` (chạy), `tools/analyze_stability.py` (phân tích). 14 clip có mã động tác, khung xương nặng FP32, chỉ khung xương (không bóng). Mỗi clip so bản gốc với 6 biến đổi: 720p, 480p, 15 khung/s, nén H.264 rất mạnh (CRF 35), tối đi, nghiêng 5°.

| Biến đổi | Clip | Giữ nguyên kết luận | Tiêu chí đổi đạt/không đạt | Tiêu chí mất khả năng đo | Điểm lệch TB (điểm) |
|---|---|---|---|---|---|
| 720p | 14 | 13/14 | 0/13 | 1 | nan |
| 480p | 14 | 13/14 | 0/9 | 5 | nan |
| fps15 | 14 | 13/14 | 0/11 | 3 | nan |
| crf35 | 14 | 13/14 | 0/12 | 2 | nan |
| dark | 14 | 13/14 | 0/10 | 4 | nan |
| tilt5 | 14 | 12/14 | 0/12 | 2 | nan |

Tiêu chí không ổn định (đổi đạt↔không đạt ở ít nhất một biến đổi nhẹ: 720p, 15 fps, tối):

| Tiêu chí | Đổi / so sánh được (mọi biến đổi) | Mất khả năng đo |
|---|---|---|
| stance_width | 0/11 | 1 |
| release_extension | 0/6 | 6 |
| prep_elbows | 0/5 | 1 |
| elbow_height | 0/4 | 2 |
| dribble_path | 0/11 | 7 |

Đọc kết quả:

- **Tiêu chí đã đo thì ổn định:** 0 lần đổi đạt↔không đạt qua mọi phép so sánh có thể so được (nhỏ: 9–13 tiêu chí mỗi biến đổi).
- **Nhưng một số tiêu chí biến mất:** 480p làm mất 5 tiêu chí đang đo được (720p mất 1, tối mất 4, 15 khung/s mất 3). Kết luận SAI duy nhất của bộ clip (clip `marianna_tolo_freethrow`, lỗi duỗi tay `release_extension`) **biến mất ở cả 5 biến đổi** vì tiêu chí này chỉ đo được ở độ phân giải gốc; vì vậy kết luận SAI đó mong manh. Một clip khác chỉ ra SAI mới khi nghiêng 5° (`D1_knee_flexion`).
- **Độ phủ mới là giới hạn thật:** ở bản gốc, 12/14 clip chỉ đo được 0–1 tiêu chí; hai clip còn lại đo được 2 và 4 tiêu chí (trên tổng 6–15). Không clip nào đủ độ phủ để xếp loại; 11 clip bị giữ điểm, 3 clip chỉ hiện "đạt X/Y". Khai thêm ngữ cảnh (tay ném, camera thẳng, một người, góc ngang) **không tăng** số tiêu chí đo được ở clip thử, vì phần còn lại cần bóng, bàn tay và sự kiện. Điều này khớp bảng truy vết (33 % tiêu chí đo được bằng khung xương) và nhất quán với kế hoạch mở khoá nhóm R, B, H trong `docs/20`.
- Hệ quả đã làm: `src/input_quality.py` (cảnh báo khi dưới 720p hoặc dưới 24 khung/s, đưa vào kết quả và gợi ý quay lại, thay vì coi là lỗi kỹ thuật). Hệ quả chưa làm: hạ riêng `release_extension` xuống "không đo được" cần clip có nhãn để quyết, nên giữ nguyên.
- Giới hạn của phép đo: không có bóng, không khai tay ném (clip không rõ), 14 clip chỉ có 9 clip PLOS sạch; chưa đo ổn định của các tiêu chí cần bóng.

## 12. Chạy đầu-cuối qua server trên GPU (2026-12-03, Colab T4)

Công cụ: `tools/colab_run_e2e.py` (4 clip thật đi qua `POST /v1/jobs` → hàng đợi → GPU → `GET /v1/jobs/{id}`, trong cùng một tiến trình, không mở cổng ra ngoài). Khung xương nặng FP32, có mô hình bóng, có ngữ cảnh người dùng, một clip dùng chạm chọn người.

| Clip | Trước sửa | **Sau sửa** | Kết luận (không đổi) |
|---|---|---|---|
| E2 s001 (1080p) | 156 s | **35 s** | ĐÚNG, đạt 4/4 tiêu chí đo được |
| E3 s009 (1080p) | 167 s | **31 s** | ĐÚNG, đạt 2/2 |
| D1 mart570 (960×540) | 188 s | **47 s** | KHÔNG ĐỦ DỮ LIỆU |
| E2 youth (640×368, nhiều người, chạm chọn) | 299 s | **57 s** | KHÔNG ĐỦ DỮ LIỆU |

Nút thắt tìm ra chỉ khi chạy đầu-cuối (các số đo riêng lẻ không thấy): **dò bóng vẫn chạy bằng CPU** (`src/ball_detect.py` cố định `CPUExecutionProvider`) và **mô hình bị nạp lại mỗi clip**. Đã sửa: dò bóng theo `POSE_DEVICE` (báo lỗi nếu yêu cầu CUDA mà không kích hoạt được), và `cached_body()`/`cached_detector()` nạp một lần mỗi tiến trình và cấu hình. Kiểm tra: video tải lên bị xoá sau xử lý (thư mục `uploads` trống), kết quả có `schema_version` 1.1, `score`, `feedback`, cảnh báo độ phân giải (960×540, 640×368) hiện đúng.

Còn chậm trên T4 (~30–60 s cho clip 4–5 s) vì khung xương nặng (5,5 khung/s) và lượt tinh chỉnh vùng người nhỏ. Máy chủ riêng có GPU mạnh hơn sẽ nhanh hơn; `POSE_FP16=1` (nhanh gấp ~2) vẫn là tuỳ chọn tắt mặc định.

