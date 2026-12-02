# 18 - Hướng phát triển thành app di động

Mục tiêu: đưa pipeline chấm kỹ thuật bóng rổ lên ứng dụng di động.

## 1. Kiến trúc đích (khuyến nghị)
```
Điện thoại (quay clip 3-10 s, hướng dẫn góc máy)  ->  [giai đoạn 1] gửi lên server  ->  JSON kết quả
                                                      [giai đoạn 2] chạy ngay trên máy (ONNX Runtime Mobile / Core ML / TFLite)
```
Giai đoạn 1 (server) là cách nhanh nhất: lõi Python hiện có chạy nguyên vẹn sau một lớp API (FastAPI). Giai đoạn 2 (trên máy) cần mô hình nhỏ và viết lại bộ quy tắc sang Kotlin/Swift hoặc Dart.

## 2. Quy tắc bắt buộc khi viết mã
1. **Bộ quy tắc phải thuần tính toán**: nhận mảng khung xương/bóng, trả JSON. Không đọc file, không gọi mạng, không phụ thuộc thư viện nặng (chỉ numpy/scipy). Dễ chuyển ngôn ngữ.
2. **Ngưỡng nằm trong YAML/JSON**, kèm nguồn và số dòng giáo trình (đã có). App đọc cùng file đó, không chép cứng vào mã.
3. **Lược đồ kết quả cố định và có phiên bản** (`schema_version`): `verdict`, `errors[{code, name_vi, frame, value, threshold, textbook_lines}]`, `coverage`, `evidence_level`, `unchecked[]`, `message_vi`. Không đổi tên trường tùy tiện.
4. **Mô hình xuất ONNX** (đã làm với dò bóng). Ghi kích thước, tốc độ CPU, và liệu có chuyển được sang Core ML/TFLite.
5. **Chịu được dữ liệu xấu**: thiếu khớp, NaN, clip ngắn, một người ngoài khung. Luôn trả "không đủ dữ liệu" kèm lý do tiếng Việt, không bao giờ đoán.
6. **Văn bản hiển thị tiếng Việt tách khỏi logic** (`name_vi`, `message_vi` lấy từ bảng), để sau thêm tiếng Anh dễ.
7. **Độ phức tạp tính toán thấp**: đặc trưng tính trên chuỗi khung xương (vài trăm điểm), không làm gì nặng trên video thô ngoài bước nhận diện.

## 3. Nguồn thành phần và dữ liệu

| Thành phần | Giấy phép | Tài liệu nguồn |
|---|---|---|
| RTMPose / rtmlib, YOLOX, MediaPipe | Apache-2.0 | `docs/02_research.md` |
| Ultralytics YOLO (v8/11) | AGPL-3.0 | `models/ball/README.md` |
| Dữ liệu Roboflow (Hoops, basketball) | CC BY 4.0 | `data/datasets/ball_hoop/SOURCES.txt` |
| Video YouTube dạy học | Giấy phép YouTube chuẩn | `docs/03_sources_tutorial.md` |

Các nguồn khảo sát khác: `docs/03_sources_open.md`, `docs/16_repo_review.md`.

## 4. Việc nên làm trước khi làm app (theo thứ tự)
1. Có **dữ liệu thật tự quay + nhãn của huấn luyện viên** (`docs/06_recording_protocol.md`): không có thì không đo được độ chính xác và không nên đưa người dùng.
2. Đóng gói lõi thành thư viện có `pip install` + API `judge(video_or_keypoints, action) -> JSON` (FastAPI) kèm test.
3. Thử trên 5-10 điện thoại thật: tốc độ nhận diện, nhiệt, góc quay người dùng hay mắc (xa, rung, nhiều người).
4. Hướng dẫn quay trong app (khung viền, khoảng cách, góc nghiêng 90 độ), vì chất lượng đầu vào quyết định chất lượng đầu ra.
5. Xin ý kiến pháp lý về dữ liệu trẻ em và lưu video trước khi phát hành.

## 5. Lưu ý về độ tin cậy với người dùng cuối
Kết quả phải ghi rõ "ĐÚNG" nghĩa là *không có tiêu chí đo được nào sai*, kèm mức bằng chứng và danh sách tiêu chí chưa kiểm tra (cần bóng/bàn tay). Không nêu con số "chính xác X%" chừng nào chưa kiểm trên clip có nhãn của huấn luyện viên.

## 6. Hiệu năng

- Ưu tiên độ chính xác trước, tối ưu tốc độ cho việc chạy trên điện thoại sau.
- Đánh giá mô hình lớn (RTMPose chế độ `performance`/`x`), độ phân giải cao và nhiều lượt tinh chỉnh bằng kết quả đo trên dữ liệu có nhãn.
- Khi bắt đầu giai đoạn tối ưu: đo mô hình nhẹ (RTMPose-s/t, MoveNet, YOLOX-nano, lượng tử hóa int8) **trên clip có nhãn**, và hiệu chỉnh lại toàn bộ ngưỡng, vì ngưỡng đo trên mô hình nặng không tự đúng với mô hình nhẹ. Giữ ONNX làm định dạng trung gian và giữ lõi quy tắc thuần tính toán để chuyển được.

## 7. Ball2 runtime (2026-11-30)

The experimental product command now supports local CPU ONNX ball inference:
`python -m src.judge_video clip.mp4 --action E3` (`--no-ball` disables it).
The packaged export and its hash, input/output contract, cache-equivalence
results and model license are recorded in
[`models/ball/README.md`](../models/ball/README.md). Missing optional ball weights leave
ball checks unknown. Runtime uses only own ONNX; offline evaluation additionally
uses old detector caches, so their coverage figures are not runtime guarantees.
No mobile timing, Core ML/TFLite conversion, or technique accuracy is claimed.
