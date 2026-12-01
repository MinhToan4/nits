# 18 - Hướng phát triển thành app di động (nguyên tắc thiết kế cho mọi agent)

Người dùng muốn dự án này sau có thể thành **app di động**. Mọi quyết định kỹ thuật từ giờ phải không chặn đường đó.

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

## 3. Giấy phép: điều dễ vướng nhất khi làm app
| Thành phần | Giấy phép | Ghi chú cho app |
|---|---|---|
| RTMPose / rtmlib, YOLOX, MediaPipe | Apache-2.0 | Dùng được thương mại |
| **Ultralytics YOLO (v8/11)** | **AGPL-3.0** | Trọng số huấn luyện bằng Ultralytics và app dùng nó có thể buộc mở mã nguồn. **Dùng cho thử nghiệm; bản chính thức nên huấn luyện lại bằng YOLOX/RTMDet (Apache-2.0) hoặc mua giấy phép** |
| OpenPose (repo chonyy) | Phi thương mại | **Không dùng** cho app |
| Dữ liệu Roboflow (Hoops, basketball) | CC BY 4.0 | Được dùng, phải ghi nguồn (`data/datasets/ball_hoop/SOURCES.txt`) |
| Video YouTube dạy học | Giấy phép YouTube chuẩn | Chỉ phân tích cá nhân, **không** đưa vào sản phẩm hay dữ liệu huấn luyện chính thức |
| MultiSubjects, BASKET | Phi thương mại / bị khóa | Chỉ nghiên cứu |

## 4. Việc nên làm trước khi làm app (theo thứ tự)
1. Có **dữ liệu thật tự quay + nhãn của huấn luyện viên** (`docs/06_recording_protocol.md`): không có thì không đo được độ chính xác và không nên đưa người dùng.
2. Đóng gói lõi thành thư viện có `pip install` + API `judge(video_or_keypoints, action) -> JSON` (FastAPI) kèm test.
3. Thử trên 5-10 điện thoại thật: tốc độ nhận diện, nhiệt, góc quay người dùng hay mắc (xa, rung, nhiều người).
4. Hướng dẫn quay trong app (khung viền, khoảng cách, góc nghiêng 90 độ), vì chất lượng đầu vào quyết định chất lượng đầu ra.
5. Xin ý kiến pháp lý về dữ liệu trẻ em và lưu video trước khi phát hành.

## 5. Lưu ý về độ tin cậy với người dùng cuối
Kết quả phải ghi rõ "ĐÚNG" nghĩa là *không có tiêu chí đo được nào sai*, kèm mức bằng chứng và danh sách tiêu chí chưa kiểm tra (cần bóng/bàn tay). Không nêu con số "chính xác X%" chừng nào chưa kiểm trên clip có nhãn của huấn luyện viên.

## 6. Quyết định về hiệu năng (người dùng, 2026-11-30)
- App có thể phải **chạy hoàn toàn trên máy người dùng**, nhưng **hiện tại ưu tiên độ chính xác, chạy chậm/nặng được**. Tối ưu tốc độ làm **sau**.
- Hệ quả cho mọi agent: được dùng mô hình lớn nhất cho kết quả tốt hơn (RTMPose chế độ `performance`/`x`, bộ dò người lớn, độ phân giải cao, nhiều lượt tinh chỉnh). **Không** đổi sang mô hình nhẹ chỉ để nhanh.
- Khi bắt đầu giai đoạn tối ưu: đo mô hình nhẹ (RTMPose-s/t, MoveNet, YOLOX-nano, lượng tử hóa int8) **trên clip có nhãn**, và hiệu chỉnh lại toàn bộ ngưỡng, vì ngưỡng đo trên mô hình nặng không tự đúng với mô hình nhẹ. Giữ ONNX làm định dạng trung gian và giữ lõi quy tắc thuần tính toán để chuyển được.

## 7. Ball2 runtime (2026-11-30)

The experimental product command now supports local CPU ONNX ball inference:
`python -m src.judge_video clip.mp4 --action E3` (`--no-ball` disables it).
The packaged export and its hash, input/output contract, cache-equivalence
results and existing AGPL-3.0 caveat are recorded in
[`models/ball/README.md`](../models/ball/README.md). A clean-room decoder does not
change the weights' licensing obligations. Missing optional ball weights leave
ball checks unknown. Runtime uses only own ONNX; offline evaluation additionally
uses old detector caches, so their coverage figures are not runtime guarantees.
No mobile timing, Core ML/TFLite conversion, or technique accuracy is claimed.
