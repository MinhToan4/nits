# 20 - Hệ thống vừa chấm điểm vừa dạy theo giáo trình (2026-12-02)

Mục tiêu (người dùng, 2026-12-02): đáp ứng **đúng yêu cầu giáo trình BAS 1107 ở mức chuẩn nhất có thể**; hệ thống vừa **dạy học** vừa **chấm điểm** động tác. Luật bóng rổ dùng chung nên áp dụng chung. Tài liệu này tổng hợp hai đợt nghiên cứu (nguồn: bài báo, repo, tài liệu chính thức; mục chưa kiểm chứng ghi **[chưa xác minh]**). Kế hoạch hạ tầng GPU/server: `docs/19_gpu_server_plan.md`.

## 1. Hiện trạng độ bám giáo trình (bảng truy vết, 579 mục)

| Nhóm | Số mục | Ý nghĩa |
|---|---|---|
| PROXY (đo được bằng khung xương) | 192 (33 %) | đã làm |
| UNKNOWN_R (thời điểm, trình tự, bối cảnh) | 200 (35 %) | cần bộ sự kiện/pha |
| UNKNOWN_B (cần bóng, bước chân so với bóng) | 126 (22 %) | cần bóng + chạm tay + bước |
| UNKNOWN_H (bàn tay, ngón, cổ tay) | 60 (10 %) | khó nhất |

## 2. Cách mở khoá phần chưa đo được (xếp theo lợi ích)

| # | Việc | Mở khoá | Cần huấn luyện? | Quyết định |
|---|---|---|---|---|
| 1 | **Bộ sự kiện và pha tự viết** trên khung xương Halpe26: chân rời/chạm đất từ cổ chân-gót-mũi, hạ thấp, điểm tựa (set point), bóng rời tay, kết thúc. Nền đã có (`src/events.py`, `shot_events.py`) | khoảng 30–40 % nhóm R (ước lượng) | Không | **Làm trước** |
| 2 | **Bóng: giữ, rời tay, chạy bước** bằng khoảng cách bóng–cổ tay + sự kiện chân (kiểu luật của blog Roboflow: bóng tách khỏi vùng cổ tay khi đang đi lên) | khoảng 30–50 % nhóm B (ước lượng) | Không | **Làm** |
| 3 | **Giao thức quay chuẩn**: chân máy, nằm ngang, 1080p trở lên, **60 fps**, nhìn nghiêng ~90°, thấy toàn thân + bóng + rổ, một người; thêm clip cận tay | tăng độ tin cậy mọi tiêu chí | Không | **Bắt buộc** hiển thị trong app |
| 4 | **Bàn tay** bằng rtmlib Wholebody/Hand trên ảnh cắt phóng to quanh cổ tay (tâm ≈ cổ tay + 0,25–0,33 × (cổ tay − khuỷu), cắt từ khung hình gốc); chỉ tin khi tay ≥ ~80 px, điểm cao, bóng không che | chỉ mức thô: tay mở/nắm, ngửa/úp, gập cổ tay; **không** đo được "ngón trỏ và giữa" ở clip điện thoại thường | Không | **Thử có cổng chặn**; ngoài cổng ghi "không quan sát được" + hướng dẫn quay cận cảnh |
| 5 | **Mô hình ngôn ngữ-thị giác** (Gemini / Qwen3-VL) kiểm tra tiêu chí nhìn thấy được | tiêu chí thô | Không | **Chỉ thử, không bao giờ làm người chấm.** Nghiên cứu cho thấy gần mức ngẫu nhiên ở chất lượng động tác chi tiết và thiên về trả lời "đúng". Không gửi video trẻ em ra dịch vụ ngoài |
| 6 | Dò sự kiện thời gian (E2E-Spot, T-DEED), 3D (MotionBERT…), SAM 3D Body, WiLoR/HaMeR, Sapiens2 | ít, hoặc cần huấn luyện/giấy phép khó | Có / không | **Bỏ qua** (chưa có bằng chứng giúp chấm kỹ thuật; góc quay xử lý bằng giao thức quay) |

Không có mô hình công bố trọng số nào cho kỹ thuật bóng rổ / chạy bước / giữ bóng: hai mục đầu phải tự viết logic (không cần huấn luyện). Một nguồn cảnh báo luật "bóng đi lên là rời tay" bị đánh lừa bởi giả động tác, nên cần điều kiện kèm (bóng phải tách khỏi tay). Các số liệu độ chính xác VLM nêu ở đây lấy từ báo cáo nghiên cứu, **chưa được tôi đối chiếu bài gốc**.

## 3. Cách chấm điểm (đề xuất `nits-weighted-v1`)

Không dùng mô hình hồi quy điểm (cần điểm của giám khảo; chưa có bộ dữ liệu bóng rổ nào). Dùng **thang tiêu chí minh bạch**, mỗi lá là một phép đo giáo trình:

1. Mỗi tiêu chí `c` có điểm `s_c ∈ [0,1]`: 1 trong dải xanh; giảm tuyến tính còn **0,5 đúng tại ngưỡng lỗi hiện có T**; về 0 tại `2T − g`. Như vậy "SAI" (s < 0,5) và điểm không bao giờ mâu thuẫn. Tiêu chí sự kiện là 0/1.
2. Trọng số 3 (cốt lõi quan trọng), 2 (cốt lõi), 1 (bổ trợ), ghi trong YAML kèm nguồn; nhờ 2–3 giáo viên TDTT xếp hạng về sau.
3. Điểm đầu `S = 10·Σ(w·s)/Σw` chỉ tính trên tiêu chí **đã đo được**. Tiêu chí không quan sát được bị bỏ khỏi cả tử và mẫu (không tính 0, không tính đủ); chỉ hiện điểm khi độ phủ ≥ 50 % (khớp ngưỡng `coverage_P` hiện nay).
4. Luôn kèm **độ phủ** và **khoảng** `[thấp, cao]` (cận dưới coi mục chưa đo là 0, cận trên coi là đủ). Tiêu chí gần ngưỡng trong sai số đo (±3 khung) ghi "gần ngưỡng", không coi là lỗi.
5. Ràng buộc: SAI → tối đa 6,9; ĐÚNG → tối thiểu C; không đủ dữ liệu → `score = null` kèm lý do.
6. Làm tròn 0,5; nếu khoảng rộng hơn 2 điểm chỉ hiện bậc + "đo được X/Y tiêu chí".
7. Bậc theo Thông tư 08/2021/TT-BGDĐT (đại học): A 8,5–10; B 7,0–8,4; C 5,5–6,9; D 4,0–5,4; F dưới 4,0. Với học sinh dùng nhãn rèn luyện (Tốt, Khá, Đạt, Cần luyện thêm). Quy định chấm điểm TDTT phổ thông **[chưa xác minh]**.
8. Nhãn gọi đúng: **"Điểm khung xương (X/Y tiêu chí đo được)"**, trạng thái `provisional_uncalibrated` (ngưỡng phần lớn là ước lượng). Chưa dùng làm điểm chính thức.

Bổ sung vào JSON kết quả (tăng `schema_version` bản nhỏ):
`score{scheme,status,value_10,range_10,band_vi,coverage_weight_P,n_evaluated,n_total,withheld_reason,cap_applied}`,
`criteria[{id,name_vi,tier,core,weight,status,s,s_lo,s_hi,value,unit,bands,threshold_source,reason_not_observed,textbook_lines}]`,
`feedback{primary,secondary,positive,suppressed,recapture_tips,llm_used,template_id}`,
`session{attempt_index,criterion_history,next_focus,mode}`.

## 4. Quy tắc phản hồi để dạy (bằng chứng từ khoa học học vận động)

1. Không chỉ hiện điểm/đúng-sai: luôn kèm hình khung then chốt có đường/góc đo và câu sửa. (Tổng quan trong giáo dục thể chất: phản hồi hình ảnh/sửa lỗi có hiệu quả vừa phải; chỉ nói bằng lời hoặc chỉ đánh giá thì không rõ.)
2. Tối đa **1 lỗi chính + 1 lỗi phụ** mỗi lần; xếp theo cốt lõi → vượt ngưỡng nhiều → độ tin cậy → pha sớm. (Giả thuyết thiết kế, bằng chứng yếu.)
3. Giảm dần phản hồi: đầy đủ với tiêu chí mới; tiêu chí đã vào dải xanh thì thôi nhắc; tóm tắt sau mỗi khối ~5 lần. (Bằng chứng phòng thí nghiệm, người lớn; số 5 là ước đoán.)
4. Lời sửa theo hướng kết quả bên ngoài khi tự nhiên ("đưa bóng bay vòng cung cao hơn về phía vành"), kèm tên tiêu chí giáo trình. (Bằng chứng gây tranh cãi, hiệu ứng có thể nhỏ.)
5. Hiện số đo thật + dải đích + trích nguyên văn dòng giáo trình.
6. Có chế độ so sánh với tư thế chuẩn và **lần tốt nhất của chính người học**; chậm/từng khung là công cụ xem, không dùng để biện minh điểm.
7. Luôn có **một điểm tích cực thật** (tiêu chí đã đo và đạt); không khen điều chưa đo.
8. "Không quan sát được" biến thành hướng dẫn quay lại ("quay ngang, thấy toàn thân"), **không** thành lỗi.
9. Luyện tập thích ứng: tiêu chí xanh 3/5 lần gần nhất thì chuyển tiêu chí khác hoặc tăng độ khó; xấu đi 2 lần liên tiếp thì lùi về bài đơn giản. (Ngưỡng là ước đoán.)
10. Trẻ em: phiên ngắn, một gợi ý, giọng tích cực, không bảng xếp hạng; mỗi mã lỗi ghép 1–2 bài tập do giáo viên TDTT soạn (chưa có bằng chứng ủng hộ bài tập cụ thể).

**Lời giải thích:** câu chữ dựng từ **mẫu tiếng Việt + số đo + trích giáo trình**; mô hình ngôn ngữ nếu dùng chỉ diễn đạt lại với điều kiện mọi con số phải có trong đầu vào, nhiệt độ 0, sai thì lùi về mẫu, và đánh dấu `llm_used`. Một nghiên cứu (FormCoach) ghi mô hình ngôn ngữ-thị giác nhìn video tự nhận lỗi bịa lỗi rất nhiều, nên số đo luôn do mã tính. Giáo viên TDTT duyệt toàn bộ mẫu.

## 5. Kiểm chứng (khi có điều kiện, không ép bây giờ)

| Giai đoạn | Làm gì | Cỡ mẫu gợi ý |
|---|---|---|
| 0 (không cần nhãn, làm được ngay) | Điểm phải giảm khi làm xấu số đo; bất biến khi đổi độ phân giải/fps; so cùng cú ném quay từ 2 vị trí (ICC, Bland-Altman); hạ tiêu chí không ổn định xuống "không đo được" | ≥ 30 cú mỗi động tác |
| 1 | 2–3 giáo viên chấm mù cùng các clip; Fleiss kappa/ICC; hiệu chỉnh ngưỡng và trọng số theo đồng thuận | ≥ 30 clip mỗi động tác |
| 2 | Nhóm đã tập so với người mới | ~26–64 mỗi nhóm |
| 3 | Test–retest, sai khác nhỏ nhất đo được | ≥ 30 |
| 4 | Hiệu quả học tập (có nhóm đối chứng) | ≥ ~60 mỗi nhánh |

Cách nói an toàn: "điểm khung xương", "ước lượng", "bản thử nghiệm", "chưa thay thế giáo viên"; không công bố % chính xác khi chưa có chuẩn đối chiếu; không dùng làm điểm chính thức trước khi qua giai đoạn 1 và 3. Người dùng hiện chưa quay video và thấy gán nhãn lỗi kỹ thuật quá khó, nên giai đoạn 1 trở đi chỉ khi có giáo viên tham gia; giai đoạn 0 làm được bằng clip PLOS và các clip đã có.

## 6. Dữ liệu cá nhân, trẻ em (Việt Nam)

Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 hiệu lực từ 1/1/2026 (Nghị định 356/2025/NĐ-CP hướng dẫn) **[chưa xác minh bản văn]**; dữ liệu trẻ em cần sự đồng ý của cha mẹ (từ 7 tuổi cần cả trẻ), dữ liệu sinh trắc có bảo vệ riêng, chuyển ra nước ngoài cần đánh giá tác động. Biện pháp: chỉ lưu khung xương, xoá video sau xử lý; đồng ý qua trường/giáo viên; **không gửi video trẻ em tới dịch vụ ngoài**; không quảng cáo/SDK phân tích; không bảng xếp hạng có tên; hỏi ý kiến pháp lý trước khi phát hành. Mục này không thay thế tư vấn pháp lý.

## 7. Thứ tự làm tiếp

1. Hoàn tất tối ưu GPU (đang kiểm chứng FP16 + dò người thưa trên Colab).
2. Lõi chấm điểm `nits-weighted-v1` + lược đồ JSON mới + test (thuần tính toán, ngưỡng YAML).
3. Mở rộng bộ sự kiện/pha (R) và bóng-giữ-rời-chạy bước (B) cho 7 động tác ưu tiên; đo lại độ phủ bằng bảng truy vết.
4. Cổng thử bàn tay (rtmlib) trên Colab với ảnh cắt phóng to.
5. Lớp phản hồi dạy học (mẫu tiếng Việt, hình khung then chốt có chú thích, lịch sử nhiều lần tập).
6. Dịch vụ FastAPI + giao thức quay trong app.
