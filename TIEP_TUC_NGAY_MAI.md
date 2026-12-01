# Tiếp tục ngày mai (ghi chú bàn giao, 2026-12-01)

## Khi mở phiên mới, nói với Claude
> "Đọc `D:\NITS\TIEP_TUC_NGAY_MAI.md` và `D:\NITS\COLAB_HUONG_DAN.md` rồi tiếp tục."

Kiểm tra kết nối Colab (không cần đăng nhập lại): `D:\NITS\tools\colabenv\Scripts\python.exe D:\NITS\tools\colab_check.py`

## Tình trạng lúc tạm dừng
- **Không có việc nào chạy dở.** Mọi phiên Colab đã tắt, không còn tiến trình nền.
- **Mô hình dò bóng đang dùng trong dự án:** biến thể **B** (nhãn riêng + 76 khung YouTube), tại `models\ball\own_best.onnx`. Đo trên 88 khung giữ riêng: tìm đúng bóng 84,4%, báo bóng giả 10,7%. Bản A (không YouTube) tại `models\ball\own_best_r2a.onnx` (84,4% / 16,1%); dùng bản A nếu sau này phát hành thương mại. Chi tiết trong `models\ball\README.md`.
- **Dự án dùng cá nhân** nên được dùng dữ liệu YouTube và mô hình tốt hơn.

## Thử dò bóng tinh hơn (Colab, 2026-12-01 tối): KHÔNG tốt hơn, giữ cách cũ
Độ phân giải 1280 và 1280 kèm dò nhiều lần (`tools\colab_pipeline_ownballvar.sh`, kết quả `data\pose2\ownball_var\`) so với 960 hiện dùng, theo bộ chấm nhãn của người dùng: 960 đúng vị trí 74,7% với bóng giả 10,3% (đang dùng, ở `data\pose2\ownball\` và bản sao `ownball_960`); 1280: 73,3% và 10,3%; 1280 + nhiều lần: 72,7% và 17,9%. Không bản nào vượt 960, nên không đổi.

## Khung xương nặng (RTMPose-x 384x288, chạy trên Colab, 2026-12-01 tối)
Đã chạy 23 clip (GPU T4, `tools\colab_pipeline_posex.sh`). Khung xương mới nằm ở `data\pose2\` (đang dùng); bản cân bằng cũ giữ ở `data\pose2_balanced\`, kết quả thô ở `data\pose2x\`. Cổ tay tin cậy tăng rõ (s009: 0% -> 100% khung; s003 thân người 34% -> 100%). Trên 14 clip công khai: 2 ĐÚNG, 1 SAI, 11 không đủ dữ liệu (trước: 14/14 không đủ). SAI duy nhất (Tolo ném phạt, khai tay trái) là do khai nhầm tay, không phải lỗi thật. Ngưỡng vẫn đo trên bản cân bằng: cần hiệu chỉnh lại khi có clip có nhãn. Các test chốt hành vi cũ trỏ tới `data\pose2_balanced\`. Test: 818 đạt.

## Cập nhật cuối 2026-12-01: ba việc codex về cổng chặn (báo cáo: agent_prompts/gates_B_report.md, gates_C_report.md, tests/test_defense_dribble_gates_report.md)
- Đã sửa lỗi thật: tự cắt đoạn động tác (src/action_window.py), khai tay ném (E2/E3/E4), trượt ngang không còn phụ thuộc sự kiện nhảy, lỗi crash clip crossover (D1 cắt khung nhưng bằng chứng bóng giữ nguyên độ dài), thêm vài kiểm tra bóng/sự kiện có điều kiện. Test 815 đạt, 2 bỏ qua. Bộ chấm sự kiện: bóng rời tay từ bóng 3/11 -> 4/11 (gần nhất), 1 -> 2 (duy nhất); các số khác giữ nguyên. Độ bám giáo trình vẫn 33,3%.
- Trên 14 clip công khai: vẫn 14/14 KHÔNG ĐỦ DỮ LIỆU khi tự chạy; chỉ s001 (khai tay phải) ra ĐÚNG; không có SAI nhầm.
- Điểm nghẽn còn lại: các kiểm tra bóng/sự kiện cần ngữ cảnh do người/ứng dụng xác nhận (camera_upright, subject_ball_verified, tay ném); bóng chưa gắn chắc với tay ném. Cách mở khóa: ứng dụng hỏi người dùng vài câu đơn giản (tay thuận, quay thẳng đứng, một người) rồi truyền vào ngữ cảnh; và cần clip quay thật có nhãn để đo độ chính xác.

## ĐÃ HOÀN TẤT (2026-12-01): chạy mô hình B trên 23 clip + đo lại
Ứng viên bóng mới ở `data\pose2\ownball\` (bản cũ giữ ở `data\pose2\ownball_prev\`). Kết quả: đúng vị trí 74,7% (cũ 70,7%), báo giả khi chỉ tính phát hiện thật 10,3% (cũ 17,9%), bóng được theo dõi 64,0% (cũ 66,7%, giảm vì bớt bóng giả). Sự kiện: không đổi (chân rời sàn 8/10, tiếp đất 8/10; bóng rời tay từ bóng chỉ 1/11 nên vẫn dùng ước lượng từ khung xương 9/11). Test: 751 đạt.


## Phát hiện quan trọng (2026-12-01, chiều): hệ thống hầu như không dám kết luận trên clip thật
`tools\eval_false_sai.py` chạy bộ chấm trên 14 clip mẫu công khai (đã có khung xương lưu sẵn, không tốn CPU): **cả 14 đều ra KHÔNG ĐỦ DỮ LIỆU, không clip nào ra ĐÚNG hay SAI**. Nguyên nhân tách theo clip: (a) ném bằng hai tay nên không phân biệt được tay ném (E2/E3); (b) khung xương bị thiếu điểm (NaN) ở clip xa/truyền hình (torso 27 px); (c) clip dài nhiều động tác trong khi quy tắc cần đoạn một động tác; (d) kiểm tra cần bóng/tay/sự kiện chưa có. Đã sửa (a): người dùng/ứng dụng có thể khai tay ném (`--shooting-hand left|right`) và E2/E3 dùng luôn thay vì tự đoán (s001 khai tay phải: ra ĐÚNG, độ phủ P 0,67, độ phủ tổng 0,31 nên bằng chứng vẫn thấp). Việc tiếp: tự cắt clip về đoạn một động tác; xử lý điểm khung xương thiếu; mở khóa kiểm tra cần bóng.

## (Đã làm xong, giữ để tham khảo) Việc đầu tiên đã chuẩn bị
**Chạy mô hình B trên 23 clip để có ứng viên bóng mới, rồi đo lại bộ theo dõi bóng:**
1. `bash tools/colab_pipeline_ownball.sh > tools/colab_pipeline_ownball.log 2>&1 &` (đã trỏ đúng tới `own_best_r2yt.pt`; tự xin GPU, chạy, tải về `data\pose2\ownball_r2yt_out.zip`, tắt máy). Chạy nền, đọc log để theo dõi.
2. Giải nén vào `data\pose2\ownball\` (đổi tên cũ trước nếu muốn giữ), rồi chạy `tools\eval_ball_own.py` (bộ chấm bóng bằng nhãn của bạn) và `tools\eval_events.py` (bộ chấm sự kiện), so với số cũ: bóng được theo dõi 66,7%, đúng vị trí 70,7%, báo giả (phát hiện thật) 17,9%.
3. Chạy lại toàn bộ test: `D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider` (hiện 751 đạt).

## Kết quả đã có (để khỏi làm lại)
| Hạng mục | Kết quả |
|---|---|
| Phân nhóm động tác từ giáo trình | `docs\01_taxonomy_dong_tac.md` (9 nhóm, ~50 động tác) |
| Số động tác chấm được | 54 (một lệnh: `python -m src.judge_video clip.mp4 --action E2`) |
| Độ bám giáo trình (đo cơ học, `tools\tier_audit.py`) | ~33% tổng; 7 động tác ưu tiên ~38%. Không đạt 90%, người dùng chọn mức khả thi |
| Sự kiện (nhãn người dùng, `tools\eval_events.py`) | chân rời sàn 8/10 clip (lệch trung vị 0,5 khung), tiếp đất 8/10 (2 khung), bóng rời tay ước lượng từ khung xương 9/11 (1 khung) |
| Dò bóng (88 khung giữ riêng) | B: 84,4% / báo giả 10,7% |

## Điều cần nhớ
- **Chưa có độ chính xác thật** của kết luận ĐÚNG/SAI: cần clip có nhãn của huấn luyện viên. Người dùng **chưa quay được video** và **thấy việc gán nhãn lỗi kỹ thuật quá khó**: **đừng đề nghị lại**, giữ việc đơn giản và trực quan.
- Mọi giao diện, tài liệu viết cho người dùng phải là **tiếng Việt có dấu**.
- Agy tự đánh giá hay lạc quan: luôn kiểm bằng công cụ cơ học (`verify_traceability.py`, `tier_audit.py`).
- Phiên Colab miễn phí hay bị thu hồi: dùng các script pipeline một lệnh (chạy, nén, tải về cùng lúc).
- Mục tiêu sau cùng có thể là app di động (`docs\18_mobile_roadmap.md`): lõi quy tắc thuần tính toán, ưu tiên chính xác trước, tối ưu tốc độ sau.

## Gợi ý việc tiếp theo (theo giá trị)
1. Hoàn tất bước đo lại ở trên.
2. Khi người dùng quay được video (kịch bản `QUAY_VIDEO_NHANH.md`): chạy cả quy trình và lập bảng kết quả theo từng loại lỗi.
3. Nếu cần nâng chất lượng khung xương: thử RTMPose chế độ `performance`/`x` trên Colab GPU cho các clip khó.
