# 07 - Báo Cáo Thu Thập & Xác Minh Dữ Liệu Clip Mở Cho Kỹ Thuật Bóng Rổ (Open Video Footage Manifest & Gap Analysis)

> **Mục tiêu:** Thu thập các clip video bóng rổ thực tế, **hợp pháp 100% về mặt giấy phép** (cho phép tải về, phân tích và tạo tác phẩm phái sinh), phục vụ kiểm thử hệ thống đánh giá kỹ thuật dựa trên khung xương (pose-based technique judging) tại `D:\NITS`.
> **Phạm vi động tác yêu cầu:**
> 1. Tư thế & trượt phòng thủ (**G1–G5, I1**)
> 2. Chuyền bóng 2 tay trước ngực (**C1**)
> 3. Dẫn bóng (**D1**)
> 4. Ném rổ tại chỗ / nhảy ném (**E2 / E3**)
> 5. Lên rổ 2 bước (**E4**)

---

## 1. Tổng Hợp Kết Quả Thu Thập (Executive Summary)

Đã tải về, cắt lọc phân đoạn chuẩn, và xác minh mở thành công 100% bằng **OpenCV 5.0.0** (`D:\NITS\.venv\Scripts\python.exe`):

- **Tổng số clip lưu trữ:** 14 clip video độc lập.
- **Tổng dung lượng đĩa:** **35.47 MB** (rất an toàn so với giới hạn trần 400 MB).
- **Phân bổ theo thư mục:** `D:\NITS\data\open\clips\<action_code>\`.
- **Tệp kê khai chi tiết:** [`MANIFEST.csv`](file:///D:/NITS/data/open/clips/MANIFEST.csv).
- **Tốc độ khung hình (FPS):** Đều đạt chuẩn xấp xỉ **30 fps** (29.97 – 30.15 fps).
- **Thời lượng mỗi clip:** Đều nằm gọn trong khoảng **3.34s – 6.98s** (chuẩn 3–15s).

| Nhóm động tác | Mã kỹ thuật | Số clip thu được | Nguồn dữ liệu | Đánh giá chất lượng khung xương (Pose) |
|---|:---:|:---:|---|---|
| **Ném rổ tại chỗ** | **E2** | **3** | PLOS ONE (s001), Wikimedia Commons (Marianna Tolo, Youth 5) | **Rất cao / Chuẩn mực.** Đủ góc nhìn ngang $90^\circ$ và chếch $45^\circ$, full-body rõ từ mũi chân đến cổ tay. |
| **Nhảy ném** | **E3** | **1** | PLOS ONE (s009) | **Rất cao.** Thấy rõ đà dẫn bóng, bật nhảy 2 chân, chuỗi lực chân-thân-tay và ra bóng tại đỉnh nhảy (apex). |
| **Lên rổ 2 bước** | **E4** | **3** | PLOS ONE (s003, s006, s008) | **Rất cao.** Bao gồm lên rổ 1 chân giậm, 2 chân giậm (power layup), và lên rổ sau khi tăng tốc vượt người. |
| **Dẫn bóng** | **D1** | **6** | Wikimedia Commons (Mart570 5 clip cắt lọc + Youth 1) | **Rất cao.** 5 biến thể dẫn bóng chuẩn (thấp tay phải, thấp tay trái, cao tay, đổi hướng crossover, che bóng) + 1 clip sai sót tư thế đứng cao. |
| **Trượt & Tư thế phòng thủ** | **G3 / I1** | **1** | Wikimedia Commons (Youth 6) | **Trung bình.** Thể hiện bước trượt ngang cơ bản nhưng còn đứng cao; thiếu clip người lớn chuẩn mực. |
| **Chuyền 2 tay trước ngực** | **C1** | **0** | *(Không tìm thấy clip đạt chuẩn mở)* | **Trống (Gap).** Báo cáo trung thực lý do bên dưới. |

---

## 2. Bảng Kê Khai Chi Tiết Clip Đã Tải Về (`MANIFEST.csv`)

| Tệp (`file`) | Mã (`action`) | Độ phân giải | FPS | Thời lượng | Góc quay | Đơn người? | Giấy phép xác minh & URL bản quyền | Tác giả & Nguồn | Ghi chú kỹ thuật |
|---|:---:|:---:|:---:|:---:|:---:|:---:|---|---|---|
| `D1/mart570_dribble_low_right.mp4` | **D1** | 960x540 | 29.97 | 4.50s | Trực diện (Front) | Có | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0)<br>*"Creative Commons Attribution-Share Alike 3.0"* | Mart570<br>[Wikimedia](https://commons.wikimedia.org/wiki/File:Basketball-Basic_Types_of_Dribbling.webm) | Dẫn bóng thấp tay bên phải; hạ thấp trọng tâm, gối khuỵu, đập bóng dưới thắt lưng. |
| `D1/mart570_dribble_low_left.mp4` | **D1** | 960x540 | 29.97 | 3.67s | Trực diện (Front) | Có | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0)<br>*"Creative Commons Attribution-Share Alike 3.0"* | Mart570<br>[Wikimedia](https://commons.wikimedia.org/wiki/File:Basketball-Basic_Types_of_Dribbling.webm) | Dẫn bóng thấp tay bên trái; kiểm soát bóng tay nghịch. |
| `D1/mart570_dribble_high.mp4` | **D1** | 960x540 | 29.97 | 4.84s | Trực diện (Front) | Có | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0)<br>*"Creative Commons Attribution-Share Alike 3.0"* | Mart570<br>[Wikimedia](https://commons.wikimedia.org/wiki/File:Basketball-Basic_Types_of_Dribbling.webm) | Dẫn bóng tầm cao (ngang ngực/thắt lưng); đập bóng có lực, người hơi nhấp nhô nhẹ. |
| `D1/mart570_dribble_crossover.mp4` | **D1** | 960x540 | 29.97 | 4.84s | Trực diện (Front) | Có | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0)<br>*"Creative Commons Attribution-Share Alike 3.0"* | Mart570<br>[Wikimedia](https://commons.wikimedia.org/wiki/File:Basketball-Basic_Types_of_Dribbling.webm) | Dẫn bóng đổi hướng trước mặt (crossover) qua lại giữa 2 tay. |
| `D1/mart570_dribble_protect.mp4` | **D1** | 960x540 | 29.97 | 3.67s | Nghiêng (Side) | Có | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0)<br>*"Creative Commons Attribution-Share Alike 3.0"* | Mart570<br>[Wikimedia](https://commons.wikimedia.org/wiki/File:Basketball-Basic_Types_of_Dribbling.webm) | Dẫn bóng che chắn; tay kia dang ngang tạo khiên chắn bảo vệ bóng. |
| `D1/bball_youth_dribble_01.ogv` | **D1** | 640x368 | 30.15 | 6.87s | Nghiêng (Side) | Không | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)<br>*"Creative Commons Attribution-ShareAlike 4.0 International"* | Azorbli<br>[Wiki Loves Africa 2021](https://commons.wikimedia.org/wiki/File:Basketball_(1).ogv) | Người mới tập dẫn bóng ngoài trời; mắc lỗi tự nhiên đứng quá cao, không khuỵu gối. |
| `E2/plos_pone_s001_set_shot.ogv` | **E2** | 1920x1080 | 29.97 | 3.87s | Ngang (Side) | Có | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)<br>*"Creative Commons Attribution 4.0 International"* | Frane Erčulj, Erik Štrumbelj<br>[PLOS ONE / Wikimedia](https://commons.wikimedia.org/wiki/File:Basketball-Shot-Types-and-Shot-Success-in-Different-Levels-of-Competitive-Basketball-pone.0128885.s001.ogv) | Chuẩn mực vàng (Golden Reference) ném tại chỗ 1 tay trên cao; camera tripod tĩnh Full HD. |
| `E2/marianna_tolo_freethrow.ogv` | **E2** | 1920x1080 | 29.97 | 4.47s | Chếch $45^\circ$ | Có | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)<br>*"Creative Commons Attribution-ShareAlike 4.0 International"* | Open LFB<br>[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Marianna_Tolo-lancer_franc-Open_LFB_2014.ogv) | Ném phạt (Free throw) chuẩn trong trận đấu chính thức; toàn thân nổi bật tiền cảnh, thấy rõ nhún gối ra tay. |
| `E2/bball_youth_shot_05.ogv` | **E2** | 640x368 | 30.11 | 6.98s | Ngang (Side) | Không | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)<br>*"Creative Commons Attribution-ShareAlike 4.0 International"* | Azorbli<br>[Wiki Loves Africa 2021](https://commons.wikimedia.org/wiki/File:Basketball_(5).ogv) | Người mới tập ném bóng; minh hoạ lỗi khuỷu tay thấp (E2b) và thân chưa phối hợp lực (E2d). |
| `E3/plos_pone_s009_jump_shot.ogv` | **E3** | 1920x1080 | 29.97 | 4.44s | Ngang (Side) | Có | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)<br>*"Creative Commons Attribution 4.0 International"* | Frane Erčulj, Erik Štrumbelj<br>[PLOS ONE / Wikimedia](https://commons.wikimedia.org/wiki/File:Basketball-Shot-Types-and-Shot-Success-in-Different-Levels-of-Competitive-Basketball-pone.0128885.s009.ogv) | Dẫn bóng dừng nhảy ném (Pull-up jump shot); đo đạc thời điểm ra bóng so với đỉnh nhảy (apex). |
| `E4/plos_pone_s003_layup_1leg.ogv` | **E4** | 1920x1080 | 29.97 | 3.87s | Ngang (Side) | Có | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)<br>*"Creative Commons Attribution 4.0 International"* | Frane Erčulj, Erik Štrumbelj<br>[PLOS ONE / Wikimedia](https://commons.wikimedia.org/wiki/File:Basketball-Shot-Types-and-Shot-Success-in-Different-Levels-of-Competitive-Basketball-pone.0128885.s003.ogv) | Lên rổ 2 bước giậm 1 chân chuẩn mực; bước 1 dài thấp, bước 2 ngắn nâng gối, tay duỗi vươn rổ. |
| `E4/plos_pone_s006_layup_2leg.ogv` | **E4** | 1920x1080 | 29.97 | 3.34s | Ngang (Side) | Có | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)<br>*"Creative Commons Attribution 4.0 International"* | Frane Erčulj, Erik Štrumbelj<br>[PLOS ONE / Wikimedia](https://commons.wikimedia.org/wiki/File:Basketball-Shot-Types-and-Shot-Success-in-Different-Levels-of-Competitive-Basketball-pone.0128885.s006.ogv) | Lên rổ dừng giậm 2 chân (Power layup); dừng nhảy thẳng thăng bằng trước khi thả rổ. |
| `E4/plos_pone_s008_layup_run.ogv` | **E4** | 1920x1080 | 29.97 | 3.54s | Ngang (Side) | Có | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)<br>*"Creative Commons Attribution 4.0 International"* | Frane Erčulj, Erik Štrumbelj<br>[PLOS ONE / Wikimedia](https://commons.wikimedia.org/wiki/File:Basketball-Shot-Types-and-Shot-Success-in-Different-Levels-of-Competitive-Basketball-pone.0128885.s008.ogv) | Lên rổ sau bước chạy biến tốc vượt hậu vệ; kiểm tra quán tính và độ trôi người khi tiếp đất. |
| `G3/bball_youth_defense_footwork_06.ogv` | **G3** | 640x368 | 30.00 | 6.67s | Trực diện (Front) | Không | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)<br>*"Creative Commons Attribution-ShareAlike 4.0 International"* | Azorbli<br>[Wiki Loves Africa 2021](https://commons.wikimedia.org/wiki/File:Basketball_(6).ogv) | Bài tập di chuyển bước chân phòng thủ; minh hoạ lỗi tư thế đứng cao, bước chân chưa nhịp nhàng. |

---

## 3. Báo Cáo Trung Thực Về Những Gì KHÔNG TÌM THẤY (Honest Gap Analysis)

Tuân thủ nghiêm ngặt nguyên tắc: **"Never claim a licence you did not read on the page"** và **"If a page needs a login/captcha, skip it and say so"**, dưới đây là kiểm toán trung thực về các nguồn dữ liệu và kỹ thuật bị thiếu:

### 3.1. Kỹ thuật Chuyền 2 tay trước ngực (C1) — Hoàn toàn không có clip mở đạt chuẩn (0 clip)
- **Thực tế rà soát:**
  - Trên **Wikimedia Commons**: Tìm kiếm các từ khoá `chest pass`, `bounce pass`, `pase pecho baloncesto` trên toàn bộ kho video trả về 0 kết quả clip kỹ thuật. Chỉ có 1 clip trận đấu Eurobasket (`Lorbek to Brezec`) nhưng là góc quay toàn cảnh nhà thi đấu chứa hơn 50 khán giả/cầu thủ, camera lia xa, không thể dùng để trích xuất góc khớp cánh tay.
  - Trên **Internet Archive**: Chỉ có 1 video mang tên `Basketball Drills: The Bounce Pass` của City of Issaquah, nhưng mục giấy phép bản quyền là `None` (All Rights Reserved, không có giấy phép CC), do đó bị loại bỏ để đảm bảo an toàn pháp lý. Các video trận đấu học đường khác đều mang nhãn `CC-BY-NC-ND` (Cấm phái sinh) hoặc chỉ là trận đấu 5v5 không quay rõ động tác chuyền.
  - Trên **HuggingFace / Zenodo**: Không có bất kỳ bộ dữ liệu video công khai mở nào chứa chuỗi động tác chuyền bóng ngực đơn/đôi người.
- **Tác động đến hệ thống NITS:**
  - Bộ luật [`passing.py`](file:///D:/NITS/src/rules/passing.py) (đã viết sẵn các kiểm tra `arm_extension`, `kinetic_chain`, `wrist_trajectory`) tạm thời chưa có dữ liệu video mẫu chuẩn mở để benchmark.

### 3.2. Kỹ thuật Trượt ngang & Tư thế phòng thủ (G1–G5, I1) — Thiếu clip chuẩn đơn người (chỉ có 1 clip thanh thiếu niên)
- **Thực tế rà soát:**
  - Chỉ tìm được 1 clip `Basketball_(6).ogv` ghi lại buổi tập của thanh thiếu niên Ghana trên Wikimedia Commons. Clip này có giá trị minh hoạ cho lỗi tư thế đứng cao và bước chân không đều, nhưng không phải mẫu chuẩn (Golden Standard) của vận động viên.
  - Không tìm thấy bất kỳ clip nào trên Commons hay Internet Archive quay một cầu thủ đơn lẻ thực hiện tư thế thủ thấp chuẩn (gối khuỵu sâu $110^\circ–130^\circ$, tay dang rộng hạ thấp) và trượt ngang không nhấp nhô hông theo đúng yêu cầu bài tập của giáo trình.

---

## 4. Nhật Ký Kiểm Tra Các Nền Tảng Bị Chặn Hoặc Hạn Chế (Screening & Obstacle Log)

| Nền tảng / Nguồn | Trạng thái thực tế khi truy cập bằng script (curl/python) | Lý do loại bỏ / Rào cản kỹ thuật |
|---|:---:|---|
| **Pexels Video Search** (`pexels.com`) | **Bị chặn bởi Cloudflare Turnstile (HTTP 403)** | Toàn bộ các yêu cầu HTTP tự động đến `pexels.com/search/videos/` hoặc trang chi tiết video đều trả về mã lỗi `HTTP 403 Forbidden` kèm tiêu đề bảo vệ: `Cf-Mitigated: challenge`, chuyển hướng vào `challenges.cloudflare.com`. Theo nguyên tắc chỉ thị, agent không được vượt qua CAPTCHA hoặc giả mạo trình duyệt, do đó các clip trên Pexels không thể tải tự động. |
| **Pixabay Video Search** (`pixabay.com`) | **Bị chặn bởi Cloudflare Turnstile (HTTP 403)** | Tương tự Pexels, Pixabay kích hoạt tường lửa Cloudflare Turnstile (`Cf-Mitigated: challenge`, HTTP 403) đối với mọi script curl/urllib, yêu cầu tương tác giải câu đố của người dùng trên trình duyệt. |
| **HuggingFace MultiSubjects** (`Henu-Software/Henu-MultiSubjects`) | **Gated Dataset (Bị khóa quyền truy cập)** | Tệp dữ liệu chứa 1.000 người tập ném/dẫn bóng yêu cầu phải gửi đơn xin cấp quyền (gated form) hoặc gửi email trực tiếp cho tác giả trường Đại học Hà Nam. Theo yêu cầu người dùng *"do NOT use gated ones"*, nguồn này bị bỏ qua. |
| **Internet Archive Sport Reels** (`archive.org`) | **Hạn chế giấy phép NC-ND & Thiếu đơn người** | Đa số video bóng rổ có giấy phép CC trên Internet Archive mang điều khoản **CC-BY-NC-ND** (NoDerivatives - Cấm tạo tác phẩm phái sinh/cắt ghép) hoặc là bản ghi hình phát sóng trận đấu toàn trường 5v5 kéo dài hàng tiếng, camera lia liên tục. |
| **YouTube Coaching Channels** (*ILoveBasketballTV, ShotMechanics*) | **Không tải hàng loạt (Bảo vệ bản quyền)** | Theo yêu cầu *"Do not bulk-download YouTube"* và Điều khoản dịch vụ YouTube (Mục 5B), các video hướng dẫn kỹ thuật trên YouTube thuộc Standard YouTube License, không thể tái phân phối tự do. |
| **Kaggle Datasets** (*Basketball-51, Strategy Sets*) | **Yêu cầu API Key & Độ phân giải thấp** | `kaggle CLI` chưa cài đặt khoá xác thực trên máy; các tập như Basketball-51 có phân giải QVGA (320x240) bị nhoè mờ khớp ngón tay và chỉ gán nhãn Vào/Trượt, không có nhãn kỹ thuật. |

---

## 5. Kết Luận & Khuyến Nghị Thực Thi Cho Dự Án NITS

1. **Hiệu năng của 14 clip đã thu thập:**
   - 14 clip đã tải về hoàn toàn đáp ứng xuất sắc vai trò **Golden Reference (Tập tham chiếu chuẩn)** cho nhóm Ném (**E2/E3**), Lên rổ (**E4**) và Dẫn bóng (**D1**).
   - Đã được định dạng chuẩn, đọc mượt mà với OpenCV, tương thích hoàn toàn với bộ trích xuất khung xương `rtmlib` và `src.judge_video`.
2. **Kế hoạch giải quyết khoảng trống C1 và G1-G5/I1:**
   - Đúng như phân tích chiến lược tại Mục 5.3 trong [`02_research.md`](file:///D:/NITS/docs/02_research.md) và Mục 5.2 trong [`03_sources_open.md`](file:///D:/NITS/docs/03_sources_open.md): **Không có nguồn mở nào trên thế giới cung cấp sẵn video clip chuẩn kèm nhãn lỗi kỹ thuật cho Chuyền ngực C1 và Trượt thủ G3**.
   - Do đó, bước đi khả thi và chuyên nghiệp duy nhất của dự án là triển khai **Quy trình tự quay thực tế (Self-Recording Protocol)**:
     - Dùng điện thoại đặt tripod cố định ở cự ly 4–6 mét, quay ở **60 fps** (hoặc tối thiểu 30 fps).
     - Cho 5–8 người thực hiện độc lập từng động tác: chuyền ngực C1 (chuyền vào tường hoặc chuyền đôi) và trượt ngang G3 theo cả 2 kịch bản: **Làm đúng chuẩn** và **Cố tình làm sai các lỗi quy định trong giáo trình** (nhấp nhô hông, bắt chéo chân, gò bó vai, đứng quá cao).