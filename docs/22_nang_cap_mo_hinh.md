# 22 - Thử nâng cấp mô hình và đối chiếu bài báo (2026-12-07)

Câu hỏi: có mô hình sẵn có nào tốt hơn bộ hiện tại (YOLOX-x dò người + RTMPose-x Halpe26 384×288) không, và các ngưỡng có khớp với số liệu công bố không. Mọi phép chạy mô hình làm trên **Colab T4**, không chạy trên máy người dùng.

## 1. Cách đo

- Script: `tools/colab_run_posecmp.py` (+ `tools/colab_pipeline_posecmp.sh`, `tools/colab_pipeline_posecmp_rfdetr.sh`). Mỗi phương án chạy qua **cùng** `extract_subject` (cùng theo dõi, chọn người, tinh chỉnh) trên 23 clip công khai.
- Chấm ở máy (chỉ đọc kết quả): `tools/compare_pose_variants.py data/posecmp` và `tools/eval_events.py data/posecmp/<phương án> .pose2.npz`.
- Bản mốc chạy lại trong cùng khung cho kết quả **trùng khớp** với cache đang dùng (`data/pose2x`), nên các so sánh dưới đây không lẫn sai khác do môi trường.
- Không có nhãn khung xương chuẩn; các chỉ số là chỉ số thay thế: tỷ lệ khung có người, độ rung, độ lệch so với bản mốc (> 0,5 thân = đổi người), số tiêu chí đo được, phán quyết, và **sai lệch sự kiện so với nhãn của người dùng** (chỉ số khách quan nhất hiện có).

## 2. Kết quả

| Phương án | Sự kiện: chân rời sàn / tiếp đất / bóng rời tay (số clip trả lời, số clip lệch ≤ 2 khung) | Tiêu chí đo được (tổng 21 clip) | Đổi người (clip nhiều người) | Thời gian 23 clip |
|---|---|---|---|---|
| **Mốc: YOLOX-x + RTMPose-x Halpe26** | 10/10, 9 · 10/10, 6 · 10/11, 8 | 22 | — | 889 s |
| RTMW (rtmw-dw-x-l 384×288, 133 điểm, có bàn tay) + YOLOX-x | 9/10, 8 · 9/10, 5 · 9/11, 8 | 23 | 1 (`bball_youth_dribble_01`); 2 clip giảm tỷ lệ khung có người 0,98 → 0,50–0,58 | 976 s (+ 3–6 s/clip lượt bàn tay) |
| RF-DETR Large (dò người, Apache-2.0, PyTorch chưa tối ưu) + RTMPose-x Halpe26 | 10/10, 9 · 10/10, 5 · 10/11, 8 | 21 | 1 (`bball_youth_dribble_01`); `bball_youth_shot_05` 0,98 → 0,83 | **479 s** (dò người 58 ms so với 89 ms mỗi khung) |

Ở 9 clip PLOS một người, cả hai phương án cho khung xương gần như trùng bản mốc (lệch trung vị 0,01–0,03 thân) và phán quyết không đổi.

**RTMW: không áp dụng.**
- Không tốt hơn ở sự kiện. Đổi người hoặc mất người ở clip nhiều người.
- Thang điểm tin cậy khác hẳn: trung vị 4,7 so với 0,86. Các ngưỡng tin cậy 0,3/0,6 trong mã không còn lọc được gì. Lần duy nhất phán quyết đổi (`G3` từ KHÔNG ĐỦ DỮ LIỆU thành ĐÚNG, 1 → 4 tiêu chí) nhiều khả năng do cổng tin cậy bị vô hiệu, không phải do đo tốt hơn.
- **Bàn tay quá nhỏ:** độ rộng bàn tay trung vị 27 px (5–56 px), dưới mức ~80 px cần để tin điểm ngón tay (`docs/20` §2). Bàn tay chỉ mở khoá được khi có clip quay cận theo giao thức.

**RF-DETR: không đổi mặc định, giữ làm phương án tăng tốc sau này.**
- Nhanh gấp ~1,9 lần đầu-cuối ngay cả khi chưa tối ưu (TensorRT có thể nhanh hơn nhiều; số của hãng: 6,8 ms trên T4 FP16).
- Nhưng đổi người ở 1 clip nhiều người, mất 1 tiêu chí (`dribble_high`) và tiếp đất kém hơn một chút. Theo chính sách "chính xác trước", không đổi.
- Giấy phép không lợi gì thêm: YOLOX cũng Apache-2.0.
- Kéo theo PyTorch vào máy chủ. Đáng làm khi có máy chủ riêng, sau khi sửa phần chọn người ở clip đông người.

## 3. Đối chiếu ngưỡng với bài báo

| Ngưỡng | Hiện tại | Số liệu công bố | Kết luận |
|---|---|---|---|
| Duỗi khuỷu (E2/E3) | ≥ 145°, **góc lớn nhất** trong đoạn cuối | Góc khuỷu lớn nhất của chuyên gia (2D, nhảy ném) 157,8–160,4° (Okazaki & Rodacki 2012, *J Sports Sci Med* 11:231); ném phạt ~160° (Cabarkapa et al. 2023, *Front Sports Act Living* 5:1208915). Lưu ý: **tại khung ra tay** chỉ 134–138° | Giữ (khoảng 1,5 độ lệch chuẩn dưới trung bình chuyên gia). Không được đổi sang đo tại khung ra tay mà giữ 145° |
| Gối khi chuẩn bị | ≤ 170° | Gối thấp nhất của người giỏi 104–107° (nhảy ném), 108–122° (ném phạt; Cabarkapa 2021, 2022) | Giữ (lỏng) |
| Thời gian bay lên rổ | ≥ 0,2 s | Trọng tâm nâng 0,34 m (Alkhalaf, Pain & Hiley 2025, *Appl Sci* 15:3847), tức bay ~0,5 s | Giữ (lỏng) |
| Ra tay so với đỉnh nhảy | ≤ 0,17 s | Suy từ Okazaki 2012: từ ~100 ms trước đỉnh (ném xa) tới ~26 ms sau đỉnh (ném gần), độ lệch ~±70 ms | Giữ |
| Tư thế phòng thủ, dẫn bóng, lên rổ (nghiêng thân) | 175/160/145°, 165°, 35° | Không tìm thấy số liệu có bình duyệt | Chỉ dựa vào giáo trình; cần giáo viên hiệu chỉnh |

Chú thích nguồn đã ghi trong `src/rules/thresholds.yaml` và `layup_thresholds.yaml`.

**Sai số đo góc 2D** (để định vùng "gần ngưỡng"):
- Quay ngang, gối và hông: sai số tuyệt đối trung bình 4–6° (Stenum et al. 2021, *PLoS Comput Biol*; Washabaugh et al. 2022, *Gait Posture*).
- Khuỷu trong động tác thể thao: ~9–10°, là khớp sai nhiều nhất (Fukushima et al. 2024, *Sports Eng*; chỉ đọc tóm tắt).
- Camera lệch ~45°: gối 15–29°, khuỷu 29–37°, kèm thiên lệch đọc khuỷu duỗi hơn thật (Baldinger et al. 2025, *Sensors* 25:799).

**Đã làm (người dùng giao quyết định, 2026-12-07): vùng "gần ngưỡng" cho tiêu chí góc.**
- Vùng sai số: gối ±7°, khuỷu ±10°, thân ±6° (`src/rules/borderline_thresholds.yaml`, `src/rules/borderline.py`).
- Số đo trong vùng thì không chấm đạt/không đạt. Kết quả ghi `status: near_threshold` (lược đồ 1.2), không tính vào điểm. Phần gợi ý có mục "Sát ngưỡng (chưa kết luận)" kèm số đo và lời khuyên làm lại 3–5 lần.
- Áp dụng cho mọi hàm `check` của các bộ quy tắc góc (E2/E3, lên rổ, dẫn bóng/di chuyển, ném hai tay trước ngực, chuyền, phòng thủ). Ở phòng thủ, lỗi phải kéo dài **ngoài** vùng mới được tính.
- Ngoại lệ: số đo ≥ 178° vẫn chấm. Chi duỗi thẳng thì chiếu từ góc nào cũng thẳng, nên lỗi "đứng thẳng chân" so với ngưỡng 175° vẫn bắt được.
- Test: `tests/test_borderline.py`. Mọi ngưỡng tính bằng độ phải có vùng sai số hoặc được ghi rõ là loại trừ.
- Ảnh hưởng đo trên 21 clip đã cache: 0 thay đổi phán quyết hay tiêu chí (không clip nào sát ngưỡng).
- Chưa làm: bỏ chấm góc khuỷu/vai khi camera lệch hơn ~30° khỏi hướng ngang. Cần ước lượng góc quay tin cậy, mà hiện chỉ có phân loại thô chính diện/nghiêng.

## 4. Sửa trong mã cùng đợt

- Tiêu chí đạt/không đạt nay lưu số khung đo (`judge.py`, `layup.py`, `dribble_move.py`). Trước đó `criteria[].frame` luôn rỗng, nên hình khung xương minh hoạ và thứ tự lỗi không chạy ở E2/E3/E4/D1. Test: `tests/test_check_frames.py`.
- Chạm chọn người: người được chạm xuất hiện trong 1 giây đầu nay chọn được (trước đây phải có mặt đúng khung đầu tiên có người). Người đi vào sau vẫn bị loại. Test trong `tests/test_pose_track.py`.
- Đã thử và **bỏ**: nối các đoạn theo dõi bị đứt. Trên 23 clip không clip nào đổi; hai clip phủ thấp là do người bị cắt khỏi khung hình và clip đông người, không do đứt đoạn.

## 5. Còn lại

- Giới hạn thật không phải mô hình khung xương mà là: clip đông người (cần chạm chọn), bàn tay quá nhỏ, chưa có clip quay theo giao thức, chưa có nhãn giáo viên.
- Nguồn dữ liệu đánh giá đáng giá nhất tìm được: Ego-Exo4D phần bóng rổ (camera cố định, xếp hạng trình độ, nhận xét của huấn luyện viên). Cần người dùng tự ký thoả thuận dữ liệu; tuỳ chọn.
- Không dùng mô hình ngôn ngữ-thị giác làm người chấm (nghiên cứu 2026: chỉ nhỉnh hơn ngẫu nhiên).
