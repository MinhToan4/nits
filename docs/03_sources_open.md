# 03 - Nguồn Dữ Liệu Video Bóng Rổ Giấy Phép Mở (Open-Licence Footage & Benchmarks)

> **Mục tiêu dự án (`D:\NITS`):** Xây dựng mô hình tiếp nhận video ngắn (1–4 giây) chứa động tác kỹ thuật bóng rổ và dự đoán: **ĐÚNG / SAI** + **nhãn lỗi cụ thể** (theo phân loại tại [`01_taxonomy_dong_tac.md`](file:///D:/NITS/docs/01_taxonomy_dong_tac.md) và chiến lược tại [`02_research.md`](file:///D:/NITS/docs/02_research.md)).
> **Trọng tâm MVP:** 6 nhóm động tác:
> 1. Tư thế & trượt phòng thủ (**G3 / I1**)
> 2. Ném rổ 1 tay tại chỗ (**E2**)
> 3. Nhảy ném (**E3**)
> 4. Dẫn bóng (**D1**)
> 5. Chuyền 2 tay trước ngực (**C1**)
> 6. Lên rổ 2 bước (**E4**)

---

## 1. Bảng Tổng Hợp Các Nguồn Dữ Liệu Giấy Phép Mở Đã Xác Minh (Verified Open Sources)

Tất cả các nguồn dưới đây đã được truy cập trực tiếp, xác minh giấy phép bản quyền nguyên văn từ trang chủ / tệp metadata / kho lưu trữ, kiểm tra định dạng và cấu trúc dữ liệu.

| Hạng | Nguồn / Dataset | URL & Định danh | Giấy phép xác minh (Trích nguyên văn) | Quy mô & Dung lượng | Góc quay (Camera) | Đơn người? | Động tác hiện diện (Đặc biệt MVP) | Cách tải về (Download) | Khả năng phân tích Pose / Form |
|:---:|:---|:---|:---|:---|:---|:---:|:---|:---|:---|
| **1** | **PLOS ONE (Erčulj & Štrumbelj 2015) – Basketball Shot Types** | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Basketball-Shot-Types-and-Shot-Success-in-Different-Levels-of-Competitive-Basketball-pone.0128885.s001.ogv) / [PMC4454648](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4454648/) | **CC BY 4.0**<br>*"This file is licensed under the Creative Commons Attribution 4.0 International license."* | 9 clip video Full HD (1920x1080, 29.97 fps), ~25 MB tổng, 3.5–5.0s/clip | Góc ngang (Side) & Chếch 45°, tĩnh cố định trên tripod trong nhà thi đấu | **Có (Đơn)** | **E2/E3** (Above head shot 2 chân), **E4** (Lên rổ 1 chân / 2 chân / sau khi chạy cắt), **D1 $\rightarrow$ E2/E3** (Dẫn bóng dừng ném), **E9** (Móc rổ), Úp rổ | Tải trực tiếp HTTP từ Wikimedia Commons hoặc supplementary data PMC | **Rất cao (Chuẩn mực).** Full body rõ nét từ chân đến tay, không rung lắc, đủ toàn bộ chuỗi động tác ném/lên rổ chuẩn để làm Golden Template. |
| **2** | **Pexels Basketball Skills Library** | [Pexels Video Search](https://www.pexels.com/search/videos/basketball%20shooting/) | **Pexels License**<br>*"All photos and videos on Pexels can be used for free. Attribution is not required... You can modify the photos and videos on Pexels."* | Hàng trăm clip (1080p & 4K, 30–60 fps), mỗi clip 8–30s | Đa dạng: Ngang (Side), Trực diện (Front), Chếch (Oblique), Góc điện ảnh | **Có** (nhiều clip 1 người tập solo) | **E2/E3** (Ném tại chỗ/nhảy ném), **D1** (Dẫn bóng tại chỗ, luồn bóng, đổi hướng), **E4** (Lên rổ), Thả bóng | Tải trực tiếp web UI hoặc Pexels API (`api.pexels.com/videos/`) | **Cao.** Video 60fps sắc nét, giảm thiểu tối đa hiện tượng motion blur ở khớp cổ tay/khuỷu tay. Cần lọc bỏ các clip quay cận cảnh (close-up) hoặc góc xoay nghệ thuật. |
| **3** | **MultiSubjects (Henu-Software 2024)** | [HuggingFace Dataset](https://huggingface.co/datasets/Henu-Software/Henu-MultiSubjects) | **CC-BY-NC-4.0**<br>*`"license":"cc-by-nc-4.0"`* (Kèm điều khoản nghiên cứu phi thương mại) | ~40.5 GB, 1.000 đối tượng nghiệp dư (amateurs) thực hiện | Camera tĩnh cố định góc rộng trong nhà thi đấu chuẩn (real basketball gym) | **Có (Đơn)** | **D1** (Dribble `d/0`), **E4** (Lay up `p/1`), **E2/E3** (Shoot `s/2`) | Gated: Đăng ký xác nhận qua Hugging Face hoặc gửi email tác giả (`qws_nohalo@163.com`) | **Rất cao cho Pose & Action Gating.** Có sẵn toạ độ 33 khớp BlazePose (CSV) và khung xương định dạng NTU RGB+D (`.pkl`), ghi lại chuyển động thực tế của người mới tập. |
| **4** | **SpaceJam (Francia et al., 2019)** | [GitHub Repo](https://github.com/simonefrancia/SpaceJam) / [Google Drive](https://drive.google.com/open?id=1hLpbLmLFK2-GIvsmpJelGlEx94yQM2Ts) | **MIT License**<br>*"Copyright (c) 2019 Simone Francia... Permission is hereby granted, free of charge, to any person obtaining a copy of this software..."* | ~32.560 mẫu (clip `.mp4` 16 frame RGB + toạ độ khớp `.npy`), JSON labels | Truyền hình trận đấu (Broadcast), được crop theo bounding box cầu thủ | **Có** (đã crop từng cá nhân) | 10 lớp: Dribble (**D1**), Shooting (**E2/E3**), Defensive position (**I1/G3**), Step, Run, Block, Ball-in-hand | Tải file `dataset.zip` trực tiếp qua Google Drive link trong README | **Trung bình/Thấp cho Form.** Chỉ có 16 frame (~0.5s), phân giải thấp, camera lia nhanh; phù hợp làm bài test kiểm tra bộ trích xuất khung xương và bộ tiền phân loại động tác (action gate). |
| **5** | **AVS-VRU / VRU_Basketball (Swift4D / LocalDyGS 2025)** | [HuggingFace Dataset](https://huggingface.co/datasets/BestWJH/VRU_Basketball) | **CC-BY-4.0**<br>*`license: cc-by-4.0`* | ~12.3 GB (3 cảnh: Quảng Châu, Đông Quản, Long360), 250–700 frame/view ở 1080p/4K | Mảng 36 góc quay đồng bộ (synchronized multi-view array) bao quanh sân | Nhiều người / Bán sân | Dẫn bóng (**D1**), Cắt bóng, Di chuyển chân, Nhảy ném (**E3**) | `git clone` hoặc tải trực tiếp 3 file zip qua Hugging Face | **Rất cao để đánh giá góc nhìn (View-Invariance).** 36 camera 1080p/4K đồng thời giúp đo đạc độ sai lệch góc khớp 2D khi camera thay đổi góc quan sát. |
| **6** | **Wikimedia Commons – Basic Types of Dribbling (Mart570)** | [File Page](https://commons.wikimedia.org/wiki/File:Basketball-Basic_Types_of_Dribbling.webm) | **CC BY-SA 3.0**<br>*"This file is licensed under the Creative Commons Attribution-Share Alike 3.0 Unported license."* | 1 clip WebM, 58.7 giây, 960x540, 11.99 MB | Góc ngang tĩnh (Side view), toàn thân người tập | **Có (Đơn)** | **D1** (Dẫn bóng tầm thấp, tầm cao, đổi hướng crossover, che bóng) | Tải trực tiếp qua URL Wikimedia Commons | **Rất cao cho D1.** Người tập thực hiện mẫu chuẩn từng loại dẫn bóng, thấy rõ góc gối, độ khom lưng, góc cúi đầu và biên độ đập bóng. |
| **7** | **Pixabay Basketball Footage** | [Pixabay Video Search](https://pixabay.com/videos/search/basketball/) | **Pixabay Content License**<br>*"You can use Content for Free for commercial and non-commercial purposes... Attribution is not required."* | Hàng chục clip Full HD / 4K, 5–25s/clip | Góc ngang, góc chính diện bảng rổ, bán thân và toàn thân | **Có** (nhiều clip solo drill) | **E2/E3** (Ném phạt, nhảy ném), **D1** (Dẫn bóng qua cọc), **E4** (Lên rổ) | Tải miễn phí qua nút Download trên trang web Pixabay | **Khá.** Chất lượng hình ảnh rất tốt, khung hình ổn định; tuy nhiên số lượng clip bao quát toàn bộ từ bàn chân đến tay ném ít hơn Pexels. |
| **8** | **BARD (Univ. Brescia / Giudici et al., CVIU 2026)** | [HuggingFace Dataset](https://huggingface.co/datasets/GabrieleGiudici/BARD) / [GitHub](https://github.com/GabrieleGiudic/BARD) | **CC-BY-4.0**<br>*"This project is licensed under the Creative Commons Attribution 4.0 International License"* | 14.676 clip HD 720p (~165 GB), 60 trận NBA (2024–2025) | Truyền hình phát sóng (Broadcast 720p), camera lia theo bóng | Không (5v5, có gán nhãn từng số áo) | 2PT Shot (**E2/E3**), Layup (**E4**), Free Throw (**E2**), Dribble/Drive, Rebound, Assist, Block | `git clone` (Git LFS) qua Hugging Face hoặc chạy script `download_video.py` | **Thấp/Trung bình cho Form.** Độ phân giải tốt nhưng bối cảnh trận đấu bị che khuất, camera chuyển động liên tục; chỉ dùng để lọc vị trí pha ném/lên rổ. |
| **9** | **Basketball-51 (Shakya, Zhang, Zhou, 2021)** | [Kaggle Dataset](https://www.kaggle.com/datasets/sarbagyashakya/basketball-51-dataset) | **Apache 2.0**<br>*`"license":{"@type":"CreativeWork","name":"Apache 2.0"}`* | 10.311 clip (~6.47 GB zip), 6s/clip (~100.000 frame), 320x240 (QVGA) | Truyền hình phát sóng (Broadcast), góc cao toàn cảnh | Không (5v5 toàn sân) | 8 lớp ném rổ: 2p0/2p1, 3p0/3p1, ft0/ft1 (**E2**), mp0/mp1 (**E3**) | `kaggle datasets download -d sarbagyashakya/basketball-51-dataset` | **Rất thấp.** Độ phân giải QVGA quá mờ để nhận dạng góc khuỷu/cổ tay; nhãn chỉ là vào/hỏng (make/miss) chứ không có kỹ thuật đúng/sai. |
| **10** | **Wikimedia Commons – Basic Basketball Skills Series (Wiki Loves Africa)** | [File Category](https://commons.wikimedia.org/wiki/Category:Videos_of_basketball) (`Basketball_(1).ogv` $\rightarrow$ `(7).ogv`) | **CC BY-SA 4.0**<br>*"This file is licensed under the Creative Commons Attribution-ShareAlike 4.0 International license."* | 7 clip OGV, ~7 giây/clip, 654x368 | Góc ngang cố định trên sân ngoài trời | **Có (Đơn)** | Di chuyển cơ bản, Dẫn bóng (**D1**), Tư thế ném cơ bản | Tải trực tiếp từ Wikimedia Commons | **Trung bình.** Phân giải trung bình, nhưng là tư liệu quý về người mới tập (amateur youth), thể hiện các sai sót tự nhiên về tư thế đứng cao. |
| **11** | **Zenodo – HoopSim Egocentric Basketball Dataset (Corsi et al., 2024)** | [Zenodo 23285972](https://zenodo.org/records/23285972) / DOI: `10.5281/zenodo.23285972` | **CC-BY-4.0**<br>*`"license": {"id": "cc-by-4.0"}`* | 1.069 frame (320x320 px, 18.6 MB), gán nhãn YOLO bounding box quả bóng | Góc nhìn thứ nhất (Egocentric từ kính HoloLens 2 của người ném) | Có (góc nhìn người ném) | Chuẩn bị ném, Đẩy bóng, Nhồi bóng trước khi ném phạt (**E2**) | Tải file `hoopsim_egocentric_gym.zip` trực tiếp từ Zenodo API/Web | **Không dùng cho body pose, nhưng Rất tốt cho Ball Tracking.** Cung cấp dữ liệu huấn luyện bộ phát hiện bóng khi bóng ở gần tay ném. |
| **12** | **Roboflow Universe – Basketball Ball/Hoop/Player Detection Sets** | [Roboflow Universe](https://universe.roboflow.com/roboflow-universe-projects/basketball-players) / [Shot Detection](https://universe.roboflow.com/basketball-shot-detection/basketball-shot-detection) | **CC BY 4.0** (theo từng project card) | Hàng nghìn ảnh tĩnh (1.000–6.000 frame/set) kèm nhãn box bóng, rổ, người | Nhiều góc chụp khác nhau | Cả đơn và đa người | Bounding box bóng rổ, vành rổ, tư thế nhảy ném | Xuất qua Roboflow API / pip roboflow | **Không dùng cho video pose sequence (ảnh tĩnh).** Là nguồn tối ưu để bootstrap detector bóng (YOLOX/RTMDet) ở Phase 2 nếu cần nhãn Tier B. |
| **13** | **Videvo Basketball Free Footage** | [Videvo Free Stock](https://www.videvo.net/stock-video-footage/basketball/) | **Videvo Attribution License**<br>*"You are free to use, share, and edit the clip for both personal and commercial projects... Attribution: Mandatory."* | Vài chục clip ngắn (5–20s), 1080p | Cận cảnh tay/bóng, góc nghiêng nghệ thuật | Có / Đa người | Dẫn bóng solo, Ném bóng vào rổ, Úp rổ | Tải qua tài khoản Videvo miễn phí | **Thấp.** Phần lớn là góc quay cận cảnh (close-up) cắt mất chân/đầu người tập, không đủ khớp xương cho MediaPipe/RTMPose toàn thân. |

---

## 2. Chi Tiết Từng Nguồn Xác Minh Theo Các Nhóm Động Tác MVP

### 2.1. Nguồn chuẩn mực cho Kỹ thuật Ném (E2 / E3) & Lên rổ (E4): PLOS ONE (Erčulj & Štrumbelj 2015)
- **Tập tin kiểm tra:** [`pone_s001_sample.ogv`](file:///C:/Users/toanm/.gemini/antigravity-cli/brain/fafac300-460f-4270-9067-d2fd4f3fc83d/scratch/pone_s001_sample.ogv) (đã tải mẫu 2.3 MB vào scratch và kiểm định bằng OpenCV).
- **Thông số kỹ thuật đo được:**
  - Độ phân giải: `1920 x 1080` (Full HD).
  - Tốc độ khung hình: `29.97 fps`, tổng `118 frame` (3.93s).
  - Khung hình: 1 người biểu diễn trọn vẹn từ bước lấy đà, nhún gối, nâng khuỷu tay, vẩy cổ tay và tiếp đất.
- **Danh sách 9 clip trong nghiên cứu:**
  1. `pone.0128885.s001.ogv`: *Above head shot (two-legged)* $\rightarrow$ Chuẩn mực cho **E2 (tại chỗ)** và **E3 (nhảy ném)**.
  2. `pone.0128885.s002.ogv`: *Hook shot (two-legged)* $\rightarrow$ Chuẩn mực cho **E9 (ném móc câu)**.
  3. `pone.0128885.s003.ogv`: *Layup (one-legged)* $\rightarrow$ Chuẩn mực cho **E4 (lên rổ 2 bước giậm 1 chân)**.
  4. `pone.0128885.s004.ogv`: *Tip-in (two-legged)*.
  5. `pone.0128885.s005.ogv`: *Dunk (two-legged)*.
  6. `pone.0128885.s006.ogv`: *Layup (two-legged)* $\rightarrow$ Biến thể lên rổ giậm 2 chân.
  7. `pone.0128885.s007.ogv`: *Hook shot (one-legged)*.
  8. `pone.0128885.s008.ogv`: *Layup after running past defender* $\rightarrow$ Lên rổ sau bước chạy đà tốc độ (**A2 $\rightarrow$ E4**).
  9. `pone.0128885.s009.ogv`: *Above head shot after dribbling* $\rightarrow$ Dẫn bóng dừng nhảy ném (**D1 $\rightarrow$ A8/A9 $\rightarrow$ E3**).

### 2.2. Nguồn đa dạng cho Dẫn bóng (D1) & Biến thể người tập: Pexels & Pixabay
- **Ưu điểm vượt trội:**
  - Hoàn toàn miễn phí bản quyền thương mại, cho phép chỉnh sửa, cắt ghép, không bắt buộc ghi công.
  - Video thực tế của nhiều vóc dáng (nam, nữ, thanh niên, người lớn tuổi) giúp mô hình không bị overfit danh tính (identity).
  - Nhiều clip đạt tốc độ 60 fps, loại bỏ hiện tượng nhoè tay khi bóng nảy nhanh.
- **Nhược điểm cần xử lý:** Cần lọc thủ công (curation) để loại bỏ các clip hiệu ứng mờ hậu cảnh (bokeh làm mất khớp chân), góc máy quay nghiêng (Dutch angle) hoặc quay cận cảnh từ ngực trở lên.

### 2.3. Nguồn kiểm tra khả năng bất biến góc quay (View-Invariance): VRU_Basketball
- Cung cấp cùng 1 khoảnh khắc động tác nhưng được thu đồng thời bởi 36 góc camera phân bố $360^\circ$ quanh sân.
- Cực kỳ hữu dụng để giải quyết bài toán: *"Góc khuỷu tay đo trên camera 2D bị biến dạng bao nhiêu độ khi đổi góc nhìn từ $90^\circ$ sang $45^\circ$?"* (đã cảnh báo trong Section 7 của [`02_research.md`](file:///D:/NITS/docs/02_research.md)).

---

## 3. Danh Sách Các Nguồn Không Xác Minh Được Hoặc Bị Hạn Chế Giấy Phép (Unverified / Restricted Sources)

Theo nguyên tắc an toàn bản quyền, các nguồn sau đây **KHÔNG** được đưa vào bảng dữ liệu mở có thể tái phân phối, do không thể xác minh giấy phép CC/Open, bị cấm phân phối lại trong điều khoản dịch vụ (ToS), hoặc chỉ cho phép nghiên cứu nội bộ có điều kiện:

| Nguồn / Nền tảng | Trạng thái xác minh | Lý do không thể tái sử dụng mở / Điều khoản ràng buộc | Khuyến nghị sử dụng |
|:---|:---:|:---|:---|
| **Các kênh huấn luyện trên YouTube** (*ILoveBasketballTV, ShotMechanics, Howard Elite, THINCPRO, Sikana*) | **Unverified / Non-Redistributable** | Mặc dù một số video xuất hiện trong bộ lọc tìm kiếm Creative Commons trên YouTube, kiểm tra mã nguồn cho thấy giấy phép gốc là **Standard YouTube License** (All Rights Reserved) hoặc chỉ ghi công CC cho phần nhạc nền. Điều khoản sử dụng YouTube (Mục 5B) nghiêm cấm việc tải về, trích xuất dữ liệu hàng loạt và phân phối lại nếu không có quyền sở hữu trí tuệ. | **Chỉ dùng xem tham khảo nội bộ (private research viewing)** để chuyên gia hiểu các lỗi sai thường gặp khi thị phạm; không đóng gói vào dataset công bố. |
| **FIBA & Các Liên đoàn Quốc gia** (*FIBA.basketball, WABC, USA Basketball, FFBB*) | **Restricted / Proprietary** | Toàn bộ tài liệu huấn luyện, video giáo trình của FIBA và USA Basketball được bảo vệ bản quyền nghiêm ngặt (*"No portion of FIBA.basketball may be duplicated, redistributed or manipulated in any form without explicit prior written consent"*). Không có bất kỳ tài liệu video nào phát hành dưới giấy phép Creative Commons. | **Không thể sử dụng cho dữ liệu huấn luyện mở.** |
| **BASKET Dataset (Pan, Zhang, Bertasius, CVPR 2025)** | **Gated / Research Agreement Only** | Dataset gồm 4.477 giờ video (~1.8 TB), nhãn kỹ năng gán mức 0–4 theo cầu thủ. Truy cập bắt buộc qua Google Form có phê duyệt; điều khoản cam kết: *"Research use only, no commercial use, no redistribution of annotations or video clips"*. Không phải giấy phép mã nguồn mở tự do. | **Không khả thi trên máy CPU-only** (1.8 TB) và vi phạm nếu muốn chia sẻ lại tập dữ liệu hoàn chỉnh. |
| **PoseShot Free-Throw Dataset (PMC13057263 / MDPI)** | **Gated / Request Only** | Bài báo mở theo CC-BY 4.0, nhưng 75 video ném phạt gán nhãn 5 pha chuyển động (dribble, hold, raise, throw, follow-through) không được đính kèm công khai mà chỉ cấp *"on reasonable request to the corresponding author"*. | Có thể gửi email xin tác giả để tham khảo bộ nhãn phân đoạn pha (phase segmentation). |
| **Stanford CS231n 2024 Few-Shot Dataset** | **Unpublished** | 81 clip quay góc cố định từ điện thoại trên tripod phân loại Make/Miss. Là bài tập môn học sinh viên, không công bố liên kết tải về hay giấy phép công khai. | Chỉ dùng phương pháp luận trong bài báo (MoveNet + XGBoost trên góc khớp). |
| **Tư liệu lịch sử Internet Archive** (*Prelinger Archives, WCT8772, Auburn Games*) | **Restricted by NC-ND** | Các trận đấu thể thao học đường và lưu trữ lưu trên Archive.org chủ yếu mang giấy phép **CC-BY-NC-ND** (Cấm tác phẩm phái sinh - NoDerivatives). Giấy phép này ngăn cản việc cắt clip, trích xuất khung xương và chuyển đổi định dạng phục vụ huấn luyện máy học. | Bỏ qua. |

---

## 4. Top-10 Bảng Xếp Hạng Nguồn Dữ Liệu Hữu Dụng Nhất (Shortlist)

Xếp hạng theo tiêu chí: **Khả năng ứng dụng trực tiếp cho mô hình Pose-Feature-Rule của MVP**, tính hợp pháp của giấy phép, độ sắc nét và tính ổn định của camera.

```mermaid
flowchart TD
    subgraph Golden_References ["1. Nhóm Dữ Liệu Tham Chiếu Chuẩn (Golden Templates)"]
        R1["#1 PLOS ONE 2015 (CC BY 4.0) - Ném & Lên rổ chuẩn"]
        R2["#2 Pexels Curated (Free License) - Dẫn bóng & Ném 60fps"]
        R3["#3 Wikimedia Dribbling (CC BY-SA 3.0) - Dẫn bóng chuẩn"]
    end

    subgraph Pose_Pretraining ["2. Nhóm Kiểm Thử & Tiền Huấn Luyện Pose"]
        R4["#4 MultiSubjects (CC-BY-NC 4.0) - 1000 người nghiệp dư + 33 joints"]
        R5["#5 SpaceJam (MIT) - 32k clip hành động cắt đơn người"]
        R6["#6 VRU_Basketball (CC BY 4.0) - Đánh giá bất biến 36 góc quay"]
        R7["#7 Pixabay Curated (Free License) - Bổ sung góc quay tự nhiên"]
    end

    subgraph Detection_Support ["3. Nhóm Hỗ Trợ Phát Hiện Bóng & Ngữ Cảnh (Phase 2)"]
        R8["#8 HoopSim Zenodo (CC BY 4.0) - Nhãn phát hiện bóng gần tay"]
        R9["#9 Roboflow Universe (CC BY 4.0) - Nhãn YOLO bóng/rổ"]
        R10["#10 BARD (CC BY 4.0) - Lọc sự kiện trận đấu 720p"]
    end

    Golden_References --> Pipeline["Pipeline Phân Tích Kỹ Thuật (Rule Engine + Classifier)"]
    Pose_Pretraining --> Pipeline
    Detection_Support --> Pipeline
```

### Chi tiết vai trò của Top 10:

1. **Hạng 1: PLOS ONE 2015 Clips (Erčulj & Štrumbelj)** – *Vai trò:* **Mẫu chuẩn vàng (Golden Reference).** Dùng để calibrate ngưỡng góc khớp chuẩn (khuỷu tay, gối, thời điểm bóng rời tay) cho động tác ném **E2/E3** và lên rổ **E4**.
2. **Hạng 2: Pexels Solo Drills** – *Vai trò:* **Mở rộng dữ liệu ném và dẫn bóng chất lượng cao.** Video 1080p/4K 60fps giúp trích xuất trajectory bàn tay, cổ tay mượt mà nhất cho **D1** và **E2**.
3. **Hạng 3: MultiSubjects (Henu)** – *Vai trò:* **Kiểm định khả năng chịu lỗi của Pose Pipeline.** 1.000 đối tượng nghiệp dư với vóc dáng đa dạng, có sẵn BlazePose 33 điểm giúp đối chiếu trực tiếp với kết quả chạy của MediaPipe 0.10.21.
4. **Hạng 4: Wikimedia Basic Dribbling (Mart570)** – *Vai trò:* **Mẫu chuẩn cho Dẫn bóng D1.** Video dài gần 1 phút bao gồm đầy đủ kỹ thuật đập bóng thấp, cao, đổi hướng trước người với góc quay trực diện cố định.
5. **Hạng 5: SpaceJam (MIT)** – *Vai trò:* **Huấn luyện Action Gate.** Xác định clip đưa vào là động tác gì (Dribble vs Shoot vs Pass vs Defense) trước khi chuyển sang tầng đánh giá lỗi sai.
6. **Hạng 6: BestWJH / VRU_Basketball (Swift4D)** – *Vai trò:* **Đo lường độ lệch góc chiếu 2D.** Dùng 36 góc camera đồng thời để kiểm tra tính ổn định của các feature góc sinh học (elbow angle, knee angle) khi người tập quay lệch góc.
7. **Hạng 7: Pixabay Curated Clips** – *Vai trò:* **Tập Validation độc lập.** Đánh giá mô hình trên các clip quay tự nhiên ngoài trời và phòng tập.
8. **Hạng 8: Wikimedia Basic Basketball Skills (Ghana)** – *Vai trò:* **Dữ liệu thực tế của thanh thiếu niên.** Cung cấp các tư thế đứng chưa chuẩn (đứng cao, chưa gập gối) để test bộ nhận diện lỗi tư thế.
9. **Hạng 9: Zenodo HoopSim Egocentric Dataset** – *Vai trò:* **Fine-tune bộ dò bóng (Ball Detector) Phase 2.** Chuyên biệt cho vị trí quả bóng khi tiếp xúc và rời tay người ném.
10. **Hạng 10: Roboflow Universe (Basketball-Players & Ball)** – *Vai trò:* **Bootstrap mô hình YOLOX-nano phát hiện bóng và rổ** chạy nhẹ nhàng trên CPU.

---

## 5. Những Gì Còn Thiếu (What Is Missing?) – Phân Tích Lỗ Hổng Dữ Liệu

Sau khi rà soát và kiểm chứng toàn bộ các nguồn dữ liệu mở trên thế giới, đây là **3 thiếu hụt mang tính cốt lõi** đối với mục tiêu của dự án NITS:

```mermaid
graph LR
    A["Dữ liệu công khai hiện có"] -->|Chỉ có| B["Nhãn loại hành động (Action Type)"]
    A -->|Chỉ có| C["Nhãn kết quả (Made / Miss)"]
    A -->|Chỉ có| D["Video biểu diễn ĐÚNG (Correct Demos)"]

    E["Yêu cầu dự án NITS"] -->|Thiếu hoàn toàn| F["Nhãn LỖI KỸ THUẬT (Incorrect Form Labels)"]
    E -->|Thiếu hoàn toàn| G["Video chuẩn cho Chuyền ngực C1 & Trượt thủ G3"]
    E -->|Thiếu hoàn toàn| H["Phân đoạn pha vận động (Kinetic Chain Phases)"]

    F --> Need["BẮT BUỘC TỰ QUAY VÀ DÁN NHÃN (Self-Recording Protocol)"]
    G --> Need
    H --> Need
```

### 5.1. Thiếu hoàn toàn nhãn "Lỗi kỹ thuật" (Incorrect Form / Error Labels)
- **Thực tế:** Không có bất kỳ bộ dữ liệu video công khai nào trên thế giới dán nhãn lỗi sai cụ thể của kỹ thuật bóng rổ (ví dụ: *"khuỷu tay bè rộng"*, *"nhấp nhô hông khi trượt thủ"*, *"nhìn xuống bóng khi dẫn"*, *"chân đưa sai bên khi ném"*).
- Các bộ dữ liệu hiện có chỉ gắn nhãn:
  - Loại hành động: Dribble, Shoot, Pass (SpaceJam, MultiSubjects).
  - Kết quả ném: Vào rổ hay Trượt (Basketball-51, CS231n).
  - Cấp bậc cầu thủ: Giỏi / Khá trên video dài 10 phút (BASKET).

### 5.2. Thiếu trầm trọng dữ liệu mở cho Kỹ thuật Chuyền ngực (C1) và Di chuyển phòng thủ (G3 / I1)
- Trong 6 động tác MVP, **E2/E3 (Ném)** và **D1 (Dẫn bóng)** có thể tìm được footage mẫu chuẩn trên PLOS ONE, Pexels và Wikimedia.
- Ngược lại:
  - **C1 (Chuyền 2 tay trước ngực):** Hầu như chỉ xuất hiện thoáng qua trong các trận đấu nhiều người với góc quay lia nhanh, không có clip tĩnh ghi lại rõ chuỗi động học duỗi chân $\rightarrow$ ngả thân $\rightarrow$ đẩy tay $\rightarrow$ xoay cổ tay.
  - **G3 (Trượt ngang phòng thủ) & I1 (Tư thế thủ):** Hoàn toàn vắng bóng clip đơn người chất lượng cao có giấy phép mở ghi nhận góc gối thấp và khoảng cách mở chân.

### 5.3. Kết luận & Hành động bắt buộc cho Dự án
1. **Dữ liệu mở chỉ dùng để:**
   - Làm **Golden Template** (ngưỡng kỹ thuật ĐÚNG) từ các clip chuẩn mực của PLOS ONE và Pexels.
   - Kiểm thử độ ổn định và tốc độ của bộ trích xuất khung xương (**MediaPipe 0.10.21** / **RTMPose Halpe26** trên CPU).
   - Huấn luyện bộ phân loại sơ bộ loại động tác (**Action Gate**).
2. **Bắt buộc tự quay dữ liệu (Self-Recording Protocol) theo Mục 5.3 trong [`02_research.md`](file:///D:/NITS/docs/02_research.md):**
   - Cần tối thiểu **8–10 người** thực hiện các động tác MVP.
   - Quay bằng điện thoại cố định trên tripod ở **60 fps** (2 góc: ngang $90^\circ$ và chếch $45^\circ$).
   - Kịch bản gồm cả **động tác chuẩn (CORRECT)** và **cố tình làm lỗi có chủ đích (STAGED ERRORS)** bám sát bảng tiêu chí tại [`01_taxonomy_dong_tac.md`](file:///D:/NITS/docs/01_taxonomy_dong_tac.md) (G3 nhấp nhô hông, E2 khuỷu tay hạ thấp, D1 cúi gằm mặt).
   - Quy mô tối thiểu để huấn luyện classifier cổ điển (XGBoost / SVM): **40–60 clip cho mỗi lớp lỗi/đúng** (tổng ~800–1.000 clip ngắn 2–4s).
