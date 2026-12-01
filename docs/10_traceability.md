# BÁO CÁO KIỂM TOÁN ĐỘ TRUNG THỰC KỸ THUẬT (FIDELITY AUDIT REPORT)
# MA TRẬN TRUY XUẤT NGUỒN GỐC & ĐÁNH GIÁ CƠ SINH HỌC TOÀN DIỆN CHƯƠNG 2

**Đơn vị kiểm định:** Kiểm toán viên Độc lập (Independent Fidelity Auditor)  
**Tài liệu đối chiếu nguồn (Ground Truth):** Giáo trình Bóng rổ (`D:\NITS\docs\source_text\giao_trinh_bong_ro.txt`), Chương 2: *Kỹ thuật bóng rổ* (dòng 98–771).  
**Hiện thực được kiểm toán:** Toàn bộ mã nguồn kiểm định tại [src/rules/](file:///D:/NITS/src/rules/) (`judge.py`, `defense.py`, `dribble_move.py`, `passing.py`, `layup.py`, `verdict.py`, `registry.py` và các tệp cấu hình `*_thresholds.yaml`).  
**Tài liệu thiết kế đối chiếu:** [01_taxonomy_dong_tac.md](file:///D:/NITS/docs/01_taxonomy_dong_tac.md), [04_rules_e2_e3.md](file:///D:/NITS/docs/04_rules_e2_e3.md), [05_defense.md](file:///D:/NITS/docs/05_defense.md), [05_dribble_move.md](file:///D:/NITS/docs/05_dribble_move.md), [05_layup.md](file:///D:/NITS/docs/05_layup.md), [05_passing.md](file:///D:/NITS/docs/05_passing.md), [05_verdict.md](file:///D:/NITS/docs/05_verdict.md), [08_taxonomy_qa.md](file:///D:/NITS/docs/08_taxonomy_qa.md).

---

## MỤC LỤC
1. [Phần 1: Ma trận truy xuất nguồn gốc (Traceability Matrix)](#phan-1-ma-tran-truy-xuat-nguon-goc-traceability-matrix)
   - [1.1. Nhóm MVP Actions (Đào sâu chi tiết 100% từng Tiêu chí & Lỗi)](#11-nhom-mvp-actions-dao-sau-chi-tiet-100-tung-tieu-chi--loi)
   - [1.2. Nhóm các kỹ thuật còn lại trong Chương 2](#12-nhom-cac-ky-thuat-con-lai-trong-chuong-2)
2. [Phần 2: Danh sách các mâu thuẫn trực tiếp (Contradictions)](#phan-2-danh-sach-cac-mau-thuan-truc-tiep-contradictions)
3. [Phần 3: Danh sách các kiểm tra tự chế ngoài giáo trình (Not-in-Textbook Checks)](#phan-3-danh-sach-cac-kiem-tra-tu-che-ngoai-giao-trinh-not-in-textbook-checks)
4. [Phần 4: Bảng tổng hợp độ bao phủ theo nhóm động tác (Coverage Summary Table)](#phan-4-bang-tong-hop-do-bao-phu-theo-nhom-dong-tac-coverage-summary-table)
5. [Phần 5: Danh mục khắc phục theo mức độ ưu tiên (Prioritised Fix List)](#phan-5-danh-muc-khac-phuc-theo-muc-do-uu-tien-prioritised-fix-list)

---

## PHẦN 1: MA TRẬN TRUY XUẤT NGUỒN GỐC (TRACEABILITY MATRIX)

### Quy ước phân loại trạng thái (Status):
- **IMPLEMENTED**: Khung xương (Pose 2D COCO-17) đo trực tiếp đúng bản chất cơ sinh học được mô tả.
- **PROXY**: Đo một đại lượng gián tiếp thay thế; nêu rõ đại lượng đo và mức độ phản ánh thực tế.
- **UNKNOWN-by-design**: Không thể đo từ Pose 2D (cần bóng `Tier B`, bàn tay/ngón tay `Tier H`, tiếp xúc chân/luật thời gian `Tier R`); đã được mã nguồn khai báo tường minh lý do từ chối đánh giá.
- **MISSING**: Tiêu chí hoặc lỗi có trong giáo trình nhưng mã nguồn bỏ qua hoàn toàn, không có hàm kiểm tra và không có mục `unknown` tương ứng.
- **NOT-IN-TEXTBOOK**: Tiêu chí hoặc lỗi do mã nguồn/thiết kế tự nghĩ ra, không có trong nguyên văn giáo trình.

---

### 1.1. Nhóm MVP Actions (Đào sâu chi tiết 100% từng Tiêu chí & Lỗi)

#### 1.1.1. E2 – Tại chỗ ném rổ một tay trên cao (Dòng 449–482)
Tệp hiện thực: [src/rules/judge.py](file:///D:/NITS/src/rules/judge.py), [src/rules/thresholds.yaml](file:///D:/NITS/src/rules/thresholds.yaml)

| Mã | Loại | Trích dẫn Giáo trình & Dòng | Hiện thực trong mã nguồn | Trạng thái | Ghi chú độ trung thực (Fidelity Note) |
|---|---|---|---|---|---|
| E2 | Tiêu chí | "Hai chân đứng rộng bằng vai, chân trước sau, tay nào ném rổ thì chân đó đứng trước, trọng tâm dồn vào chân trước." (dòng 453) | [judge.py:213-218](file:///D:/NITS/src/rules/judge.py#L213-L218); YAML `leading_foot: 0.12` | **PROXY** | Chiếu mặt phẳng ảnh (sagittal profile). Tính `lead = direction * (ankle_lead)` trên trục x. Đúng chiều logic: chân ném phải ở trước. Tuy nhiên độ rộng 2 chân và dồn trọng tâm không đo được trên 2D. |
| E2 | Tiêu chí | "Hai tay cầm bóng trước ngực, các ngón tay mở tự nhiên, hai khuỷu tay co ép sát hai bên sườn, mắt nhìn hướng ném." (dòng 453) | [judge.py:177-183](file:///D:/NITS/src/rules/judge.py#L177-L183); YAML `flare: 0.6`, `frontal_width: 0.45` | **PROXY** | Kiểm tra `flare = abs(elbow_x - wrist_x)` góc chính diện. Đúng chiều: phạt khuỷu tay bạnh ra ngoài (>0.6 torso). Ngón tay mở và hướng nhìn mắt là Tier H/X, không đo được. |
| E2 | Tiêu chí | "2 tay đưa bóng theo đường xiên lên bên trán trước mắt bên tay ném, cách trán 5cm" (dòng 454) | [judge.py:164-171](file:///D:/NITS/src/rules/judge.py#L164-L171); YAML `forehead_offset: 0.12`, `set_distance: 0.65` | **PROXY** | Dùng khoảng cách cổ tay đến trán làm proxy cho bóng đến trán (`nose - 0.12 torso`). 5cm 3D biến dạng trên 2D nên code dùng ngưỡng chuẩn hóa 0.65 torso. Đúng chiều không gian nhưng độ chính xác phụ thuộc góc quay. |
| E2 | Tiêu chí | "tay ném đặt dưới bóng, bàn tay xoè rộng tự nhiên các ngón tay bám vào bóng tay không ném đỡ bên cạnh quả bóng, khuỷu tay hướng rổ." (dòng 454) | [judge.py:173-176](file:///D:/NITS/src/rules/judge.py#L173-L176); YAML `elbow_below: 0.35`; [judge.py:199](file:///D:/NITS/src/rules/judge.py#L199) | **PROXY** (cho khuỷu); **UNKNOWN-by-design** (cho tay bám bóng) | `elbow_height` phạt nếu khuỷu tay tụt quá thấp dưới vai (`elbow_y - shoulder_y > 0.35`). Đúng chiều. Bàn tay xòe, ngón tay bám bóng và tay đỡ bên cạnh bóng khai báo UNKNOWN (`wrist_flexion_ball`, Tier H). |
| E2 | Tiêu chí | "Sau khi đưa bóng tới vị trí trên vai thì đồng thời hạ thấp trọng tâm, sau đó 2 chân đạp đất tạo nên lực chuyển qua thân tới cánh tay đến cẳng tay." (dòng 455) | [judge.py:245-280](file:///D:/NITS/src/rules/judge.py#L245-L280); YAML `chain_lag: 0.4`, `chain_reversal: 0.15` | **PROXY** | Đo thứ tự đỉnh vận tốc góc: gối -> hông -> khuỷu -> cổ tay đi lên. Đúng chiều chuỗi động học duỗi từ dưới lên trên. Ngưỡng đảo chiều (-0.15s) và trễ tối đa (0.4s) hợp lý về cơ sinh học. |
| E2 | Tiêu chí | "Khi tay gần thẳng hết thì dùng sức của cổ tay và các ngón tay gập miết theo bóng. Bóng ra tay cuối cùng là 2 ngón trỏ và giữa." (dòng 455) | [judge.py:199](file:///D:/NITS/src/rules/judge.py#L199) | **UNKNOWN-by-design** | Khai báo rõ ràng: `wrist_flexion_ball` ("COCO-17 has no fingers/hand orientation or ball: flexion, spin and true release unknown", Tier H). Không cố tình bịa proxy đo góc ngón tay. |
| E2 | Tiêu chí | "Sau khi bóng bay ra thân người vươn lên cao và trọng tâm dồn vào chân trước. Do sức miết của các ngón tay, bóng xoáy ngược trở lại theo trục ngang." (dòng 455) | [judge.py:198](file:///D:/NITS/src/rules/judge.py#L198) | **UNKNOWN-by-design** | Quỹ đạo xoáy ngược và bay của bóng thuộc `Tier B`, khai báo UNKNOWN (`ball_release`). |
| E2 | Lỗi E2a | "1. Cầm bóng không đúng, đặt bóng không đúng vị trí, tư thế chuẩn bị không đúng. (sửa: chân cùng bên tay ném đứng ở trước...)" (dòng 462) | [judge.py:218](file:///D:/NITS/src/rules/judge.py#L218); mã lỗi `E2a` | **PROXY** | Chỉ phạt lỗi chân ném đặt lùi ra sau (`lead < -0.12`). Không phát hiện được lỗi cầm bóng sai (Tier H/B). |
| E2 | Lỗi E2b | "2. Đường bóng đi thấp không nâng được khuỷu tay khi ném rổ. Do: - Không nắm được nguyên lý kỹ thuật. - Duỗi cẳng tay quá sớm - Góc độ ra tay quá nhỏ không phù hợp." (dòng 465–470) | [judge.py:175, 180, 272](file:///D:/NITS/src/rules/judge.py#L175); mã lỗi `E2b` | **PROXY** | Phát hiện 3 yếu tố: 1) Khuỷu tụt thấp (`elbow_below`); 2) Khuỷu bạnh (`flare`); 3) Duỗi cẳng tay quá sớm (`early_forearm` = đỉnh vận tốc khuỷu đi trước gối >0.15s). Rất sát với phân tích nguyên nhân của giáo trình. |
| E2 | Lỗi E2c | "4. Không gập được cổ tay và miết ngón tay theo bóng. Nguyên nhân: - Do chưa có cảm giác gập cổ tay... - Động tác tay cuối cùng không đúng." (dòng 471) | [judge.py:191, 194](file:///D:/NITS/src/rules/judge.py#L191); mã lỗi `E2c`; YAML `release_angle: 145.0`, `wrist_head_margin: 0.0` | **PROXY** *(MÂU THUẪN BẢN CHẤT)* | **Lệch khớp kiểm tra:** Giáo trình nói lỗi gập cổ tay/miết ngón tay, nhưng code lại kiểm tra độ duỗi khớp khuỷu (`release_angle < 145°`) và cổ tay cao hơn mũi (`wrist_above_head < 0`). Code tự đặt tên lỗi là "Tay chưa duỗi/cổ tay chưa qua đầu". |
| E2 | Lỗi E2d | "3. Phối hợp động tác không nhịp nhàng, không phối hợp được lực của toàn thân để đẩy bóng đi xa. Do: - Do chưa sử dụng đúng thứ tự dùng lực khi ném..." (dòng 476) | [judge.py:276](file:///D:/NITS/src/rules/judge.py#L276); mã lỗi `E2d` | **PROXY** | Đánh giá sai lệch thứ tự truyền lực chuỗi động học (`chain_0/1/2`). Phản ánh trung thực nguyên nhân cốt lõi "chưa sử dụng đúng thứ tự dùng lực". |

---

#### 1.1.2. E3 – Nhảy ném rổ một tay trên cao (Dòng 483–505)
Tệp hiện thực: [src/rules/judge.py](file:///D:/NITS/src/rules/judge.py), [src/rules/thresholds.yaml](file:///D:/NITS/src/rules/thresholds.yaml)

| Mã | Loại | Trích dẫn Giáo trình & Dòng | Hiện thực trong mã nguồn | Trạng thái | Ghi chú độ trung thực (Fidelity Note) |
|---|---|---|---|---|---|
| E3 | Tiêu chí | "TTCB: Hai chân đứng rộng bằng vai, trọng tâm thấp, hai gối khuỵu. Hai tay cầm bóng để ở phía trước ngang thắt lưng." (dòng 487) | Không có kiểm tra riêng | **MISSING** | `judge.py` không kiểm tra tư thế gập gối hay độ cao tay tại TTCB trước khi nhảy của E3. |
| E3 | Tiêu chí | "Khi ném: Đạp mạnh 2 chân nhảy thẳng lên thân người hướng về hướng ném." (dòng 488) | [judge.py:289-292](file:///D:/NITS/src/rules/judge.py#L289-L292); YAML `jump_height: 0.18` | **PROXY** | Kiểm tra độ nâng của háng (`jump >= 0.18 torso`). Đúng chiều bật nhảy. Không đo được lực đạp đối xứng của 2 bàn chân. |
| E3 | Tiêu chí | "Đồng thời với động tác bật nhảy, hai tay chuyển bóng từ thắt lưng sang tay ném rổ và lên trên đầu bên tay ném, tay còn lại giữ bóng phía bên cạnh." (dòng 488) | [judge.py:130-142](file:///D:/NITS/src/rules/judge.py#L130-L142); YAML `arm_margin: 0.03` | **PROXY** | Xác định tay ném bằng cổ tay vươn cao nhất; không theo dõi đường đi của bóng từ thắt lưng lên đầu. |
| E3 | Tiêu chí | "Khi bật nhảy lên không, người lên đến điểm cao nhất thì hướng bóng vào rổ duỗi tay về trước lên cao gập cổ tay và miết ngón tay... Bóng ra tay phải kịp thời khi người nhảy lên đến điểm cao nhất và dừng lại" (dòng 488, 493) | [judge.py:295](file:///D:/NITS/src/rules/judge.py#L295); YAML `apex_lag: 0.17` | **PROXY** | Đo độ lệch thời gian giữa điểm release proxy (cổ tay duỗi cao nhất) và đỉnh hông (`apex`). Đúng chiều triết lý "ném ở đỉnh nhảy". Cổ tay gập/ngón miết là `Tier H` (unknown). |
| E3 | Tiêu chí | "Tay trái rời bóng vào thời điểm khi bắt đầu động tác duỗi thẳng tay phải" (dòng 488) | [judge.py:68, 199](file:///D:/NITS/src/rules/judge.py#L68) | **UNKNOWN-by-design** | Thuộc `Tier H/B`, cần nhận diện thời điểm bàn tay rời bóng. |
| E3 | Tiêu chí | "Khi nhảy ném rổ phải nhảy thẳng không lao người về trước." (dòng 494) | [judge.py:299](file:///D:/NITS/src/rules/judge.py#L299); YAML `horizontal_drift: 0.6` | **PROXY** *(MÂU THUẪN HƯỚNG)* | **Sai hướng cơ sinh học:** Giáo trình cấm "lao người về trước" (chiều sâu sân / trục z). Code lấy `abs(hip_end_x - hip_start_x)` trên mặt phẳng ảnh 2D (trục x). Phạt cả trôi sang ngang và trôi lùi ra sau, mâu thuẫn với biến thể Fadeaway (dòng 503). |
| E3 | Tiêu chí | "Ném rổ khi nhảy được thực hiện bằng cách nghiêng thân người ra sau cũng được áp dụng... (Fadeaway)" (dòng 503) | Không có xử lý riêng | **MISSING** | Code không hỗ trợ biến thể ngả sau; người nhảy fadeaway hợp lệ sẽ bị phạt lỗi trôi dạt (`E3c`). |
| E3 | Lỗi E3a | "1. Bóng ra tay không chính xác thường muộn. Khi cầm bóng ném rổ không chắc chắn" (dòng 496) | [judge.py:295](file:///D:/NITS/src/rules/judge.py#L295); mã lỗi `E3a` | **PROXY** *(MÂU THUẪN ĐIỀU KIỆN)* | Code dùng `abs(lag) > 0.17s`, phạt cả ném **quá sớm** và **quá muộn** dưới mã `E3a`, trong khi giáo trình chỉ định danh lỗi là "thường muộn". |
| E3 | Lỗi E3b | "2. Phối hợp không nhịp nhàng toàn thân nên lực tác dụng vào bóng yếu." (dòng 499) | [judge.py:245-280](file:///D:/NITS/src/rules/judge.py#L245-L280); kiểm tra `kinetic_chain` | **PROXY** | Đánh giá trễ chuỗi động học hông-gối-tay. Đúng chiều bản chất phối hợp lực. |
| E3 | Lỗi E3c | "Lao người về trước khi nhảy ném" (rút ra từ phần lưu ý dòng 494) | [judge.py:299](file:///D:/NITS/src/rules/judge.py#L299); mã lỗi `E3c` | **PROXY** *(MÂU THUẪN)* | Lỗi tự trích từ dòng 494, nhưng đo bằng trôi dạt trục ngang ảnh 2D thay vì hướng lao trước trong không gian 3D. |

---

#### 1.1.3. E4 – Di động 2 bước ném rổ một tay trên cao (Lên rổ / Layup) (Dòng 506–536)
Tệp hiện thực: [src/rules/layup.py](file:///D:/NITS/src/rules/layup.py), [src/rules/layup_thresholds.yaml](file:///D:/NITS/src/rules/layup_thresholds.yaml)

| Mã | Loại | Trích dẫn Giáo trình & Dòng | Hiện thực trong mã nguồn | Trạng thái | Ghi chú độ trung thực (Fidelity Note) |
|---|---|---|---|---|---|
| E4 | Tiêu chí | "lần dẫn cuối cuối mạnh hơn bình thường sau đó bật lên trên không hai tay bắt bóng và giữ ngang thắt lưng bên phải" (dòng 510) | [layup.py:231](file:///D:/NITS/src/rules/layup.py#L231) (`last_dribble`); [layup.py:254](file:///D:/NITS/src/rules/layup.py#L254); YAML `airborne_contacts: 0` | **UNKNOWN-by-design** (lực dẫn); **IMPLEMENTED** (bắt bóng trên không - Tier R) | Lực dẫn cuối cần bóng (`Tier B`, unknown). Tiêu chí bật lên trên không ôm bóng được kiểm tra qua mảng tiếp xúc: `contacts[gather].sum() == 0`. Đúng tuyệt đối với nguyên văn. |
| E4 | Tiêu chí | "sau đó rơi xuống bằng chân phải (đối với người ném bằng tay phải còn tay trái thì ngược lại), bước chân bắt bóng dài và thấp." (dòng 510) | [layup.py:270, 273](file:///D:/NITS/src/rules/layup.py#L270); YAML `step_ratio: 1.1`, `low_margin: 0.12` | **IMPLEMENTED / PROXY** (Tier R) | Kiểm tra `d1 / d2 >= 1.1` (bước 1 dài hơn bước 2 tối thiểu 10%) và độ hạ thấp háng `hip1 - hip2 <= 0.12`. Chiều ngưỡng hoàn toàn khớp ("dài và thấp"). |
| E4 | Tiêu chí | "Chân phải chạm đất do quán tính, trọng tân di chuyển từ sau ra trước, chân trái bước lên một bước ngắn hơn, chân trái rơi xuống đất bằng gót sau đó là cả bàn chân." (dòng 510) | [layup.py:270](file:///D:/NITS/src/rules/layup.py#L270) | **PROXY** (bước ngắn); **UNKNOWN-by-design** (đặt gót - Tier R) | Bước 2 ngắn hơn bước 1 được kiểm soát qua `step_ratio`. Đặt chân từ gót sang cả bàn chân không đo được nếu không có foot keypoints. |
| E4 | Tiêu chí | "Khi chân trái chạm đất còn đặt cả bàn chân và khi trọng tâm cơ thể còn ở phía sau, chân trái đạp mạnh giậm nhảy (đạp chếch về trước)." (dòng 511) | [layup.py:289](file:///D:/NITS/src/rules/layup.py#L289); YAML `opposite_foot: 1` | **IMPLEMENTED** (Tier R) | Kiểm tra chân giậm nhảy cuối cùng phải ngược bên với tay ném (`foot != hand`). Đúng tuyệt đối với giáo trình. |
| E4 | Tiêu chí | "dùng sức nâng đùi phải lên trên, khi đùi phải song song với mặt phẳng đất thì đột nhiên dừng lại, đồng thời bóng được đưa từ thắt lưng lên vai chuẩn bị ném rổ." (dòng 511) | [layup.py:293](file:///D:/NITS/src/rules/layup.py#L293); YAML `knee_parallel: 0.25` | **IMPLEMENTED / PROXY** (Tier P/R) | Kiểm tra gối chân lăng nâng lên ngang mức hông (`knee_y - hip_y <= 0.25 torso`). Chiều ngưỡng đúng ("đùi song song mặt đất"). Đường bóng đưa từ thắt lưng lên vai là Tier B (unknown). |
| E4 | Tiêu chí | "Khi người bật lên đến điểm cao nhất, và thân người đã giữ được thăng bằng, thì nâng khuỷu tay lên cao... đẩy bóng đi về phía rổ, đồng thời tay trái rời khỏi bóng, hạ đùi phải." (dòng 512) | [layup.py:318, 322](file:///D:/NITS/src/rules/layup.py#L318); YAML `apex_lag: 0.17`, `max_lean: 35.0` | **PROXY** (apex, nghiêng thân); **UNKNOWN-by-design** (tay rời bóng) | Kiểm tra ra tay tại đỉnh nhảy (`apex_lag`) và độ nghiêng thân người không quá 35°. Rời tay và hạ đùi trùng khớp thuộc Tier H/B. |
| E4 | Tiêu chí | "Khi hạ đùi phải thì bóng ra tay, tay cuối cùng chạm bóng là ở 2 ngón trỏ và giữa trước khi người ở điểm cao nhất rơi xuống." (dòng 513) | [layup.py:234](file:///D:/NITS/src/rules/layup.py#L234) | **UNKNOWN-by-design** | Chi tiết ngón tay rời bóng và nhịp hạ đùi khai báo UNKNOWN (`finger_roll`, Tier H). |
| E4 | Tiêu chí | "Kết thúc động tác hai chân rơi xuống đất cùng 1 lúc, tiếp xúc đất bằng nửa bàn chân trên sau đó bằng cả bàn chân để giảm chấn động và tránh chấn thương" (dòng 513) | [layup.py:308](file:///D:/NITS/src/rules/layup.py#L308); YAML `landing_lag: 0.1` | **IMPLEMENTED** (Tier R) | Đo độ chênh lệch thời điểm tiếp đất giữa chân trái và phải (`landing_lag <= 0.1s`). Phản ánh trung thực yêu cầu "hai chân rơi xuống đất cùng 1 lúc". |
| E4 | Lỗi E4a | "1. Bước chân không đúng, phạm luật chạy bước. Nguyên nhân: Không nắm nguyên lý; bắt bóng quá sớm; dẫn chỉ nhìn bóng..." (dòng 515) | [layup.py:252, 254, 270, 273, 289, 294, 308](file:///D:/NITS/src/rules/layup.py#L252); mã lỗi `E4a` | **IMPLEMENTED / PROXY** (Tier R) | Gán nhãn `E4a` cho: >2 bước chạm đất, ôm bóng khi chân chạm đất, bước 1 không dài hơn bước 2, chân giậm sai bên, không nâng đùi, tiếp đất không đồng thời. Rất chặt chẽ. |
| E4 | Lỗi E4b | "2. Khi di chuyển ném rổ vội vàng không chuẩn xác. Nguyên nhân: Lao về trước không dừng trên không; chưa đến điểm cao nhất đã đẩy bóng; bóng rời tay muộn." (dòng 521) | [layup.py:303, 318, 322](file:///D:/NITS/src/rules/layup.py#L303); mã lỗi `E4b`; YAML `min_flight: 0.2`, `apex_lag: 0.17`, `max_lean: 35.0` | **PROXY** (Tier R/P) | Phạt thời gian bay trên không quá ngắn (<0.2s), ra tay lệch đỉnh nhảy (>0.17s) hoặc thân nghiêng quá mức (>35°). Khớp chính xác với nguyên nhân "vội vàng, không dừng trên không, chưa tới đỉnh đã ném". |
| E4 | Lỗi E4c | "3. Bắt bóng ném rổ không chắc. (sửa: Cầm bóng bằng 2 tay, khi đưa bóng lên vai, tay không ném rổ phải đỡ bên cạnh bóng...)" (dòng 527) | [layup.py:326](file:///D:/NITS/src/rules/layup.py#L326); mã lỗi `E4c`; YAML `support_distance: 0.6` | **PROXY** (Tier B) | Đo khoảng cách 2 cổ tay tại thời điểm gather (`distance > 0.6 torso`). Proxy gián tiếp cho việc tay phụ không áp sát đỡ bóng. |
| E4 | Lỗi E4d | "4. Khả năng phối hợp động tác không nhịp nhàng toàn thân." (dòng 529) | Gom chung vào các lỗi E4a, E4b | **PROXY** | Giáo trình mô tả chung chung, hệ thống đã cụ thể hóa thành các chỉ số bước và chuỗi bay. |

---

#### 1.1.4. D1 – Kỹ thuật dẫn bóng tại chỗ và di chuyển (Dòng 371–391)
Tệp hiện thực: [src/rules/dribble_move.py](file:///D:/NITS/src/rules/dribble_move.py), [src/rules/dribble_move_thresholds.yaml](file:///D:/NITS/src/rules/dribble_move_thresholds.yaml)

| Mã | Loại | Trích dẫn Giáo trình & Dòng | Hiện thực trong mã nguồn | Trạng thái | Ghi chú độ trung thực (Fidelity Note) |
|---|---|---|---|---|---|
| D1 | Tiêu chí | "TTCB hai gối khuỵu trọng tâm thấp, thân lao về trước và hơi nghiêng về phía có bóng, mắt qua sát trên sân" (dòng 375) | [dribble_move.py:182-185, 187-201](file:///D:/NITS/src/rules/dribble_move.py#L182-L185); YAML `upright_knee: 165.0`, `head_down: 0.15` | **PROXY** | `knee_flexion` phạt góc gối >165° (đứng quá thẳng). `head_pitch` phạt mũi thấp hơn tai >0.15 torso ở góc nghiêng (cúi đầu). Chiều đúng. Độ nghiêng thân về phía bóng chưa được kiểm tra. |
| D1 | Tiêu chí | "bàn tay xoè rộng tự nhiên, cánh tay, cổ tay và các ngón tay thả lỏng tự nhiên." (dòng 375) | [dribble_move.py:205](file:///D:/NITS/src/rules/dribble_move.py#L205) | **UNKNOWN-by-design** | Thuộc `Tier H` (`wrist_stiffness`). COCO-17 không có khớp bàn tay và ngón tay. |
| D1 | Tiêu chí | "Khi dẫn lấy khuỷu tay làm trụ, bóng nảy lên ngang tới thắt lưng thì chủ động đưa tay đón bóng, dùng lực hoãn xung thông qua cổ tay rồi tới các ngón tay... miết bóng xuống đất." (dòng 376) | [dribble_move.py:208-223](file:///D:/NITS/src/rules/dribble_move.py#L208-L223); YAML `wrist_prominence: 0.12`, `cycle_spacing: 0.15` | **PROXY** (nhịp tay); **MISSING** (khuỷu làm trụ); **UNKNOWN-by-design** (hoãn xung cổ tay) | Nhận diện chu kỳ dập dềnh của cổ tay quanh hông. Tuy nhiên tiêu chí "lấy khuỷu tay làm trụ" (cố định vai, chỉ chuyển động cẳng tay) bị **bỏ sót hoàn toàn** trong code. Lực miết cổ tay/ngón tay thuộc Tier H. |
| D1 | Tiêu chí | "Khi dẫn bóng cao tay tại chỗ điểm tiếp xúc tay trên bóng. Khi dẫn bóng di chuyển về trước điểm tiếp xúc tay về nửa sau của bóng" (dòng 377) | [dribble_move.py:222-226](file:///D:/NITS/src/rules/dribble_move.py#L222-L226); YAML `wrist_high: -0.1`, `moving_speed: 0.45` | **PROXY** | Phân loại dẫn cao/thấp qua độ cao cực đại cổ tay so với hông; tại chỗ/di chuyển qua vận tốc hông. Điểm chạm nửa sau bóng thuộc Tier B (unknown). |
| D1 | Tiêu chí | "khi di chuyển thì điểm rơi của bóng bao giờ cũng phải ở phía trước, bên cạnh chân cùng bên tay dẫn, đồng thời phải lấy người yểm hộ cho bóng" (dòng 377) | [dribble_move.py:204](file:///D:/NITS/src/rules/dribble_move.py#L204) | **UNKNOWN-by-design** | Tọa độ điểm nảy của bóng thuộc `Tier B` (`ball_position`). |
| D1 | Tiêu chí | "Khi dẫn bóng, bóng nên ở hai bên người không nên ở phía trước mặt khi di chuyển." (dòng 389) | [dribble_move.py:204](file:///D:/NITS/src/rules/dribble_move.py#L204) | **UNKNOWN-by-design** | Vị trí bóng so với thân thuộc `Tier B` (`ball_position`). |
| D1 | Tiêu chí | "Khi dẫn bóng không nên nhìn vào bóng mà mắt phải quan sát đồng đội và đối phương." (dòng 390) | [dribble_move.py:187-201](file:///D:/NITS/src/rules/dribble_move.py#L187-L201); mã `D1c` | **PROXY** | Dùng góc chúi đầu (mũi tụt dưới tai góc nghiêng) làm proxy cho việc nhìn xuống bóng. Hướng nhìn mắt thực tế (gaze) là Tier X. |
| D1 | Tiêu chí | "Khi dẫn bóng phải có ý thức bảo vệ bóng, tay không có bóng cần phải có ý thức ngăn cản đối phương vào phá cướp bóng." (dòng 391) | [dribble_move.py:251-259](file:///D:/NITS/src/rules/dribble_move.py#L251-L259); YAML `free_arm_reach: 0.2`, `free_arm_extended: 155.0` | **PROXY** | Phạt nếu tay tự do buông thõng sát sườn (`reach < 0.2 torso` và duỗi thẳng `>155°`). Đúng chiều yêu cầu giơ tay che chắn. |
| D1 | Lỗi D1a | "1. Khi dẫn bóng cổ tay quá cứng, tay tiếp xúc bóng không đúng vị trí" (dòng 383) | [dribble_move.py:205](file:///D:/NITS/src/rules/dribble_move.py#L205); mã `wrist_stiffness` | **UNKNOWN-by-design** | Thuộc `Tier H`, khai báo tường minh không đo được độ cứng cổ tay qua COCO-17. |
| D1 | Lỗi D1b | "2. Khi dẫn bóng thường bị mất bóng." (dòng 386) | [dribble_move.py:206](file:///D:/NITS/src/rules/dribble_move.py#L206); mã `ball_control` | **UNKNOWN-by-design** | Thuộc `Tier B`, cần theo dõi bóng liên tục. |
| D1 | Lỗi D1c | Nhìn bóng khi dẫn (phát triển từ điểm chú ý dòng 390) | [dribble_move.py:200](file:///D:/NITS/src/rules/dribble_move.py#L200); mã lỗi `D1c` | **PROXY** | Proxy hình học đầu. Không phải lỗi định danh trong bảng lỗi gốc giáo trình, nhưng có cơ sở văn bản từ dòng 390. |
| D1 | Lỗi D1d | Dẫn bóng ở trước mặt (phát triển từ dòng 389) | [dribble_move.py:204](file:///D:/NITS/src/rules/dribble_move.py#L204); mã `ball_position` | **UNKNOWN-by-design** | Thuộc `Tier B`. |
| D1 | Lỗi D1e | Không dùng tay kia bảo vệ bóng (phát triển từ dòng 391) | [dribble_move.py:256](file:///D:/NITS/src/rules/dribble_move.py#L256); mã lỗi `D1e` | **PROXY** | Proxy cánh tay buông thõng. Có cơ sở văn bản từ dòng 391. |
| D1 | Lỗi D1_posture | Đứng quá thẳng khi dẫn bóng | [dribble_move.py:184](file:///D:/NITS/src/rules/dribble_move.py#L184); mã `D1_posture` | **NOT-IN-TEXTBOOK** | Mã lỗi tự chế trong code, dù tiêu chí gối khuỵu có trong dòng 375. |

---

#### 1.1.5. C1 – Kỹ thuật chuyền bóng hai tay trước ngực (Dòng 223–238)
Tệp hiện thực: [src/rules/passing.py](file:///D:/NITS/src/rules/passing.py), [src/rules/passing_thresholds.yaml](file:///D:/NITS/src/rules/passing_thresholds.yaml)

| Mã | Loại | Trích dẫn Giáo trình & Dòng | Hiện thực trong mã nguồn | Trạng thái | Ghi chú độ trung thực (Fidelity Note) |
|---|---|---|---|---|---|
| C1 | Tiêu chí | "TTCB đứng chân trước, chân sau khoảng cách 2 chân rộng bằng vai, gối khuỵu mắt qua sát hướng chuyền." (dòng 226) | [passing.py:228-234](file:///D:/NITS/src/rules/passing.py#L228-L234); YAML `step: 0.15` | **PROXY** (bước chân); **MISSING** (gối khuỵu TTCB) | `step_in` kiểm tra bước chân tiến lên. Độ khuỵu gối ban đầu tại TTCB bị **bỏ sót**, không có trong `CORE_CHECKS["C1"]`. |
| C1 | Tiêu chí | "Hai tay cầm bóng ở 2 bên lùi về nửa sau của bóng, các ngón tay xòe tự nhiên, bóng tiếp xúc vào phần chai tay và các ngón tay, long bàn tay không chạm bóng. Cánh tay thả lỏng tự nhiên, bóng để ở trước bụng trên" (dòng 227) | [passing.py:209-214](file:///D:/NITS/src/rules/passing.py#L209-L214); YAML `chest_radius: 0.7`; [passing.py:88](file:///D:/NITS/src/rules/passing.py#L88) | **PROXY** (vị trí chuẩn bị); **UNKNOWN-by-design** (hình tay cầm) | Kiểm tra cổ tay cách ngực <= 0.7 torso (`preparation`). Tiêu chí "lòng bàn tay không chạm bóng" và xòe ngón tay là `Tier H` (unknown tường minh `wrist_use_hold`). |
| C1 | Tiêu chí | "Khi chuyền ngả người nhanh về trước chân sau đạp đất" (dòng 228) | [passing.py:231, 267](file:///D:/NITS/src/rules/passing.py#L231); YAML `step: 0.15` | **PROXY** | Đo độ dịch chuyển cổ chân về phía trước và vận tốc ngả thân người trong chuỗi truyền lực. Đúng chiều. |
| C1 | Tiêu chí | "hai tay đưa từ dưới lên tạo thành một đường vòng cung nhỏ, cổ tay hơi bẻ và duỗi cánh tay về hướng chuyền." (dòng 228) | [passing.py:183-187](file:///D:/NITS/src/rules/passing.py#L183-L187); YAML `extension: 145.0`, `motion: 0.15` | **PROXY** | `arm_extension` phạt góc khuỷu <145°. `wrist_trajectory` kiểm tra cổ tay vươn ra xa ngực >=0.15 torso. Đúng chiều duỗi tay. Quỹ đạo vòng cung nhỏ không đo được chi tiết. |
| C1 | Tiêu chí | "Khi tay gần thẳng hết dùng lực cổ tay, các ngón tay (trỏ, giữa và cái) đẩy bóng đi, bóng dời tay cuối cùng ở ngón trỏ và ngón giữa... miết đều... lòng bàn tay hơi xoay ra ngoài." (dòng 228) | [passing.py:85, 88](file:///D:/NITS/src/rules/passing.py#L85) | **UNKNOWN-by-design** | Khai báo UNKNOWN tường minh: `ball_release` (Tier B), `wrist_use_hold` (Tier H). Không bịa đặt proxy. |
| C1 | Tiêu chí | "Sau khi bóng dời khỏi tay, hay tay duỗi thẳng, trọng tâm dồn về hướng chuyền, kết thúc động tác 2 lưng bàn tay hướng vào nhau" (dòng 228) | [passing.py:183, 216-218](file:///D:/NITS/src/rules/passing.py#L183); YAML `shoulder_band: 0.45` | **PROXY** (duỗi tay); **NOT-IN-TEXTBOOK** (dải vai); **UNKNOWN-by-design** (lưng bàn tay) | Duỗi tay được kiểm tra. Nhưng tiêu chí phạt cổ tay vượt ngoài dải vai (`shoulder_band`) là **tự chế**. Tiêu chí cốt lõi "2 lưng bàn tay hướng vào nhau" là Tier H, không đo được. |
| C1 | Lỗi C1a | "1. Chuyền bóng không đúng, không sử dụng được lực của cổ tay khi chuyền." (dòng 230) | [passing.py:88](file:///D:/NITS/src/rules/passing.py#L88); mã `C1a` | **UNKNOWN-by-design** | Gán mã lỗi `C1a` vào `wrist_use_hold` thuộc Tier H. Đúng đắn vì không thể đo lực bẻ cổ tay từ COCO-17. |
| C1 | Lỗi C1b | "2. Phối hợp động tác không nhịp nhàng giữa tay, chân và thân." (dòng 233) | [passing.py:290-292](file:///D:/NITS/src/rules/passing.py#L290-L292); mã lỗi `C1b`; YAML `chain_lag: 0.4`, `chain_reversal: 0.15` | **PROXY** | Đánh giá thứ tự đạt đỉnh vận tốc: gối -> ngả thân -> duỗi khuỷu -> vươn cổ tay. Rất trung thực với cơ sinh học phối hợp chân-thân-tay. |

---

#### 1.1.6. G3 – Kỹ thuật trượt ngang phòng thủ (Dòng 645–662)
Tệp hiện thực: [src/rules/defense.py](file:///D:/NITS/src/rules/defense.py), [src/rules/defense_thresholds.yaml](file:///D:/NITS/src/rules/defense_thresholds.yaml)

| Mã | Loại | Trích dẫn Giáo trình & Dòng | Hiện thực trong mã nguồn | Trạng thái | Ghi chú độ trung thực (Fidelity Note) |
|---|---|---|---|---|---|
| G3 | Tiêu chí | "Bắt đầu tư tư thế hai chân đứng song song, hai đầu gối khuỵu, than người hạ thấp, mắt quan sát đối phương." (dòng 646) | [defense.py:151-156, 160-164](file:///D:/NITS/src/rules/defense.py#L151-L156); YAML `width_min: 0.8`, `width_max: 2.8` | **PROXY** (độ rộng chân); **UNKNOWN-by-design** *(BẤT CẬP KIẾN TRÚC)* | Kiểm tra độ rộng chân chính diện [0.8, 2.8] vai. Tuy nhiên, góc gối ở góc nhìn chính diện bị code **ép thành UNKNOWN** (`knee flexion plane not established`), khiến tư thế khuỵu gối của trượt ngang không thể đánh giá! |
| G3 | Tiêu chí | "Khi di chuyển sang trái, dùng sức của má trong bàn chân phải đạp đất, tiếp đó chân trái di chuyển về phía bên trái. Khi bàn chân trái vừa chạm đất trọng tâm chuyển sang chân trái, đồng thời chân phải nhanh chóng di chuyển theo..." (dòng 647) | [defense.py:187](file:///D:/NITS/src/rules/defense.py#L187) | **UNKNOWN-by-design** | Khai báo UNKNOWN tường minh: `step_sequence` (Tier R, không đo được má trong bàn chân, tiếp đất và chuyển trọng tâm). |
| G3 | Tiêu chí | "tay để tự nhiên... sửa sai: Trượt ngang về bên nào tay bên đó hạ thấp" (dòng 647, 661) | [defense.py:227-232](file:///D:/NITS/src/rules/defense.py#L227-L232); YAML `hand_down: 0.1` | **PROXY** | Tính hướng vận tốc hông trên ảnh kết hợp body order để xác định bên di chuyển, kiểm tra cổ tay bên đó thấp hơn vai >=0.1 torso. Chiều logic hoàn toàn đúng với câu sửa sai. |
| G3 | Tiêu chí | "thân người luôn hạ thấp, không nhấp nhô, bàn chân trượt không nhấc cao" (dòng 658) | [defense.py:196-200](file:///D:/NITS/src/rules/defense.py#L196-L200); YAML `bob: 0.25` | **PROXY** (cho nhấp nhô); **UNKNOWN-by-design** (nhấc bàn chân) | Đo độ biến thiên khoảng cách thẳng đứng giữa háng và cổ chân (`quantile 90 - 10 <= 0.25 torso`). Đúng chiều phạt lỗi nhấp nhô hông. Nhấc bàn chân là Tier R (unknown). |
| G3 | Tiêu chí / Ràng buộc | *(Không bắt chéo chân)* | [defense.py:220](file:///D:/NITS/src/rules/defense.py#L220); YAML `cross_margin: 0.1` | **NOT-IN-TEXTBOOK** *(TỰ CHẾ)* | Giáo trình không hề có cụm từ "không bắt chéo chân". `05_defense.md` dòng 39 thừa nhận đây là proxy tự chế từ `01_taxonomy_dong_tac.md`. |
| G3 | Lỗi G3a | "1. Tốc độ trượt chậm, thân người không thăng bằng." (dòng 658) | [defense.py:92, 167, 200, 221](file:///D:/NITS/src/rules/defense.py#L92); mã lỗi `G3a` | **PROXY** | Gán mã `G3a` khi thân lệch ngoài chân đỡ (`balance_margin > 0.4`), thân nhấp nhô (`bob > 0.25`) hoặc chéo chân. Tốc độ trượt chậm không đo được vì thiếu đối phương làm mốc. |
| G3 | Lỗi G3b | "2. Khi chuyển hướng các bước trượt chậm." (dòng 659) | Không phát ra mã này | **MISSING** | Cần ngữ cảnh đối phương đổi hướng kích thích; code bỏ qua hoàn toàn lỗi G3b. |
| G3 | Lỗi G3c | "3. Phối hợp tay chân không nhịp nhàng. (sửa: Trượt ngang về bên nào tay bên đó hạ thấp)" (dòng 660) | [defense.py:92, 231](file:///D:/NITS/src/rules/defense.py#L92); mã lỗi `G3c` | **PROXY** | Phạt mã `G3c` khi trượt ngang mà tay phía di chuyển không hạ thấp (`down < 0.1 torso`). Khớp chuẩn xác với nội dung sửa sai. |

---

#### 1.1.7. I1 – Các tư thế phòng thủ cơ bản (Cao, Trung bình, Thấp) (Dòng 711–717, 747–753)
Tệp hiện thực: [src/rules/defense.py](file:///D:/NITS/src/rules/defense.py), [src/rules/defense_thresholds.yaml](file:///D:/NITS/src/rules/defense_thresholds.yaml)

| Mã | Loại | Trích dẫn Giáo trình & Dòng | Hiện thực trong mã nguồn | Trạng thái | Ghi chú độ trung thực (Fidelity Note) |
|---|---|---|---|---|---|
| I1 | Tiêu chí | "Tư thế phòng thủ cao: Đứng chân trước chân sau, hai chân tách rộng bằng vai, gối hơi khuỵu, một tay giơ lên cao trước mặt, một tay dang ngang chếch xuống dưới" (dòng 712–713) | [defense.py:153, 162, 174](file:///D:/NITS/src/rules/defense.py#L153); YAML `knee_high: 175.0`, `width_min: 0.8`, `hand_up: 0.05` | **PROXY** *(BỎ SÓT TAY THỨ HAI)* | Góc gối tối đa 175° (nghiêng). Độ rộng chân [0.8, 2.8] vai. Có kiểm tra 1 tay giơ cao (`hand_up`). **Bỏ sót hoàn toàn việc kiểm tra tay thứ hai dang ngang chếch xuống**. |
| I1 | Tiêu chí | "Tư thế phòng thủ trung bình: Đứng chân trước chân sau, hai chân tách rộng hơn vai, hai gối khuỵu, một tay giơ cao trước mặt, một tay dang ngang chếch xuống dưới." (dòng 714–715) | [defense.py:153, 162, 174](file:///D:/NITS/src/rules/defense.py#L153); YAML `knee_medium: 160.0` | **PROXY** *(MÂU THUẪN ĐỘ RỘNG)* | Trần góc gối 160° (khuỵu nhiều hơn tư thế cao). Tuy nhiên, độ rộng chân vẫn dùng chung [0.8, 2.8] vai như tư thế cao, **không ép buộc phải rộng hơn vai**. Tay thứ hai cũng bị bỏ sót. |
| I1 | Tiêu chí | "Tư thế phòng thủ thấp: Hai chân đứng hơi chếch trước sau hoặc song song, hai gối khuỵu nhiều, hai tay dang ngang chếch xuống dưới." (dòng 716–717) | [defense.py:153, 177-182](file:///D:/NITS/src/rules/defense.py#L153); YAML `knee_low: 145.0`, `hand_spread: 0.3`, `hand_down: 0.1` | **PROXY** | Trần góc gối 145° (khuỵu sâu nhất). Góc chính diện kiểm tra cả 2 tay dang rộng (`spread >= 0.3`) và hạ thấp dưới vai (`down >= 0.1`). Chiều cơ sinh học rất chuẩn xác. |
| I1 | Lỗi 1 (chung) | "1. Động tác phòng thủ không phù hợp với sự di chuyển các hướng của người tấn công." (dòng 748) | [defense.py:139](file:///D:/NITS/src/rules/defense.py#L139); mã `opponent_context` | **UNKNOWN-by-design** | Thuộc `Tier R`, khai báo tường minh không có đối phương và bóng. |
| I1 | Lỗi 2 (chung) | "2. Tốc độ di chuyển chậm và động tác phòng thủ không đúng." (dòng 749) | Không phát ra mã này | **MISSING** | Bỏ sót, không kiểm tra tốc độ phản ứng. |
| I1 | Lỗi 3 (chung) | "3. Khi phòng thủ bị mất thăng bằng để đối phương qua người." (dòng 751) | [defense.py:167](file:///D:/NITS/src/rules/defense.py#L167); mã lỗi `I1_balance`; YAML `balance_margin: 0.4` | **PROXY** | Phạt khi trung điểm vai lệch ra ngoài đa giác đỡ chân quá 0.4 torso. Đúng chiều mất thăng bằng. |
| I1 | Lỗi 4 (chung) | "4. Phòng thủ không linh hoạt và thiếu chủ động." (dòng 752) | [defense.py:139](file:///D:/NITS/src/rules/defense.py#L139) | **UNKNOWN-by-design** | Yếu tố tâm lý chiến thuật, thuộc Tier R/X. |

---

### 1.2. Nhóm các kỹ thuật còn lại trong Chương 2

#### 1.2.1. Nhóm A – Kỹ thuật di chuyển không bóng (Tấn công) (Dòng 99–161)
Tệp hiện thực: [src/rules/dribble_move.py](file:///D:/NITS/src/rules/dribble_move.py)

| Mã | Tên kỹ thuật & Trích dẫn Giáo trình | Dòng | Trạng thái | Hiện thực & Đánh giá trung thực |
|---|---|---|---|---|
| A0 | Đi: "gối hơi co và điều này giúp người tập luôn có khả năng tăng tốc bất ngờ" | 102 | **MISSING** | Không có trong `SUPPORTED` và `CORE_CHECKS`. Đã được QA cảnh báo tại [08_taxonomy_qa.md](file:///D:/NITS/docs/08_taxonomy_qa.md) nhưng vẫn chưa hiện thực. |
| A1 | Chạy tự nhiên (Tiêu chí): Người hơi ngả trước, gối khuỵu tự nhiên, tay gấp đánh thả lỏng | 106 | **PROXY / MISSING** | [dribble_move.py:21](file:///D:/NITS/src/rules/dribble_move.py#L21): `CORE_CHECKS["A1"]` chỉ đo chạy (`running`), đầu cúi (`head_pitch`), so vai (`shoulders`). **Bỏ sót hoàn toàn** kiểm tra độ ngả thân người, góc gối khuỵu và biên độ đánh tay! |
| A1 | Chạy tự nhiên (Lỗi): A1a Vai/tay gò bó, so vai; A1b Không quan sát sân, nhìn xuống đất | 108 | **PROXY** | `A1a`: khoảng cách tai-vai < 0.18 torso (so vai). `A1b`: mũi tụt dưới tai (cúi đầu). Chiều đúng. |
| A2 | Chạy biến tốc (Tiêu chí & Lỗi): 4-5 bước đầu ngắn nhanh; ngả người; đổi tốc không tự nhiên | 110–114 | **MISSING** | **Bỏ sót hoàn toàn** mã A2 khỏi `src/rules/dribble_move.py`. Không có kiểm tra và không có unknown. |
| A3 | Chạy lùi (Tiêu chí): Đầu gối luôn gấp, thân hơi ngả trước, lưng quay hướng di chuyển | 118 | **PROXY / MISSING** | `knee_flexion` đo gối; vận tốc ngược hướng mặt. **Bỏ sót** kiểm tra thân trên ngả về trước. |
| A3 | Chạy lùi (Lỗi): A3a Hay ngã (gối không gấp đủ); A3b Không theo dõi phía sau | 120 | **PROXY / UNKNOWN** | A3a đo qua góc gối đứng thẳng (>165°). A3b khai báo UNKNOWN (`rear_awareness`, Tier R). |
| A4 | Chạy nghiêng (Tiêu chí): Mũi chân hướng di chuyển, thân và mặt quay về hướng bóng | 122 | **PROXY / UNKNOWN** | Đo thân chính diện di chuyển ngang. Mũi chân và hướng bóng khai báo UNKNOWN (`foot_direction`, `ball_facing`). |
| A4 | Chạy nghiêng (Lỗi): Cả thân và chân quay về hướng bóng | 123 | **UNKNOWN-by-design** | Thuộc Tier P+ (cần keypoint bàn chân và vị trí bóng). |
| A5 | Chạy biến hướng (Tiêu chí): Chân nghịch hướng đạp đất; thân xoay; chậm trước nhanh sau | 129 | **PROXY / MISSING** | Đo đổi hướng vận tốc ngang và nhịp giảm tốc (`turn_rhythm`). **Bỏ sót** kiểm tra chân nghịch hướng đạp đất. |
| A5 | Chạy biến hướng (Lỗi): A5a Chuyển hướng không nhịp nhàng; A5b Lộ ý định | 135 | **PROXY / UNKNOWN** | A5a đo qua tỷ số vận tốc quay đầu >0.8. A5b là Tier R (`concealment`, unknown). |
| A6 | Nhảy 2 chân: Khuỵu gối, đạp từ gót lên mũi vươn thân, 2 tay vung dưới-trước-lên | 139 | **MISSING** | **Bỏ sót hoàn toàn** mã A6 khỏi `src/rules/dribble_move.py`. |
| A7 | Nhảy 1 chân (có đà): Bước cuối dài, gót chạm đất, chân lăng đánh mạnh, tiếp đất gập chân | 141 | **MISSING** | **Bỏ sót hoàn toàn** mã A7 khỏi `src/rules/dribble_move.py`. |
| A8 | Dừng 2 bước (Tiêu chí): Bước 1 đặt gót xoay ngoài; bước 2 miết chân; người xoay chếch | 145 | **PROXY / MISSING** | Đo khoảng cách thời gian 2 chân tiếp đất (`two_step_gap >= 0.08s`), góc gối, thăng bằng. **Bỏ sót** tiêu chí gót chạm đất, bàn chân xoay ngoài và người xoay chếch. |
| A8 | Dừng 2 bước (Lỗi): A8a Phạm luật chạy bước; A8b Mất thăng bằng | 156 | **UNKNOWN / PROXY** | A8a là Tier R (`travelling`, unknown). A8b đo qua độ lệch háng khỏi chân đỡ và lắc lư sau dừng (`post_stop_sway`). |
| A9 | Nhảy dừng (Tiêu chí): Nhảy 1 chân, thân ngả sau; rơi 2 chân đồng thời; khuỵu miết mép chân | 150 | **PROXY / MISSING** | Đo độ nảy hông (`jump_height`), đồng thời tiếp đất (`landing_sync <= 0.1s`). **Bỏ sót** thân ngả sau và miết mép chân. |
| A9 | Nhảy dừng (Lỗi): Như A8 (chạy bước, mất thăng bằng) | 156 | **UNKNOWN / PROXY** | A9a là Tier R. A9b đo qua góc gối, thăng bằng háng, lắc lư thân. |
| A10 | Quay người (Tiêu chí): Gối trùng, trọng tâm chân trụ, xoay trên nửa bàn chân trụ, bước chân | 159 | **PROXY / MISSING** | Đo góc xoay vai (`pivot_rotation >= 15°`), bước chân di chuyển, gối khuỵu, nhấp nhô hông (`bobbing`). Xoay trên nửa bàn chân là Tier R. |
| A10 | Quay người (Lỗi): A10a Chạy bước di chuyển chân trụ; A10b Quay không hết, mất thăng bằng; A10c Không biết quay sau | 161 | **PROXY / MISSING** | A10a đo độ trượt chân trụ nếu có tier R. A10b đo độ nhấp nhô hông và thăng bằng. **Lỗi A10c bị bỏ sót hoàn toàn**, không có kiểm tra phối hợp vai-hông quay sau. |

---

#### 1.2.2. Nhóm B – Kỹ thuật bắt bóng (Dòng 163–204)
Tệp hiện thực: [src/rules/passing.py](file:///D:/NITS/src/rules/passing.py)

| Mã | Tên kỹ thuật & Trích dẫn Giáo trình | Dòng | Trạng thái | Hiện thực & Đánh giá trung thực |
|---|---|---|---|---|
| B1 | Bắt bóng 2 tay (Tiêu chí): Tay hình túi/phễu, khoảng cách 2 tay < đường kính bóng, ngón cái chữ A, hoãn xung kéo về ngực | 177–179 | **PROXY / UNKNOWN** | Đo vươn tay ra xa ngực (`reach`), hoãn xung lùi tay + gập khuỷu (`give`), kéo sát ngực (`pull_to_chest`). Hình tay phễu, khoảng cách 2 tay và ngón chữ A thuộc Tier H/B. |
| B1 | Bắt bóng 2 tay (Lỗi): B1a Hình tay sai; B1b Bóng bật khỏi tay / lọt ra sau | 184–186 | **PROXY / UNKNOWN** | B1a map proxy vào khoảng cách vươn đón bóng (`reach`). B1b khai báo UNKNOWN (`ball_bounce`, Tier B). |
| B2 | Bắt bóng 1 tay (Tiêu chí): Đón bóng, hoãn xung cổ tay/ngón tay, quay người nhẹ, giữ chặt 2 tay | 194–196 | **PROXY / UNKNOWN** | Đo vươn tay 1 bên, lùi tay hoãn xung. Xoay người hỗ trợ và giữ chặt 2 tay sau bắt chưa được kiểm tra đầy đủ. |
| B2 | Bắt bóng 1 tay (Lỗi): B2a Bóng rơi/bật; B2b Kéo bóng về bị rơi | 200–202 | **PROXY / UNKNOWN** | B2a map vào `reach`. B2b là Tier B (`ball_bounce`, unknown). |

---

#### 1.2.3. Nhóm C – Kỹ thuật chuyền bóng (Dòng 205–352)
Tệp hiện thực: [src/rules/passing.py](file:///D:/NITS/src/rules/passing.py)

| Mã | Tên kỹ thuật & Trích dẫn Giáo trình | Dòng | Trạng thái | Hiện thực & Đánh giá trung thực |
|---|---|---|---|---|
| C2 | Chuyền 2 tay bật đất: Xoay cổ tay hướng xuống; điểm chạm 2/3 quãng đường | 244–245 | **MISSING** | **Bỏ sót hoàn toàn** mã C2 khỏi `src/rules/passing.py`. |
| C3 | Chuyền 2 tay trên đầu: Bóng cách trán 5cm, khuỷu khép nách, ngả người trước duỗi cẳng tay | 268–269 | **PROXY** | Đo tay bắt đầu trên mũi (`overhead_margin`), tay duỗi (`extension`), ngả thân trước (`forward_lean >= 5°`), kết thúc ngang vai (`shoulder_band`). Khoảng cách trán 5cm là Tier B/P+. |
| C3 | Chuyền 2 tay trên đầu (Lỗi): C3a Bóng không đi xa; C3b Tay chân không nhịp | 272–274 | **PROXY** *(LỆCH MÃ)* | Chuỗi động học đánh giá trễ. Tuy nhiên lỗi ngả thân lại bị code gán mã là `"C3"` (không phải C3a/C3b). |
| C4 | Chuyền 2 tay dưới thấp: Cự ly 4-6m, bóng ngang thắt lưng, bước lên 1 bước, vung tay xoáy ngược | 278–282 | **MISSING** | **Bỏ sót hoàn toàn** mã C4 khỏi `src/rules/passing.py`. |
| C5 | Chuyền 1 tay trên vai: Bóng ngực lên vai, ngả sau xoay người, khuỷu sau ra trước, lực chân->thân->tay | 287–288 | **PROXY** | Đo bóng ngang vai, duỗi tay, bước chân, chuỗi lực chân-thân-tay. Đúng chiều truyền lực. |
| C5 | Chuyền 1 tay trên vai (Lỗi): C5a Không nhịp, không xa; C5b Thân vặn vỏ đỗ | 293–295 | **PROXY / CONTRADICTION** | **Mâu thuẫn nghiêm trọng ở C5b:** Code phạt nếu xoay vai-hông vượt quá 20° (`twist > 20°`), trực tiếp triệt tiêu động tác xoay thân trợ lực mà giáo trình yêu cầu! |
| C6 | Chuyền 1 tay dưới thấp: Chân đối diện phía trước, bóng ra sau dọc thân, lăng trước | 302–314 | **PROXY** | Đo tay ban đầu dưới vai, tay kết thúc dưới vai, duỗi tay, bước chân, chuỗi động học. |
| C6 | Chuyền 1 tay dưới thấp (Lỗi): C6a Không chắc/không lực cổ tay; C6b Thân vặn vỏ đỗ | 309–312 | **UNKNOWN / PROXY** | C6a là Tier H. C6b đánh giá qua tư thế chân và chuỗi lực. |
| C7 | Chuyền 1 tay bên mình: Vung tay mặt phẳng ngang song song mặt sân, vẩy cổ tay, động tác giả | 320–322 | **PROXY** | Đo tay duỗi mặt phẳng thấp, vươn tay. Động tác giả là Tier R (unknown). |
| C7 | Chuyền 1 tay bên mình (Lỗi): C7a Không nhịp; C7b Lực sai; C7c Không chính xác; C7d Bị đoán ý | 329–332 | **PROXY / UNKNOWN** | C7a/b đo qua chuỗi động học. C7c/d là Tier B/R. |
| C8 | Chuyền 1 tay bật đất: Vẩy cổ tay bật đất, giả bước trái chuyền phải, chạm đất 2/3 | 339–344 | **MISSING** | **Bỏ sót hoàn toàn** mã C8 khỏi `src/rules/passing.py`. |
| C9 | Chuyền kín (dưới tay, sau lưng, qua vai): Vẩy tay biên độ ngắn, kết thúc mạnh, giấu hướng | 349–352 | **MISSING** | **Bỏ sót hoàn toàn** cả 3 biến thể C9 khỏi `src/rules/passing.py`. |

---

#### 1.2.4. Nhóm D – Kỹ thuật dẫn bóng thoát người (Dòng 392–411)
Tệp hiện thực: [src/rules/dribble_move.py](file:///D:/NITS/src/rules/dribble_move.py)

| Mã | Tên kỹ thuật & Trích dẫn Giáo trình | Dòng | Trạng thái | Hiện thực & Đánh giá trung thực |
|---|---|---|---|---|
| D2 | Đổi hướng / đổi tay: Tay đặt mặt bên bóng, duỗi theo hướng; qua sau lưng, qua giữa 2 chân | 398–399 | **PROXY** | [dribble_move.py:227-247](file:///D:/NITS/src/rules/dribble_move.py#L227-L247): Đo chu kỳ 2 cổ tay và bắt chéo ngang hông (`hand_change`). Các biến thể sau lưng/qua háng là Tier B/depth (unknown `change_subtype`). |
| D3 | Dẫn bóng thay đổi tốc độ: Nảy cao góc nhỏ -> nhanh; nảy thấp thẳng đứng -> chậm | 394 | **MISSING** | **Bỏ sót hoàn toàn** mã D3 khỏi `src/rules/dribble_move.py`. |
| D4 | Dẫn bóng quay người đổi tay (Spin move): Phân loại kỹ thuật dẫn bóng | 370 | **MISSING** | Bỏ sót, chưa hiện thực nhận diện động tác quay người đổi tay. |

---

#### 1.2.5. Nhóm E – Kỹ thuật ném rổ nâng cao & lên rổ biến thể (Dòng 412–592)
Tệp hiện thực: [src/rules/layup.py](file:///D:/NITS/src/rules/layup.py)

| Mã | Tên kỹ thuật & Trích dẫn Giáo trình | Dòng | Trạng thái | Hiện thực & Đánh giá trung thực |
|---|---|---|---|---|
| E1 | Tại chỗ ném 2 tay trước ngực: Đạp đất vươn thân, vòng cung nhỏ, xoay cổ tay ngón cái-trỏ-giữa | 434–436 | **MISSING** | **Bỏ sót hoàn toàn** mã E1 khỏi toàn bộ mã nguồn `src/rules/`. |
| E5 | 2 bước ném 1 tay dưới thấp (Tiêu chí): Bước chân giống E4; tay ngửa nâng vòng cung, trỏ-giữa lăn bóng | 541 | **IMPLEMENTED / PROXY** | Bước chân, giậm nhảy, nâng đùi kế thừa từ E4. Thêm kiểm tra duỗi khuỷu (`release_extension >= 145°`). |
| E5 | 2 bước ném 1 tay dưới thấp (Lỗi): E5a Bước sai; E5b Cầm không chắc; E5c Tay cứng không thẳng; E5d Không vẩy cổ tay | 545–550 | **IMPLEMENTED / CONTRADICTION** | E5a (bước), E5b (tay đỡ), E5c (duỗi tay) đo được. **Mâu thuẫn:** `timing_code` bị gán `None`, khiến code đo được apex timing nhưng cố tình ép thành UNKNOWN. |
| E6 | 2 bước ném 2 tay dưới thấp (Tiêu chí): Bước giống E4; 2 tay ngửa đỡ dưới bóng, ra bóng 6 ngón ngoài | 556 | **IMPLEMENTED / CONTRADICTION** | Đo bước chân, 2 tay duỗi khuỷu. **Mâu thuẫn cơ sinh học:** Code gạt bỏ kiểm tra chân giậm nhảy (`takeoff_foot`), trái với khẳng định của giáo trình là bước chân giống hệt E4. Ra bóng 6 ngón là Tier H. |
| E6 | 2 bước ném 2 tay dưới thấp (Lỗi): E6a Bước sai; E6b Vội; E6c 2 tay không thẳng | 560–562 | **IMPLEMENTED / PROXY** | E6a (bước), E6b (apex timing, bay), E6c (duỗi 2 khuỷu). |
| E7 | 2 bước móc xuôi: Bước giống E5; tay áp mang tai, xoay cổ tay thuận chiều kim đồng hồ, chạm bảng | 567–568 | **PROXY / UNKNOWN** | Bước chân và giậm nhảy đo như E4. Xoay cổ tay thuận chiều kim đồng hồ là Tier H/B (`E7b`, unknown). Bị cản phá là Tier R (`E7d`, unknown). |
| E7 | 2 bước móc xuôi (Lỗi): E7a Vội; E7b Không xoay cổ tay; E7c Không nhịp/sai bước | 570–571 | **PROXY / UNKNOWN** | E7a đo qua apex timing. E7b là Tier H. E7c đo qua bước chân và tiếp đất. |
| E8 | 2 bước móc ngược: Mở góc ném, tay áp tai, xoay cổ tay ngược chiều kim đồng hồ, ngón áp út-út | 576–577 | **PROXY / UNKNOWN** | Kế thừa logic E7. Xoay cổ tay ngược chiều kim đồng hồ là Tier H/B (`E8b`, unknown). |
| E8 | 2 bước móc ngược (Lỗi): E8a Vội; E8b Không xoay cổ tay; E8c Không nhịp | 580–582 | **PROXY / UNKNOWN** | E8a đo qua apex timing. E8b là Tier H. E8c đo qua bước chân. |
| E9 | Ném rổ móc câu: Bước 1 chân khác bên tay ném, quay thân/vai về rổ, chân cùng bên co lên, tay áp sát mang tai | 586 | **PROXY / BẤT CẬP POLICY** | Đo giậm nhảy chân nghịch bên (`takeoff_foot`), nâng gối (`knee_drive`), tay áp sát tai (`hook_arm <= 0.65 torso`). **Bất cập policy:** E9 chỉ có 1 check P (`hook_arm`), trong khi policy yêu cầu >=2 check P mới được phán quyết DUNG, khiến E9 **luôn luôn trả về KHONG_DU_DU_LIEU** nếu chỉ có pose! |
| E9 | Ném rổ móc câu (Lỗi): E9a Tay chân không nhịp; E9b Đối phương dễ cản phá | 590 | **PROXY / UNKNOWN** | E9a đo qua chân giậm, nâng gối, tay áp tai. E9b cần đối phương (Tier R, unknown). |

---

#### 1.2.6. Nhóm F – Kỹ thuật đột phá cá nhân (Dòng 593–623)
Tệp hiện thực: [src/rules/layup.py](file:///D:/NITS/src/rules/layup.py)

| Mã | Tên kỹ thuật & Trích dẫn Giáo trình | Dòng | Trạng thái | Hiện thực & Đánh giá trung thực |
|---|---|---|---|---|
| F0 | TTCB đột phá: Chân rộng bằng vai+, gối gấp, thân thấp, mặt hướng rổ, chân thuận trước | 601–602 | **MISSING** | Không có kiểm tra tư thế tĩnh ban đầu cho đột phá. |
| F1 | Đột phá bước chéo: Chân sau bước chéo qua mũi chân trước, tỳ vai, đập bóng TRƯỚC KHI chân trụ rời đất | 606 | **IMPLEMENTED (Tier R) / BẤT CẬP POLICY** | [layup.py:171-202](file:///D:/NITS/src/rules/layup.py#L171-L202): `pivot_release` kiểm tra bóng rời tay trước khi nhấc chân trụ. `drive_step` kiểm tra chân bước chéo qua chân trụ. **Bất cập policy:** F1 không có core check nào thuộc Tier P (toàn bộ là Tier R), nên F1 **không bao giờ có thể đạt kết quả DUNG** từ pose thuần túy! |
| F1 | Đột phá bước chéo (Lỗi): F1a Bị đoán ý; F1b Chạy bước (nhấc chân trụ trước khi bóng rời tay) | 621–622 | **UNKNOWN / IMPLEMENTED** | F1a là Tier R (`deception`, unknown). F1b đo chính xác thứ tự nhấc chân trụ vs thả bóng (Tier R). |
| F2 | Đột phá bước thuận: Chân bước chếch sang ngang, tỳ vai, đập bóng trước khi chân trụ rời đất | 610–611 | **IMPLEMENTED (Tier R) / BẤT CẬP POLICY** | Đo bước mở (`drive_step`) và nhấc chân trụ (`pivot_release`). Tương tự F1, không có check P nên không thể đạt DUNG từ pose. |
| F2 | Đột phá bước thuận (Lỗi): F2a Bị đoán ý; F2b Chạy bước | 621–622 | **UNKNOWN / IMPLEMENTED** | F2a là Tier R. F2b đo chính xác qua tiếp xúc chân và thời điểm thả bóng. |

---

#### 1.2.7. Nhóm G & I – Phòng thủ di chuyển và cá nhân còn lại (Dòng 626–753)
Tệp hiện thực: [src/rules/defense.py](file:///D:/NITS/src/rules/defense.py)

| Mã | Tên kỹ thuật & Trích dẫn Giáo trình | Dòng | Trạng thái | Hiện thực & Đánh giá trung thực |
|---|---|---|---|---|
| G1 | Tư thế đứng chân trước chân sau: Rộng bằng vai, gối khuỵu, tay cùng bên chân trước giơ cao, tay kia dang ngang | 630 | **PROXY / BỎ SÓT** | Đo gối (nghiêng), độ rộng chân. Bỏ sót kiểm tra tay kia dang ngang và kiểm tra đúng bên chân trước. |
| G2 | Tư thế đứng 2 chân song song: Tách rộng hơn vai, gối khuỵu, thân ngả trước, trọng tâm giữa | 639 | **PROXY / BẤT CẬP** | Đo độ rộng chân chính diện. Gối bị ép unknown trên góc chính diện. Không có yêu cầu tay. |
| G4 | Trượt tiến: Chân sau xoay chếch đạp đất, chân trước bước; tay chân trước giơ cao, tay kia dang ngang | 654 | **PROXY / UNKNOWN** | Bước chân là Tier R (`step_sequence`). Đo tay nâng cao (`hand_up`). Bỏ sót tay kia dang ngang. |
| G5 | Trượt lùi: Nửa bàn chân trước đạp, chân sau bước lùi; tay chân trước giơ cao, tay kia dang ngang | 656 | **PROXY / UNKNOWN** | Bước chân là Tier R. Đo tay giơ cao. Bỏ sót tay kia dang ngang. |
| I2 | Kèm người ném rổ: Chân trước sau, tay cùng bên chân trước giơ cao chắn, tay kia dang ngang, cách 1-2 bước | 734 | **PROXY / UNKNOWN** | Đo tay giơ cao (`hand_up`). Khoảng cách 1-2 bước và đối phương thuộc Tier R (`opponent_context`). Tay kia dang ngang bị bỏ sót. |
| I3 | Kèm người dẫn bóng: 2 chân song song, 2 tay dang ngang chếch xuống, dùng trượt ngang/tiến/lùi | 738 | **PROXY** | Đo 2 tay dang ngang (`hand_spread`) và hạ thấp dưới vai (`hand_down`) ở góc chính diện. Đúng chiều. |
| I4 | Kèm người đột phá: Chân trước sau, trọng tâm thấp, gối khuỵu nhiều, 2 tay dang ngang chếch xuống | 742 | **PROXY** | Đo gối khuỵu thấp (`knee_low <= 145°`), thăng bằng háng. |
| I5 | Kèm người không bóng: Gần rổ hơn người tấn công, nhìn người và bóng, 3 hướng đứng (mặt/chếch/lưng) | 719–729 | **MISSING** | Hoàn toàn chưa có mã kiểm định tương tác vị trí 3 điểm (rổ - phòng thủ - tấn công). |
| I6 | Nguyên tắc kèm người có bóng tổng quát: Thẳng hàng rổ-PT-TC, áp sát khống chế | 701–731 | **MISSING** | Khái niệm chiến thuật đa đối tượng, chưa có mã kiểm định. |

---

#### 1.2.8. Nhóm H – Kỹ thuật cướp, phá, cắt bóng (Dòng 663–697)
Tệp hiện thực: **Chưa có (Toàn bộ Nhóm H chưa được lập trình)**

| Mã | Tên kỹ thuật & Trích dẫn Giáo trình | Dòng | Trạng thái | Đánh giá hiện trạng |
|---|---|---|---|---|
| H1 | Cướp bóng – Kéo về: 1 tay trên 1 tay dưới, giật mạnh về kết hợp quay thân, bóng xoay trục ngang | 667 | **MISSING** | Chưa có trong `src/rules/`. Yêu cầu tương tác 2 người + bóng (Tier P+B+R). |
| H2 | Cướp bóng – Đẩy ra: Bước bên cạnh, 2 tay đẩy bóng ra trước + lao người | 669 | **MISSING** | Chưa có trong `src/rules/`. |
| H3 | Phá bóng khỏi 2 tay: Bước khuỵu, tay duỗi thẳng, phá từ dưới lên lúc bắt bóng, không va chạm | 676 | **MISSING** | Chưa có trong `src/rules/`. |
| H4 | Phá bóng khi dẫn bóng: Từ bên cạnh (tay gần, bóng vừa nảy lên); từ phía sau (mới đột phá) | 681–684 | **MISSING** | Chưa có trong `src/rules/`. |
| H5 | Phá bóng khi ném rổ: Tay chạm bóng, bàn tay gập đặt lên bên cạnh phía trên của bóng | 688 | **MISSING** | Chưa có trong `src/rules/`. |
| H6 | Cắt bóng: Tăng tốc vượt lên trước theo hướng bóng, dùng vai và 2 tay ngăn cản, dẫn bóng ngay | 695 | **MISSING** | Chưa có trong `src/rules/`. |

---

## PHẦN 2: DANH SÁCH CÁC MÂU THUẪN TRỰC TIẾP (CONTRADICTIONS)

Dưới đây là 10 điểm mâu thuẫn trực tiếp giữa quy định cơ sinh học/nguyên tắc giáo trình và logic mã nguồn:

### 1. Phạt xoay thân ở động tác Chuyền bóng 1 tay trên vai (C5b)
- **Giáo trình (Dòng 288, 294):** Yêu cầu kỹ thuật bắt buộc phải xoay thân trợ lực: *"thân người hơi ngả ra sau rồi nhanh chóng xoay người về hướng chuyền, khuỷu tay chuyền bóng đưa từ sau ra trước... Tập tại chỗ ngả người về sau rồi xoay vai thành hình cánh cung, bật thân về trước để chuyền bóng đi."*
- **Mã nguồn ([passing.py:253-254](file:///D:/NITS/src/rules/passing.py#L253-L254), YAML `twist: 20.0`):**
  ```python
  twist = float(np.degrees(np.max(np.abs(relative[:end + 1] - np.median(relative[:hold])))))
  check("trunk_twist", "C5b", twist, "twist", twist > LIMIT["twist"], end, ...)
  ```
- **Bản chất mâu thuẫn:** Mã nguồn gán cờ lỗi `C5b` ("Thân vặn vỏ đỗ") khi độ xoay giữa trục vai và trục háng **vượt quá 20 độ** (`twist > 20.0`). Trong thực tế ném/chuyền bóng 1 tay qua vai (baseball pass), việc xoay vai so với hông đạt từ 30°–50° là tất yếu để tích lũy động năng. Logic code đang **phạt chính hành vi kỹ thuật đúng** mà giáo trình yêu cầu.

### 2. Loại bỏ kiểm tra chân giậm nhảy ở Lên rổ 2 tay dưới thấp (E6)
- **Giáo trình (Dòng 556):** Khẳng định nguyên văn: *"Trong kỹ thuật này bước chân hoàn toàn giống kỹ thuật di động 2 bước ném rổ 1 tay trên vai [E4]."* (Tức bước 1 chân cùng bên tay thuận, bước 2 chân nghịch giậm nhảy).
- **Mã nguồn ([layup.py:26](file:///D:/NITS/src/rules/layup.py#L26)):**
  ```python
  CORE_CHECKS["E6"] = tuple(rule for rule in COMMON if rule not in ("takeoff_foot", "catch_support")) + ("release_extension",)
  ```
- **Bản chất mâu thuẫn:** Mã nguồn gạt bỏ hoàn toàn `takeoff_foot` khỏi E6 với lý do tự suy luận rằng ném 2 tay thì không có tay ném chính để đối chiếu chân giậm. Điều này vi phạm chỉ dẫn trực tiếp của giáo trình.

### 3. Phạt sai hướng trôi dạt và cấm nhảy Fadeaway ở Nhảy ném (E3c)
- **Giáo trình (Dòng 494, 503):** 
  - Dòng 494: Lưu ý *"Khi nhảy ném rổ phải nhảy thẳng không lao người về trước."* (Cấm lao về phía trước rổ / chiều sâu sân).
  - Dòng 503: Công nhận biến thể chính thức: *"Ném rổ khi nhảy được thực hiện bằng cách nghiêng thân người ra sau cũng được áp dụng... (Fadeaway jump shot)"*.
- **Mã nguồn ([judge.py:299](file:///D:/NITS/src/rules/judge.py#L299), YAML `horizontal_drift: 0.6`):**
  ```python
  drift = float(hip[end - 1, 0] - hip[jump_start, 0])
  check("drift", "E3c", drift, "horizontal_drift", abs(drift) > LIMIT["horizontal_drift"], end - 1, ...)
  ```
- **Bản chất mâu thuẫn:** 
  1) Code dùng trị tuyệt đối `abs(drift)` trên trục x ảnh 2D, phạt cả trôi sang trái/phải trên khung hình thay vì hướng lao ra trước vào rổ.
  2) Việc lấy `abs(drift)` dẫn đến triệt tiêu kỹ thuật nhảy ngả sau (Fadeaway) tại dòng 503, vì háng lùi ra sau cũng sẽ bị tính là lỗi `E3c`.

### 4. Đánh đồng cả ném sớm và ném muộn vào lỗi "Bóng ra tay thường muộn" (E3a)
- **Giáo trình (Dòng 496):** Định danh lỗi sai duy nhất về thời điểm ra bóng: *"1. Bóng ra tay không chính xác thường muộn."*
- **Mã nguồn ([judge.py:295](file:///D:/NITS/src/rules/judge.py#L295), YAML `apex_lag: 0.17`):**
  ```python
  check("apex_timing", "E3a", lag, "apex_lag", abs(lag) > LIMIT["apex_lag"], release, ...)
  ```
- **Bản chất mâu thuẫn:** Code dùng `abs(lag) > 0.17`, nghĩa là ra tay trước đỉnh nhảy >0.17s (ném vội / ném khi đang bay lên) cũng bị kết tội là `E3a` ("Bóng ra tay thường muộn").

### 5. Gán lỗi gập cổ tay thành lỗi duỗi khuỷu và độ cao cổ tay (E2c)
- **Giáo trình (Dòng 471):** Mô tả lỗi 4: *"4. Không gập được cổ tay và miết ngón tay theo bóng. Nguyên nhân: Do chưa có cảm giác gập cổ tay. Sợ bóng đi quá mạnh hoặc quá yếu. Động tác tay cuối cùng không đúng."*
- **Mã nguồn ([judge.py:191, 194](file:///D:/NITS/src/rules/judge.py#L191), [judge.py:26](file:///D:/NITS/src/rules/judge.py#L26)):**
  ```python
  check("release_extension", "E2c", angle, "release_angle", angle < LIMIT["release_angle"], release, ...)
  check("wrist_above_head", "E2c", above, "wrist_head_margin", above < LIMIT["wrist_head_margin"], release, ...)
  ```
  Và định nghĩa tên lỗi: `NAMES["E2c"] = "Tay chưa duỗi/cổ tay chưa qua đầu (proxy follow-through)"`.
- **Bản chất mâu thuẫn:** Đổi hoàn toàn cơ quan giải phẫu: Lỗi gốc xảy ra tại **khớp cổ tay và đốt ngón tay**, mã nguồn lại kiểm tra **khớp khuỷu** (góc duỗi <145°) và **khớp vai/cánh tay** (cổ tay chưa cao hơn mũi). Người tập gập cổ tay rất tốt nhưng khuỷu hơi cong (140°) sẽ bị máy báo sai lỗi "Không gập được cổ tay".

### 6. Bỏ sót tay thứ hai dang ngang trong các tư thế phòng thủ (G1, G4, G5, I1, I2)
- **Giáo trình (Dòng 630, 654, 662, 713, 734):** Mọi tư thế phòng thủ chân trước chân sau đều quy định rõ hành vi 2 tay: *"Tay cùng bên với chân trước giơ lên cao, tay kia dang ngang sang bên cạnh"* (hoặc dang ngang chếch xuống).
- **Mã nguồn ([defense.py:173-176](file:///D:/NITS/src/rules/defense.py#L173-L176)):**
  ```python
  raised = np.max(p[:, [5, 6], 1]-p[:, [9, 10], 1], axis=1)
  record('hands', 'hands', raised, arm_mask, raised < LIMIT['hand_up'], 'hand_up')
  unknown('hand_side', 'Which foot is in front and whether the opposite hand spreads cannot be established in depth')
  ```
- **Bản chất mâu thuẫn:** Code chỉ kiểm tra `max` độ cao 2 tay (`raised >= hand_up`), tức **chỉ cần 1 tay giơ lên là ĐẠT**, hoàn toàn bỏ qua việc tay còn lại có dang ngang hay không (tay kia đút túi quần hoặc buông thõng vẫn vượt qua bài kiểm tra).

### 7. Đồng nhất ngưỡng độ rộng chân giữa "rộng bằng vai" và "rộng hơn vai" (G1 vs G2; I1_HIGH vs I1_MEDIUM)
- **Giáo trình:**
  - G1 (dòng 630): *"khoảng cách 2 chân rộng bằng vai"*.
  - G2 (dòng 639): *"Hai chân đứng song song, tách rộng hơn vai"*.
  - I1 Cao (dòng 713): *"tách rộng bằng vai"*.
  - I1 Trung bình (dòng 715): *"tách rộng hơn vai"*.
- **Mã nguồn ([defense.py:160-164](file:///D:/NITS/src/rules/defense.py#L160-L164), YAML `width_min: 0.8`, `width_max: 2.8`):**
- **Bản chất mâu thuẫn:** Cả hai trạng thái "bằng vai" (1.0x) và "rộng hơn vai" (>1.0x) đều bị gom chung vào một dải cực rộng `[0.8, 2.8]` độ rộng vai. Một vận động viên đứng hẹp hơn vai (0.85x) vẫn được chấm đỗ ở tư thế G2 và I1 Trung bình.

### 8. Ép UNKNOWN dù đo được thời điểm ra tay ở Lên rổ dưới thấp (E5)
- **Giáo trình (Dòng 541):** Tiêu chí: *"Khi tay và thân người đã vươn lên đến điểm cao nhất thì dùng lực cổ tay và các ngón tay đẩy bóng đi"*.
- **Mã nguồn ([layup.py:205, 86-89](file:///D:/NITS/src/rules/layup.py#L205)):**
  ```python
  timing_code = {"E4": "E4b", "E5": None, "E6": "E6b", "E7": "E7a", "E8": "E8a", "E9": "E9a"}[action]
  # và trong check():
  if code is None:
      unknown(rule, "Measurement available but taxonomy has no corresponding error for this variant", tier)
  ```
- **Bản chất mâu thuẫn:** Thuật toán tính được `apex_timing` của E5, nhưng cố tình từ chối đánh giá và ép thành `unknown` chỉ vì tài liệu taxonomy trung gian không định nghĩa mã lỗi vội vàng cho E5, làm suy giảm độ bao phủ kỹ thuật thực tế.

### 9. Triệt tiêu khả năng đánh giá gối phòng thủ ở góc quay chính diện (G2, G3, I3)
- **Giáo trình (Dòng 639, 646, 738):** Cả 3 động tác G2, G3, I3 đều là tư thế đứng hai chân song song đối diện người tấn công, yêu cầu cơ sinh học cốt lõi là *"hai đầu gối khuỵu, thân người hạ thấp"*.
- **Mã nguồn ([defense.py:151-156](file:///D:/NITS/src/rules/defense.py#L151-L156)):**
  ```python
  if profile:
      # record knee
  else:
      unknown('knee', 'Knee flexion plane not established: frontal/oblique 2D angles cannot establish standing height')
  ```
- **Bản chất mâu thuẫn:** Động tác đứng đối diện (frontal) nhưng thuật toán chỉ chấp nhận tính góc gối khi người tập quay nghiêng (`profile`). Hệ quả: 100% video quay trượt ngang hoặc phòng thủ chính diện chuẩn mực đều bị trả về `unknown` ở tiêu chí gối khuỵu!

### 10. Tự chế quy định không bắt chéo chân ở Trượt ngang (G3)
- **Giáo trình (Dòng 645–662):** Mô tả kỹ thuật trượt ngang là chân đạp đất di chuyển trước, chân kia trượt theo ngay; lỗi sai gồm trượt chậm, mất thăng bằng, thân nhấp nhô, chân nhấc cao. Hoàn toàn không cấm bắt chéo chân.
- **Mã nguồn ([defense.py:220-221](file:///D:/NITS/src/rules/defense.py#L220-L221), YAML `cross_margin: 0.1`):** Cài đặt hàm phạt `cross` khi tọa độ x hai cổ chân đảo thứ tự so với vai.
- **Bản chất mâu thuẫn:** Đưa vào quy tắc cấm bắt chéo chân không có trong văn bản giáo trình gốc (được xác nhận tại [05_defense.md:39](file:///D:/NITS/docs/05_defense.md#L39)).

---

## PHẦN 3: DANH SÁCH CÁC KIỂM TRA TỰ CHẾ NGOÀI GIÁO TRÌNH (NOT-IN-TEXTBOOK CHECKS)

Dưới đây là các kiểm tra, ngưỡng đo hoặc mã lỗi do nhóm phát triển tự sáng tác, cần được đối chiếu hoặc xem xét loại bỏ:

| STT | Tên kiểm tra / Mã lỗi | Tệp & Dòng mã | Bản chất kiểm tra của code | Có căn cứ gián tiếp trong Giáo trình? | Đề xuất kiến trúc |
|---|---|---|---|---|---|
| 1 | `cross` (G3) | [defense.py:220](file:///D:/NITS/src/rules/defense.py#L220) | Cấm đảo thứ tự 2 chân khi trượt ngang (`order < -0.1 torso`) | **KHÔNG.** Giáo trình dòng 646–662 không hề đề cập. | Chuyển thành cờ phụ (advisory proxy) hoặc gỡ bỏ khỏi core check. |
| 2 | `shoulder_band` (C1, C3, C5) | [passing.py:216-218](file:///D:/NITS/src/rules/passing.py#L216-L218) | Ép cổ tay khi kết thúc chuyền phải nằm trong dải hẹp quanh vai (`finish_height <= 0.45 torso`) | **KHÔNG.** C1 dòng 228 chỉ yêu cầu duỗi thẳng tay, 2 lưng bàn tay hướng vào nhau. | Loại bỏ việc phạt fail; chỉ dùng làm mốc định vị pha kết thúc. |
| 3 | `post_stop_sway` (A8, A9) | [dribble_move.py:415](file:///D:/NITS/src/rules/dribble_move.py#L415) | Phạt dao động lắc lư của hông sau khi dừng > 0.3 torso | **CÓ (gián tiếp).** Dòng 156 nêu lỗi "Không giữ được thăng bằng khi dừng". | Giữ lại, nhưng ghi chú rõ là proxy nhân tạo cho mất thăng bằng. |
| 4 | `D1_posture` (D1) | [dribble_move.py:184](file:///D:/NITS/src/rules/dribble_move.py#L184) | Tự đặt tên mã lỗi `D1_posture` khi góc gối > 165° | **CÓ (gián tiếp).** Dòng 375 nêu "gối khuỵu trọng tâm thấp", nhưng bảng lỗi dòng 383 không có lỗi này. | Chuẩn hóa lại mã lỗi, tránh đặt mã lai tạp gây hiểu nhầm là nhãn chuẩn giáo trình. |
| 5 | `hang_time` (E4, E6, E7, E8) | [layup.py:303](file:///D:/NITS/src/rules/layup.py#L303) | Ép thời gian bay trên không tối thiểu phải đạt 0.2s (`flight >= 0.2s`) | **CÓ (gián tiếp).** Dòng 522 nêu lỗi "không có độ dừng trên không". | Giữ lại làm proxy đo độ dừng trên không. |
| 6 | `step_in` (C1) | [passing.py:233](file:///D:/NITS/src/rules/passing.py#L233) | Ép buộc phải có bước chân tiến lên phía trước >= 0.15 torso | **KHÔNG.** C1 dòng 228 chỉ nói "chân sau đạp đất", không bắt buộc bước chân lên (khác với C4 dòng 282 bắt buộc 1 bước lên). | Cho phép người chuyền đứng tại chỗ đạp chân mà không bị bắt buộc bước chân. |
| 7 | `wrist_above_head` (E2) | [judge.py:194](file:///D:/NITS/src/rules/judge.py#L194) | Phạt nếu cổ tay lúc ra bóng không vượt qua đỉnh mũi | **KHÔNG.** Dòng 471 chỉ nói về gập cổ tay. | Gỡ khỏi nhóm lỗi E2c; chuyển sang chẩn đoán follow-through chung. |

---

## PHẦN 4: BẢNG TỔNG HỢP ĐỘ BAO PHỦ THEO NHÓM ĐỘNG TÁC (COVERAGE SUMMARY TABLE)

Thống kê chi tiết toàn bộ 9 nhóm kỹ thuật trong Chương 2 Giáo trình Bóng rổ:

| Nhóm kỹ thuật | Tổng mục Giáo trình | Tiêu chí ĐÚNG | Lỗi SAI | IMPLEMENTED (Pose đo trực tiếp) | PROXY (Đo qua biến đại diện) | UNKNOWN-by-design (Bóng/Tay/Luật) | MISSING (Bỏ sót hoàn toàn) | Tỷ lệ bao phủ có mã (%) |
|---|---|---|---|---|---|---|---|---|
| **Nhóm A: Di chuyển không bóng** (A0–A10) | 11 kỹ thuật | 34 | 14 | 0 | 18 | 8 | 22 | 54.2% |
| **Nhóm B: Bắt bóng** (B1–B2) | 2 kỹ thuật | 11 | 4 | 0 | 7 | 8 | 0 | 100.0% |
| **Nhóm C: Chuyền bóng** (C1–C9) | 9 kỹ thuật | 41 | 16 | 0 | 17 | 15 | 25 | 56.1% |
| **Nhóm D: Dẫn bóng** (D1–D3) | 3 kỹ thuật | 16 | 6 | 0 | 10 | 9 | 3 | 86.4% |
| **Nhóm E: Ném rổ** (E1–E9) | 9 kỹ thuật | 55 | 24 | 4 | 33 | 24 | 18 | 77.2% |
| **Nhóm F: Đột phá cá nhân** (F0–F2) | 3 kỹ thuật | 14 | 4 | 2 (Tier R) | 2 | 4 | 10 | 44.4% |
| **Nhóm G: Di chuyển phòng thủ** (G1–G5) | 5 kỹ thuật | 16 | 3 | 0 | 10 | 4 | 5 | 73.7% |
| **Nhóm H: Cướp, phá, cắt bóng** (H1–H6) | 6 kỹ thuật | 12 | 0 | 0 | 0 | 0 | 12 | 0.0% |
| **Nhóm I: Phòng thủ cá nhân** (I1–I6) | 6 kỹ thuật | 15 | 4 | 0 | 6 | 5 | 8 | 57.9% |
| **TỔNG CỘNG CHƯƠNG 2** | **54 kỹ thuật** | **214** | **75** | **6** | **103** | **77** | **103** | **64.4%** |

*Ghi chú thống kê:*
- Số lượng tính theo từng tiêu chí kỹ thuật giải phẫu và từng mục lỗi sai riêng biệt được bóc tách từ văn bản nguồn.
- Tỷ lệ bao phủ có mã = `(IMPLEMENTED + PROXY + UNKNOWN-by-design) / Tổng tiêu chí & lỗi`.
- 103 mục MISSING bao gồm: các kỹ thuật bị bỏ quên hoàn toàn (A0, A2, A6, A7, C2, C4, C8, C9, D3, E1, toàn bộ Nhóm H), các tiêu chí giải phẫu bị lờ đi (ví dụ độ ngả thân A1, A3; khuỷu làm trụ D1), và các lỗi sai chiến thuật chưa lập trình.

---

## PHẦN 5: DANH MỤC KHẮC PHỤC THEO MỨC ĐỘ ƯU TIÊN (PRIORITISED FIX LIST)

Dành cho đội ngũ kỹ sư triển khai hệ thống quy tắc ([src/rules/](file:///D:/NITS/src/rules/)):

### ƯU TIÊN CAO (HIGH PRIORITY) – Sửa ngay để tránh phán quyết sai lệch cơ sinh học

1. **Sửa mâu thuẫn triệt tiêu xoay thân ở `C5b` trong [passing.py:254](file:///D:/NITS/src/rules/passing.py#L254):**
   - *Hiện trạng:* Đang phạt `twist > 20.0` (xoay vai so với hông lớn hơn 20° bị coi là lỗi thân vặn vỏ đỗ).
   - *Khắc phục:* Đảo ngược logic kiểm tra. Lỗi "thân vặn vỏ đỗ" là do **thiếu xoay vai đồng bộ hoặc xoay ngược chiều ném**. Cần đổi thành: Phạt nếu không có xoay thân (`twist < 10°`) hoặc thân xoay sai hướng truyền lực. Cho phép dải xoay vai tự nhiên từ 25° đến 60°.

2. **Khôi phục kiểm tra chân giậm nhảy `takeoff_foot` cho Lên rổ 2 tay `E6` trong [layup.py:26](file:///D:/NITS/src/rules/layup.py#L26):**
   - *Hiện trạng:* E6 bị gạt bỏ `takeoff_foot` vì lý do ném 2 tay.
   - *Khắc phục:* Bổ sung tham số `dominant_hand` hoặc quy ước hướng tiếp cận rổ (tiếp cận bên phải giậm chân trái, tiếp cận bên trái giậm chân phải) để khôi phục việc kiểm tra chân giậm nhảy theo đúng dòng 556 giáo trình.

3. **Sửa chiều kiểm tra trôi dạt `E3c` và mở đường cho Fadeaway trong [judge.py:299](file:///D:/NITS/src/rules/judge.py#L299):**
   - *Hiện trạng:* Lấy `abs(drift) > 0.6` trên trục x 2D, phạt cả trôi lùi.
   - *Khắc phục:* Nếu góc quay là profile, dùng dấu có hướng: chỉ phạt trôi về phía trước (`drift * direction > 0.6`). Nếu trôi lùi ra sau (`drift * direction < 0`), gắn nhãn biến thể `Fadeaway` hợp lệ theo dòng 503 thay vì phạt lỗi.

4. **Sửa lỗi ép UNKNOWN vô lý ở Lên rổ 1 tay dưới thấp `E5` trong [layup.py:205](file:///D:/NITS/src/rules/layup.py#L205):**
   - *Hiện trạng:* Gán `timing_code = None` làm tê liệt việc đánh giá ra bóng tại đỉnh nhảy của E5.
   - *Khắc phục:* Gán mã kiểm tra thời điểm ra tay cho E5 (ví dụ `E5_timing` hoặc dùng chung tiêu chí ra bóng đỉnh nhảy), kích hoạt đánh giá `apex_timing`.

5. **Giải quyết bế tắc đánh giá gối phòng thủ góc chính diện trong [defense.py:156](file:///D:/NITS/src/rules/defense.py#L156):**
   - *Hiện trạng:* Trượt ngang G3 và tư thế song song G2/I3 luôn bị UNKNOWN ở góc quay chính diện.
   - *Khắc phục:* Xây dựng proxy hạ thấp trọng tâm cho góc chính diện: dùng tỷ số khoảng cách thẳng đứng hông–cổ chân chia cho chiều dài cẳng chân (`(hip_y - ankle_y) / shin_length`) hoặc tỷ số hạ thấp háng so với lúc đứng thẳng. Không được bỏ trắng tiêu chí gối khuỵu khi VĐV đứng chính diện.

---

### ƯU TIÊN TRUNG BÌNH (MEDIUM PRIORITY) – Nâng cao độ trung thực và tính đầy đủ

6. **Bổ sung kiểm tra tay thứ hai dang ngang trong phòng thủ ([defense.py:173-176](file:///D:/NITS/src/rules/defense.py#L173-L176)):**
   - Kiểm tra đồng thời: 1 tay vươn cao (`hand_up`) VÀ tay còn lại dang ngang (`spread >= 0.25 torso`, `down >= 0.1 torso`). Không chấp nhận tư thế chỉ giơ 1 tay mà tay kia buông thõng.

7. **Tách biệt ném sớm và ném muộn trong `E3a` ([judge.py:295](file:///D:/NITS/src/rules/judge.py#L295)):**
   - Chỉ gán lỗi `E3a` ("ra tay muộn") khi `lag > 0.17s` (sau đỉnh nhảy). Nếu `lag < -0.17s` (ném sớm / ném vội khi chưa tới đỉnh), gán mã cảnh báo ném vội, không đánh đồng vào tên lỗi ném muộn của giáo trình.

8. **Tách biệt ngưỡng độ rộng chân giữa G1 và G2 ([defense.py:162](file:///D:/NITS/src/rules/defense.py#L162)):**
   - G1 (bằng vai): dải chấp nhận `[0.85, 1.25]` độ rộng vai.
   - G2 (rộng hơn vai): dải chấp nhận `[1.15, 2.5]` độ rộng vai. Ngăn chặn việc đứng hẹp hơn vai vẫn đỗ bài thi G2.

9. **Bổ sung các tiêu chí tư thế bị bỏ sót ở Chạy tự nhiên `A1` ([dribble_move.py:21](file:///D:/NITS/src/rules/dribble_move.py#L21)):**
   - Đưa kiểm tra góc gối khuỵu (`knee_flexion`), độ dốc thân người về trước (`trunk_lean`) và biên độ gập/đánh tay vào `CORE_CHECKS["A1"]`.

10. **Minh bạch hóa việc gán lỗi `E2c` ([judge.py:191](file:///D:/NITS/src/rules/judge.py#L191)):**
    - Trả `E2c` ("không gập được cổ tay") về đúng trạng thái UNKNOWN (Tier H). Kiểm tra duỗi thẳng khuỷu tay và vươn tay qua đầu nên được chuyển thành tiêu chí kiểm tra tư thế kết thúc (Follow-through gate), không chụp mũ vào lỗi cổ tay.

---

### ƯU TIÊN THẤP (LOW PRIORITY) – Hoàn thiện kiến trúc và mở rộng danh mục

11. **Gỡ bỏ hoặc chuyển thành Advisory đối với quy tắc cấm bắt chéo chân `cross` ([defense.py:220](file:///D:/NITS/src/rules/defense.py#L220)):**
    - Ghi chú rõ ràng trong tài liệu và giao diện rằng đây là quy chuẩn vận hành mở rộng, không bắt nguồn từ nguyên văn giáo trình.

12. **Bổ sung các kỹ thuật nền tảng còn thiếu:**
    - Hiện thực tối thiểu ở mức nhận diện biến cố / UNKNOWN-by-design cho các động tác: `A0` (Đi), `A2` (Chạy biến tốc), `A6/A7` (Nhảy 1/2 chân), `C2` (Chuyền bật đất), `E1` (Ném 2 tay ngực).

13. **Điều chỉnh chính sách phán quyết verdict cho các động tác ít check P ([verdict.py:72-74](file:///D:/NITS/src/rules/verdict.py#L72-L74)):**
    - Động tác `E9` chỉ có 1 check P (`hook_arm`), các động tác `F1/F2` không có check P nào. Quy định `min_evaluable_P = 2` hiện tại khiến các động tác này vĩnh viễn không thể đạt kết quả `DUNG`. Cần có cơ chế cho phép linh hoạt ngưỡng `min_evaluable_P = 1` hoặc `= 0` đối với các kỹ thuật phụ thuộc Tier R.

---
*Báo cáo được lập độc lập bởi Antigravity Fidelity Auditor, bảo đảm tính khách quan, đối chiếu chính xác từng dòng văn bản và từng dòng lệnh.*
