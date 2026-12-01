# Báo cáo Tiến độ & Kết quả Kiểm toán Độ trung thực Kỹ thuật (Fidelity Audit Round 2)

**Tệp kiểm toán chính:** `D:\NITS\docs\12_traceability_v2.csv`  
**Bộ quy chuẩn đối chiếu:** Giáo trình Bóng rổ (`D:\NITS\docs\source_text\giao_trinh_bong_ro.txt`), Chương 2: *Kỹ thuật bóng rổ* (dòng 98–771 theo quy ước LF-only).  
**Hiện thực kiểm toán:** Toàn bộ các module trong `src/rules/` (`chest_shot.py`, `judge.py`, `layup.py`, `defense.py`, `dribble_move.py`, `passing.py`, `passing_more.py`, `steal.py`).

---

## 1. Danh sách Nhóm Động tác Đã Hoàn thành (100% Chương 2)

Tất cả 9 nhóm động tác trong Chương 2 đã được rà soát, trích xuất từng tiêu chí kỹ thuật ("Phân tích kỹ thuật") và từng lỗi sai ("Những sai lầm thường mắc"), tách các câu ghép thành các dòng độc lập, và đối chiếu cơ sinh học với mã nguồn `src/rules/`:

1. **Nhóm E – Kỹ thuật ném rổ (Hoàn thành)**
   - Bao gồm toàn bộ các động tác: E1 (Tại chỗ 2 tay trước ngực), E2 (Tại chỗ 1 tay trên cao), E3 (Nhảy ném 1 tay trên cao), E4 (Di động 2 bước 1 tay trên cao / layup), E5 (Di động 2 bước 1 tay dưới thấp), E6 (Di động 2 bước 2 tay dưới thấp), E7 (Di động 2 bước 1 tay móc xuôi), E8 (Di động 2 bước 1 tay móc ngược), E9 (Ném rổ móc câu).
   - Tệp hiện thực: `chest_shot.py`, `judge.py`, `layup.py`.
   - Tổng số dòng: 194 dòng.

2. **Nhóm G – Di chuyển phòng thủ (Hoàn thành)**
   - Bao gồm: G1 (Tư thế đứng chân trước chân sau), G2 (Tư thế hai chân song song), G3 (Trượt ngang), G4 (Trượt tiến), G5 (Trượt lùi).
   - Tệp hiện thực: `defense.py`.
   - Tổng số dòng: 52 dòng.

3. **Nhóm I – Kèm người & Tư thế phòng thủ cá nhân (Hoàn thành)**
   - Bao gồm: I1 (Các tư thế phòng thủ cơ bản: cao, trung bình, thấp), I2 (Tư thế tay chân / kèm người ném rổ), I3 (Kèm người dẫn bóng / không bóng), I4 (Phòng thủ khi đối phương đột phá) và các lỗi sai chung phòng thủ cá nhân.
   - Tệp hiện thực: `defense.py`.
   - Tổng số dòng: 38 dòng.

4. **Nhóm D – Kỹ thuật dẫn bóng (Hoàn thành)**
   - Bao gồm: D1 (Dẫn bóng tại chỗ và di chuyển), D3 (Dẫn bóng thay đổi tốc độ), D2 (Dẫn bóng đổi hướng: đổi tay, qua sau lưng, qua háng).
   - Tệp hiện thực: `dribble_move.py`.
   - Tổng số dòng: 25 dòng.

5. **Nhóm C – Kỹ thuật chuyền bóng (Hoàn thành)**
   - Bao gồm: C1 (Chuyền 2 tay trước ngực), C2 (Chuyền 2 tay bật đất), C3 (Chuyền 2 tay trên đầu), C4 (Chuyền 2 tay từ dưới thấp), C5 (Chuyền 1 tay trên vai), C6 (Chuyền 1 tay dưới thấp), C7 (Chuyền 1 tay bên mình), C8 (Chuyền 1 tay bật đất), C9 (Chuyền bóng kín: dưới tay, sau lưng, qua vai).
   - Tệp hiện thực: `passing.py`, `passing_more.py`.
   - Tổng số dòng: 111 dòng.

6. **Nhóm F – Kỹ thuật đột phá cá nhân (Hoàn thành)**
   - Bao gồm: Tư thế chuẩn bị đột phá (F0), F1 (Đột phá bằng bước chéo), F2 (Đột phá bằng bước thuận) và các lỗi sai phạm luật chạy bước / lộ ý đồ.
   - Tệp hiện thực: `layup.py`.
   - Tổng số dòng: 27 dòng.

7. **Nhóm H – Kỹ thuật cướp, phá, cắt bóng (Hoàn thành)**
   - Bao gồm: H1 (Cướp bóng kéo về), H2 (Cướp bóng đẩy ra), H3 (Phá bóng khỏi 2 tay đối phương), H4 (Phá bóng khi đối phương dẫn bóng), H5 (Phá bóng khi ném rổ), H6 (Cắt bóng).
   - Tệp hiện thực: `steal.py`.
   - Tổng số dòng: 32 dòng.

8. **Nhóm B – Khống chế bóng: Bắt bóng (Hoàn thành)**
   - Bao gồm: B1 (Bắt bóng bằng 2 tay), B2 (Bắt bóng bằng 1 tay).
   - Tệp hiện thực: `passing.py`.
   - Tổng số dòng: 27 dòng.

9. **Nhóm A – Kỹ thuật di chuyển không bóng (Hoàn thành)**
   - Bao gồm: A0 (Đi), A1 (Chạy tự nhiên), A2 (Chạy biến tốc), A3 (Chạy lùi), A4 (Chạy nghiêng), A5 (Chạy biến hướng), A6 (Nhảy bằng 2 chân), A7 (Nhảy bằng 1 chân), A8 (Dừng bằng 2 bước), A9 (Nhảy dừng), A10 (Kỹ thuật quay người trước/sau).
   - Tệp hiện thực: `dribble_move.py`.
   - Tổng số dòng: 73 dòng.

---

## 2. Kết quả Chạy Kiểm định Cơ học (Verifier Output)

Đã chạy công cụ kiểm định cơ học nghiêm ngặt `tools/verify_traceability.py`:
- **Tổng số dòng:** 579 dòng.
- **Số dòng hợp lệ (verified):** 579 dòng.
- **Số dòng bị từ chối (rejected):** 0 dòng (Tỷ lệ từ chối = 0.0%, đạt yêu cầu < 5%).
- **Trích xuất nguyên văn:** 100% trích dẫn (quote >= 15 ký tự) khớp chính xác từng ký tự và dấu tiếng Việt trong dòng giáo trình được dẫn chứng (quy ước LF-only).
- **Tham chiếu mã nguồn:** 100% `impl_file` tồn tại trong `src/rules/` và `impl_key` có mặt trong tệp mã nguồn tương ứng.
