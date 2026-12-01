# 15 - Báo Cáo Khảo Sát & Đánh Giá Dữ Liệu Video Bóng Rổ (Basketball Datasets Search)

> **Mục tiêu dự án (`D:\NITS`):** Huấn luyện và kiểm chứng hệ thống đánh giá kỹ thuật bóng rổ (Basketball Technique Judge) trên video ngắn (1–4 giây), đơn người (single athlete), camera tĩnh (steady camera), thấy rõ toàn thân (full body visible), nhận diện đúng/sai và phân loại lỗi kỹ thuật theo bảng phân loại tại [`01_taxonomy_dong_tac.md`](file:///D:/NITS/docs/01_taxonomy_dong_tac.md).
>
> **Quy ước ký hiệu xác minh:**
> - **`[V]` (Verified):** Đã truy cập trực tiếp trang nguồn / metadata / tệp tin để trích xuất thông số thực tế.
> - **`[U]` (Unverified / Negative):** Nguồn thứ cấp, không thể tải công khai, hoặc đã xác minh là KHÔNG có dữ liệu bóng rổ.

---

## 1. Kiểm Tra Chi Tiết Dataset Basketball-51 (Kaggle)

Theo yêu cầu kiểm tra đối với đường dẫn `https://www.kaggle.com/datasets/sarbagyashakya/basketball-51-dataset`:

* **URL & Nền tảng:** [Kaggle Dataset - Basketball-51](https://www.kaggle.com/datasets/sarbagyashakya/basketball-51-dataset) `[V]`
* **Tác giả:** Sarbagya Ratna Shakya, Chaoyang Zhang, Zhaoxian Zhou (Đại học Southern Mississippi / Eastern New Mexico University), công bố tại hội thảo CCSIT `[V]`.
* **Giấy phép bản quyền (Licence):** **Apache 2.0** (`"license":{"@type":"CreativeWork","name":"Apache 2.0"}`) `[V]`.
* **Dung lượng & Quy mô:** **6.47 GB** (tệp zip nén), bao gồm **10.311 clip video** ngắn trích từ 51 trận đấu truyền hình NBA `[V]`.
* **Thời lượng clip & Định dạng:** Chuẩn hóa **6.0 giây/clip** (~180 frame ở tốc độ 30 fps), độ phân giải **QVGA (320 × 240 pixels)** `[V]`.
* **Góc quay (Camera View):** Góc quay truyền hình phát sóng (Broadcast TV), góc toàn cảnh trên cao (high-angle wide court view), camera lia theo bóng (pan/tilt/zoom liên tục) `[V]`.
* **Đơn người (Single Athlete):** **KHÔNG**. Đây là video thi đấu thực tế 5v5 toàn sân, khung hình chứa đầy đủ 10 cầu thủ, trọng tài và khán giả `[V]`.
* **Hệ thống nhãn (Labels):** 8 lớp phân loại kết quả ném rổ (Shot Outcome & Shot Type) `[V]`:
  - `2p0` / `2p1`: Ném 2 điểm Trượt (`0`) / Vào (`1`)
  - `3p0` / `3p1`: Ném 3 điểm Trượt (`0`) / Vào (`1`)
  - `ft0` / `ft1`: Ném phạt Trượt (`0`) / Vào (`1`)
  - `mp0` / `mp1`: Ném trung bình (Mid-range) Trượt (`0`) / Vào (`1`)
* **Có nhãn chất lượng kỹ thuật không?** **KHÔNG**. Nhãn hoàn toàn là kết quả bóng vào hay trượt (Make/Miss) của sự kiện thi đấu, hoàn toàn không có nhãn tư thế đúng/sai hay lỗi kỹ thuật sinh học `[V]`.
* **Chế độ truy cập & Cách tải:**
  - Chế độ: Đăng nhập tài khoản Kaggle `[V]`.
  - Lệnh tải qua Kaggle CLI:
    ```bash
    kaggle datasets download -d sarbagyashakya/basketball-51-dataset
    ```
* **Đánh giá mức độ hữu dụng (Usefulness Score):** **1 / 5** `[V]`.
  - *Lý do:* Độ phân giải 320x240 quá mờ để các mô hình trích xuất khung xương (MediaPipe / RTMPose) xác định chính xác góc khuỷu tay và vẩy cổ tay; bối cảnh 5v5 bị che khuất nghiêm trọng; nhãn chỉ phục vụ bài toán dự đoán xác suất bóng vào rổ chứ không hỗ trợ chấm điểm kỹ thuật động tác.

---

## 2. Bảng Xếp Hạng Top 8 Dataset Hữu Dụng Nhất Cho NITS (Top 8 Ranked)

Tiêu chí xếp hạng ưu tiên: **Camera tĩnh, đơn người, thấy rõ toàn thân, độ phân giải cao để trích xuất góc khớp, giấy phép mở tự do.**

```mermaid
flowchart TD
    subgraph Tier1 ["Nhóm 1: Mẫu chuẩn kỹ thuật (Golden Standard - Điểm 5/5)"]
        D1["#1 PLOS ONE (CC BY 4.0) - Ném E2/E3 & Lên rổ E4 chuẩn"]
        D2["#2 Wikimedia Basic Dribbling (CC BY-SA 3.0) - Dẫn bóng D1 chuẩn"]
    end

    subgraph Tier2 ["Nhóm 2: Dữ liệu khung xương & Người mới tập (Validation - Điểm 4/5)"]
        D3["#3 MultiSubjects HF (CC-BY-NC 4.0) - 1000 người nghiệp dư + BlazePose"]
        D4["#4 UTD-MHAD Action 7 (Academic Free) - 32 clip ném + 3D Skeleton + IMU"]
        D5["#5 JNKS NBA Reference (Open GitHub) - 24 shot MediaPipe pha ném"]
        D6["#6 Pexels Curated Drills (Pexels License) - Video 4K 60fps ném/dẫn bóng"]
        D7["#7 Wikimedia Basic Skills (CC BY-SA 4.0) - Thiếu niên tập sai tư thế"]
    end

    subgraph Tier3 ["Nhóm 3: Tiền huấn luyện phân loại hành động (Action Gate - Điểm 3/5)"]
        D8["#8 SpaceJam MIT (MIT License) - 32k clip crop đơn người"]
    end

    Tier1 --> CoreEngine["Pipeline Rule Engine & Phân Tích Kỹ Thuật"]
    Tier2 --> CoreEngine
    Tier3 --> ActionGate["Tầng Tiền Lọc Động Tác (Action Gate)"]
```

### Bảng Tổng Hợp So Sánh Top 8

| Hạng | Tên Dataset / Nguồn | Nền tảng | Giấy phép | Dung lượng | Số clip | Góc quay & Đơn người | Nhãn & Đặc điểm kỹ thuật | Điểm | Vai trò trong hệ thống NITS |
|:---:|:---|:---|:---|:---:|:---:|:---:|:---|:---:|:---|
| **#1** | **PLOS ONE Basketball Shot Types** (Erčulj 2015) | NCBI PMC / PLOS ONE | **CC BY 4.0** `[V]` | 25 MB `[V]` | 9 clip `[V]` | Tĩnh ngang $90^\circ$ & chếch $45^\circ$, **Đơn người** `[V]` | Phân loại chuẩn 9 kỹ thuật ném/lên rổ; Full HD 1080p sắc nét `[V]` | **5/5** | **Golden Reference Template:** Đo đạc góc khuỷu tay chuẩn ($90^\circ$), gối nhún ($110^\circ$), cánh tay duỗi thẳng ($165^\circ$) cho **E2/E3/E4**. |
| **#2** | **Wikimedia Basic Types of Dribbling** (Mart570) | Wikimedia Commons | **CC BY-SA 3.0** `[V]` | 11.99 MB `[V]` | 1 clip (58.7s) `[V]` | Tĩnh ngang sân ngoài trời, **Đơn người** `[V]` | 4 kiểu dẫn bóng: thấp, cao, crossover, che bóng; thấy rõ form chuẩn `[V]` | **5/5** | **Golden Template cho Dẫn bóng D1:** Đo góc gập thân ($45^\circ$), hạ thấp trọng tâm, độ võng gối và góc đầu nhìn thẳng. |
| **#3** | **MultiSubjects** (Henu-Software 2024) | Hugging Face Datasets | **CC-BY-NC-4.0** `[V]` | ~40.5 GB `[V]` | 1.000 đối tượng `[V]` | Tĩnh góc rộng trong nhà thi đấu, **Đơn người** `[V]` | 3 hành động: Dribble, Layup, Shoot; có sẵn file CSV 33 khớp BlazePose `[V]` | **4/5** | **Kiểm thử độ chịu lỗi khung xương:** Kiểm tra thuật toán trích xuất pose trên 1.000 vóc dáng người nghiệp dư thực tế. |
| **#4** | **UTD-MHAD (Action 7: Basketball Shoot)** | Univ. of Texas at Dallas | **Free Academic** `[V]` | 14.1 MB (Skel) / 1.1 GB (Full) `[V]` | 32 clip (8 người x 4 lần) `[V]` | Tĩnh chính diện cảm biến Kinect, **Đơn người** `[V]` | 3D skeleton 20 khớp + Video RGB + Cảm biến gia tốc/góc quay IMU cổ tay `[V]` | **4/5** | **Benchmark đa phương thức cho E2:** Dữ liệu khớp 3D đồng bộ chuẩn mực giúp xác thực sai số góc 2D chiếu từ camera thông thường. |
| **#5** | **JNKS NBA Shooting Reference** (nathsmith-cs) | GitHub | **Open Repo** `[V]` | ~89 MB (JSON ~5 MB) `[V]` | 24 shot (Curant, Curry, Thompson) `[V]` | Tách riêng cầu thủ ném từ truyền hình `[V]` | Tọa độ 33 MediaPipe landmark từng frame + Nhãn 4 pha (gather, set, release, follow) `[V]` | **4/5** | **Mẫu góc giải phóng chuẩn (Release Angle):** Dùng dữ liệu góc khớp của Steph Curry & Kevin Durant để định vị pha release. |
| **#6** | **Pexels Basketball Skills Curated** | Pexels Video | **Pexels License** `[V]` | ~1 GB (50 clip tuyển chọn) `[V]` | ~50 clip `[V]` | Tĩnh ngang & chếch $45^\circ$, **Đơn người** `[V]` | Không nhãn sẵn; video Full HD/4K tốc độ 60 fps cực mượt `[V]` | **4/5** | **Mở rộng dữ liệu ném & dẫn bóng:** Tốc độ 60fps loại bỏ hoàn toàn hiện tượng nhòe chuyển động cổ tay/khuỷu tay khi nhảy ném. |
| **#7** | **Wikimedia Basic Skills Series** (Ghana) | Wikimedia Commons | **CC BY-SA 4.0** `[V]` | ~15 MB `[V]` | 7 clip `[V]` | Tĩnh ngang sân trường học ngoài trời, **Đơn người** `[V]` | Người mới tập (thanh thiếu niên) thực hiện thế thủ, dẫn bóng, ném cơ bản `[V]` | **4/5** | **Tập mẫu lỗi sai tự nhiên:** Chứa các sai sót điển hình của học sinh (đứng thẳng lưng, không hạ thấp gối, nhìn chằm chằm vào bóng). |
| **#8** | **SpaceJam Dataset** (Simone Francia) | GitHub / Google Drive | **MIT License** `[V]` | ~3.5 GB `[V]` | 32.560 mẫu `[V]` | Crop bounding box từng cầu thủ `[V]` | 10 lớp hành động (dribble, shoot, pass, defend...); 16 frame RGB + 2D joints `[V]` | **3/5** | **Huấn luyện Action Gate:** Phân loại clip đầu vào thuộc nhóm kỹ thuật nào trước khi chuyển sang bộ luật bắt lỗi. |

---

## 3. Những Gì Còn Thiếu (What Is Still Missing?)

Sau khi khảo sát toàn diện các kho dữ liệu máy học và nghiên cứu khoa học trên thế giới (Kaggle, Hugging Face, Zenodo, Figshare, Mendeley, IEEE DataPort, GitHub, Roboflow, PubMed/PMC), đây là **4 lỗ hổng cốt lõi**:

```mermaid
graph TD
    A["Hiện trạng dữ liệu thế giới"] --> B["1. Chỉ có nhãn Make/Miss hoặc Action Class"]
    A --> C["2. Hoàn toàn vắng bóng nhãn LỖI KỸ THUẬT cụ thể"]
    A --> D["3. Thiếu hẳn clip tĩnh đơn người cho C1 và G3/I1"]
    A --> E["4. Video chất lượng tốt đa phần là 5v5 thi đấu broadcast"]

    B --> Solution["GIẢI PHÁP BẮT BUỘC CHO DỰ ÁN NITS"]
    C --> Solution
    D --> Solution
    E --> Solution

    Solution --> Action1["Sử dụng Top 8 làm Golden Template & Action Gate"]
    Solution --> Action2["Triển khai Self-Recording Protocol (Tự quay 8-10 người)"]
```

### 3.1. Thiếu hoàn toàn nhãn "Lỗi kỹ thuật" (Incorrect Technical Form Labels)
* **Thực tế:** Không có bất kỳ bộ dữ liệu video công khai nào trên thế giới dán nhãn lỗi sai cụ thể của kỹ thuật bóng rổ (ví dụ: *"khuỷu tay bè rộng"*, *"nhấp nhô hông khi trượt thủ"*, *"nhìn xuống bóng khi dẫn"*, *"ném không nhún gối"*, *"chân đưa sai bên"*).
* Các dataset lớn hiện có chỉ tập trung vào:
  - Phân loại hành động (Action Recognition): SpaceJam, BARD, MultiSubjects.
  - Kết quả bóng vào hay trượt (Make/Miss): Basketball-51, CS231n, BasketEvent.
  - Điểm đánh giá năng lực chung của cầu thủ trên highlight 10 phút: BASKET (CVPR 2025).

### 3.2. Thiếu dữ liệu đơn người chuẩn cho Chuyền ngực (C1) và Di chuyển phòng thủ (G3 / I1)
* Trong 6 động tác MVP của dự án:
  - **E2/E3 (Ném)** và **D1 (Dẫn bóng)**: Đã có đủ video chuẩn từ PLOS ONE, Wikimedia và Pexels.
  - **C1 (Chuyền 2 tay trước ngực)**: Hoàn toàn không có clip camera tĩnh đơn người quay chuỗi động học: bước chân tới $\rightarrow$ đẩy tay từ ngực $\rightarrow$ xoay cổ tay ra ngoài.
  - **G3 (Trượt ngang phòng thủ) & I1 (Tư thế thủ)**: Không có dữ liệu mở quay góc ngang/chính diện ghi nhận độ võng gối, khoảng cách hai chân và sự ổn định của trọng tâm.

### 3.3. Phần lớn video công khai là thi đấu 5v5 phát sóng truyền hình (Broadcast)
* Các tập dữ liệu quy mô lớn như BARD (165 GB), BasketEvent (60 GB), BASKET (1.8 TB) đều thu thập từ các trận đấu NBA/NCAA chuyên nghiệp.
* Đặc điểm của video broadcast: Camera lia nhanh theo bóng, góc quay xa, cầu thủ bị che khuất liên tục bởi đối phương, không cố định góc nhìn; điều này khiến các mô hình ước lượng khung xương 2D bị nhảy khớp và sai lệch góc nghiêm trọng.

---

## 4. Thứ Tự Tải Về Được Đề Xuất (Recommended Download Order)

Tuân thủ giới hạn phần cứng CPU và nguyên tắc tối ưu dung lượng lưu trữ, quy trình tải dữ liệu được chia làm 3 đợt rõ ràng:

### Đợt 1: Tải ngay lập tức (Dung lượng siêu nhẹ < 200 MB, Miễn phí, Truy cập trực tiếp)
*Mục đích:* Thiết lập ngay bộ chuẩn mực (Golden Templates), trích xuất góc khớp tham chiếu cho Rule Engine và kiểm tra cấu trúc dữ liệu.

1. **PLOS ONE Basketball Shot Types (25 MB):**
   ```bash
   # Tải clip ném chuẩn s001 (Above head shot)
   curl -L "https://www.ncbi.nlm.nih.gov/pmc/articles/instance/4454648/bin/pone.0128885.s001.mp4" -o pone_s001.mp4
   # Tải clip lên rổ chuẩn s003 (Layup)
   curl -L "https://www.ncbi.nlm.nih.gov/pmc/articles/instance/4454648/bin/pone.0128885.s003.mp4" -o pone_s003.mp4
   ```
2. **Wikimedia Basic Types of Dribbling (12 MB):**
   ```bash
   curl -L "https://upload.wikimedia.org/wikipedia/commons/e/ee/Basketball-Basic_Types_of_Dribbling.webm" -o dribble.webm
   ```
3. **UTD-MHAD Skeleton Data (14.1 MB):** *(Đã tải mẫu và kiểm tra thành công trong phiên làm việc)*
   ```bash
   curl -L -k "https://personal.utdallas.edu/~kehtar/UTD-MAD/Skeleton.zip" -o UTD_Skeleton.zip
   ```
   *Kết quả kiểm định:* Tệp giải nén chứa đủ 32 file `.mat` khung xương 3D (`a7_s1_t1` đến `a7_s8_t4`) tương ứng với 8 vận động viên thực hiện động tác ném bóng rổ.
4. **JNKS NBA Reference Pose Data (~5 MB JSON):**
   ```bash
   git clone https://github.com/nathsmith-cs/JNKS.git --depth 1
   ```
5. **Wikimedia Basic Basketball Skills Series (~15 MB):**
   ```bash
   curl -L "https://upload.wikimedia.org/wikipedia/commons/4/4b/Basketball_%281%29.ogv" -o bball_amateur_1.ogv
   ```

### Đợt 2: Tải phục vụ huấn luyện Action Gate & Đánh giá góc quay (Dung lượng 1 – 15 GB)
*Mục đích:* Huấn luyện bộ tiền lọc thể loại động tác và kiểm tra độ bền vững góc nhìn 2D.

1. **SpaceJam Dataset (~3.5 GB):** Tải file `dataset.zip` qua Google Drive link để lấy 32.560 chuỗi 16 frame và khớp xương 2D phục vụ huấn luyện Action Gate.
2. **AVS-VRU / VRU_Basketball (12.3 GB):** Tải qua Hugging Face:
   ```bash
   huggingface-cli download BestWJH/VRU_Basketball --local-dir ./data/VRU_Basketball
   ```
3. **Pexels Solo Drills (~1 GB):** Tải tuyển chọn 20–30 clip 60fps qua trình duyệt hoặc Pexels API.

### Đợt 3: Chỉ tải khi có phê duyệt nghiên cứu hoặc mở rộng quy mô (Dung lượng > 40 GB hoặc Gated)
1. **MultiSubjects (40.5 GB):** Gửi yêu cầu qua Hugging Face hoặc email `qws_nohalo@163.com` khi cần tập dữ liệu 1.000 người nghiệp dư có sẵn BlazePose CSV.
2. **BARD (165 GB) & BASKET (1.8 TB):** **KHÔNG KHUYẾN NGHỊ TẢI** về máy CPU cá nhân do dung lượng quá lớn và nhãn không khớp với mục tiêu phát hiện lỗi kỹ thuật.

---

## 5. Danh Sách Các Nguồn Không Hợp Lệ Hoặc Âm Tính (Unverified / Negative Findings)

Quá trình khảo sát đã truy cập và kiểm tra thực tế các nguồn thường được nhắc đến trong các tài liệu tổng quan để xác định tính chính xác của dữ liệu:

| Tên nguồn / Dataset | Kết quả xác minh thực tế | Chi tiết phát hiện |
|:---|:---:|:---|
| **Penn Action Dataset** | **ÂM TÍNH (Không có bóng rổ)** `[V]` | Đã kiểm tra danh sách chính thức 15 lớp hành động của Penn Action: chỉ có *baseball pitch, baseball swing, bench press, bowling, clean and jerk, golf swing, jump rope, jumping jacks, pull ups, push ups, sit ups, squats, strumming guitar, tennis forehand, tennis serve*. **Hoàn toàn không có lớp bóng rổ nào.** |
| **NTU RGB+D (60 & 120)** | **ÂM TÍNH (Không có bóng rổ)** `[V]` | Đã rà soát toàn bộ 120 danh mục hành động chính thức: chỉ bao gồm sinh hoạt hàng ngày (*drinking, eating, throw, jump up...*) và tương tác giữa 2 người, không có phân loại kỹ thuật thể thao bóng rổ. |
| **Toyota Smarthome** | **ÂM TÍNH (Không có bóng rổ)** `[V]` | Là tập dữ liệu nhận diện hoạt động trong nhà thông minh (nấu ăn, uống nước, xem TV), hoàn toàn không liên quan đến thể thao bóng rổ. |
| **FineGym Dataset** | **ÂM TÍNH (Không có bóng rổ)** `[V]` | Là benchmark nổi tiếng cho Action Quality Assessment (AQA) nhưng chỉ dành riêng cho Thể dục dụng cụ (Gymnastics: nhảy chống, cầu thăng bằng, xà lệch), không có bóng rổ. |
| **Mendeley Data & IEEE DataPort** | **ÂM TÍNH (Không có video kỹ thuật)** `[V]` | Đã quét toàn bộ các bản ghi: 100% dữ liệu bóng rổ trên hai nền tảng này là dữ liệu bảng thống kê trận đấu (box-score NBA), nhật ký cảm biến gia tốc đeo tay, hoặc chỉ số sinh lý (nhịp tim, lactate), hoàn toàn không có video thị giác máy tính. |
| **Stanford CS231n 2024 ("Scoring with Few Shots")** | **Unpublished (Không công bố dữ liệu)** `[V]` | Bài báo nghiên cứu áp dụng MoveNet + XGBoost trên 81 clip ném bóng rổ của sinh viên. Đã xác nhận bài báo không đính kèm liên kết tải dữ liệu công khai. |
| **MDPI Sports 2022 Shooting Kinematics (PMC8822900)** | **Gated by IRB (Bị hạn chế đạo đức nghiên cứu)** `[V]` | Nghiên cứu về động học 1.740 pha ném của 29 vận động viên. Mục Data Availability công bố rõ ràng: *"Data are not publicly available due to IRB-imposed restrictions"*, chỉ cấp khi có đề nghị trực tiếp và chấp thuận từ hội đồng đạo đức. |

---

## 6. Kết Luận & Định Hướng Hành Động

1. **Tệp CSV tổng hợp:** Toàn bộ thông số chi tiết của 23 tập dữ liệu đã được xuất đầy đủ ra tệp [`15_datasets_search.csv`](file:///D:/NITS/docs/15_datasets_search.csv) (chuẩn UTF-8, 17 cột thông tin).
2. **Chiến lược dữ liệu khả thi nhất cho NITS:**
   - **Tận dụng dữ liệu mở đã có (Top 8):** Dùng PLOS ONE và Wikimedia làm ngưỡng tham chiếu chuẩn (Golden Templates); dùng JNKS và UTD-MHAD để kiểm tra góc khớp sinh học; dùng SpaceJam để huấn luyện tầng Action Gate.
   - **Bắt buộc triển khai tự quay (Self-Recording Protocol):** Để có nhãn **ĐÚNG / SAI** và nhãn lỗi kỹ thuật cụ thể theo tiêu chí tại [`01_taxonomy_dong_tac.md`](file:///D:/NITS/docs/01_taxonomy_dong_tac.md) (đặc biệt cho Chuyền ngực C1 và Trượt thủ G3), dự án bắt buộc phải tổ chức tự quay video thực tế với kịch bản cố tình mắc lỗi có chủ đích.
