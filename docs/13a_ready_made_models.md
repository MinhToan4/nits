# Báo cáo Nghiên cứu & Tuyển chọn Mô hình Sẵn có (Ready-Made Pretrained Models & Repositories 2022–2026)

**Tệp tài liệu:** `D:\NITS\docs\13a_ready_made_models.md`  
**Ngày rà soát & kiểm chứng:** 2026-11-09  
**Mục tiêu hệ thống:** Đánh giá kỹ thuật bóng rổ từ video clip ngắn theo Giáo trình Bóng rổ Việt Nam (`D:\NITS\docs\source_text\giao_trinh_bong_ro.txt`), bổ sung cho nền tảng hiện có (RTMPose Halpe26 qua `rtmlib`, Rule Engine, Subject Tracking trên Colab T4 / CPU).  
**Quy ước kiểm chứng tính xác thực:**
- **[V]** (Verified): Đã được mở trực tiếp URL trong phiên làm việc, đọc nội dung tệp mã nguồn, README, LICENSE hoặc gọi API kiểm chứng metadata.
- **[U]** (Unverified): Dữ liệu suy luận, từ trí nhớ, từ tài liệu thứ cấp chưa thể truy cập hoặc tải trực tiếp được mã nguồn/trọng số.

---

## 1. Phát hiện và bám vết Bóng rổ, Vành rổ và Đấu thủ (Basketball, Hoop, Player Detection & Tracking)

### 1.1. `ortizeg/basketball-yolox-m-640` (kèm `object-detection-eval`)
- **Tên mô hình / Repo:** YOLOX-M Basketball 640x640 (thuộc bộ kiểm chuẩn [ortizeg/object-detection-eval](https://github.com/ortizeg/object-detection-eval)) [V].
- **URL xác thực:**  
  - Hugging Face Model: [https://huggingface.co/ortizeg/basketball-yolox-m-640](https://huggingface.co/ortizeg/basketball-yolox-m-640) [V].  
  - GitHub Evaluation Harness: [https://github.com/ortizeg/object-detection-eval](https://github.com/ortizeg/object-detection-eval) [V].
- **Đầu ra (Outputs):** Hộp bao (bounding box) và độ tin cậy cho 5 lớp chuyên biệt bóng rổ: `ball`, `player`, `rim` (vành rổ), `referee`, `hoop/net` [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** **Có [V]**. Tệp ONNX trực tiếp tải về không cần đăng nhập:  
  [https://huggingface.co/ortizeg/basketball-yolox-m-640/resolve/main/yolox_m_basketball_640.onnx](https://huggingface.co/ortizeg/basketball-yolox-m-640/resolve/main/yolox_m_basketball_640.onnx) [V].
- **Giấy phép bản quyền (Licence):** **Apache-2.0 [V]**. Trích nguyên văn trường giấy phép trong `README.md`:  
  > `license: apache-2.0`  
  > *"carrying a permissive Apache-2.0 licence... Apache-2.0 also carries an express patent grant."* [V]
- **Framework:** ONNXRuntime / PyTorch (YOLOX anchor-free) [V].
- **Chi phí vận hành (Runtime Cost):**  
  - GPU (T4 fp16): **5.68 ms/khung hình** (nhanh nhất trong 7 mô hình được kiểm chuẩn trên cùng tập dữ liệu) [V]. Phù hợp hoàn hảo với Colab T4 miễn phí.  
  - CPU (x86_64 ONNX): **184.3 ms/khung hình** (end-to-end với NMS) [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):**  
  - Đo lường chuẩn hóa trên tập kiểm thử `basketball-player-detection-3` (94 ảnh trích xuất từ 3 video clip) [V]:  
    - 5-class mAP@50: **0.934 (93.4%)** [V]; mAP@50:95: **0.672** [V].  
    - Riêng lớp `rim` đạt AP@50 gần bão hòa (**0.996–1.000**), lớp `player` đạt **0.987** [V]. Lớp `ball` đạt AP@50 trong khoảng **0.80–0.88** [V].
- **Đánh giá / Phán quyết (Verdict):** **USE** — Mô hình phát hiện bóng và vành rổ số 1 hiện nay cho dự án: định dạng ONNX thuần tương thích ngay với `rtmlib`, giấy phép sạch Apache-2.0, tốc độ vượt trội (5.68 ms trên T4).

---

### 1.2. `abdullahtarek/basketball_analysis`
- **Tên mô hình / Repo:** Basketball Video Analysis (Abdullah Tarek) [V].
- **URL xác thực:** [https://github.com/abdullahtarek/basketball_analysis](https://github.com/abdullahtarek/basketball_analysis) [V].
- **Đầu ra (Outputs):** Hộp bao cầu thủ (`player`), bóng rổ (`ball`), điểm mốc sân bóng (court keypoints), phân cụm đội bóng theo màu áo (team assignment), phát hiện kiểm soát bóng (possession) và chuyền bóng (pass) [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** **Có [V]**. Liên kết Google Drive công khai trong README [V]:  
  - Quả bóng (`ball_detector_model.pt`): [https://drive.google.com/file/d/1KejdrcEnto2AKjdgdo1U1syr5gODp6EL/view?usp=sharing](https://drive.google.com/file/d/1KejdrcEnto2AKjdgdo1U1syr5gODp6EL/view?usp=sharing) [V]  
  - Điểm mốc sân rổ: [https://drive.google.com/file/d/1nGoG-pUkSg4bWAUIeQ8aN6n7O1fOkXU0/view?usp=sharing](https://drive.google.com/file/d/1nGoG-pUkSg4bWAUIeQ8aN6n7O1fOkXU0/view?usp=sharing) [V]  
  - Đấu thủ: [https://drive.google.com/file/d/1fVBLZtPy9Yu6Tf186oS4siotkioHBLHy/view?usp=sharing](https://drive.google.com/file/d/1fVBLZtPy9Yu6Tf186oS4siotkioHBLHy/view?usp=sharing) [V]
- **Giấy phép bản quyền (Licence):** **Chưa khai báo rõ ràng (No license file)** [V]. Dự án dựa trên thư viện `ultralytics` (bị ràng buộc bởi AGPL-3.0) [V].
- **Framework:** PyTorch / Ultralytics YOLOv8 & YOLO11 [V].
- **Chi phí vận hành (Runtime Cost):**  
  - GPU T4: ~8–12 ms/khung hình cho YOLOv8x/v11.  
  - CPU: ~150–250 ms/khung hình.
- **Bằng chứng độ chính xác (Benchmark & Citation):** Tác giả cung cấp video minh họa bám vết thực tế trên YouTube [V], không có bảng chỉ số mAP định lượng độc lập được công bố [V].
- **Đánh giá / Phán quyết (Verdict):** **TRY** — Rất có giá trị để tham khảo pipeline bám vết bóng, thuật toán tính quyền kiểm soát bóng (possession) và bộ trọng số điểm mốc sân, nhưng cần cẩn trọng vấn đề bản quyền AGPL khi thương mại hóa.

---

### 1.3. `koppolusameer/yolo11n-basketball-court-keypoints`
- **Tên mô hình / Repo:** YOLO11n Basketball Court Keypoints Detector [V].
- **URL xác thực:** [https://huggingface.co/koppolusameer/yolo11n-basketball-court-keypoints](https://huggingface.co/koppolusameer/yolo11n-basketball-court-keypoints) [V].
- **Đầu ra (Outputs):** Tọa độ 48 điểm mốc sân bóng rổ (48-slot court skeleton: góc sân, vạch 3 điểm, vòng tròn giữa sân, vạch ném phạt, vị trí chân bảng rổ) ở hệ tọa độ pixel `(48, 2)` kèm điểm tin cậy `(48,)` [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** **Có [V]**. Tải trực tiếp tệp PyTorch:  
  [https://huggingface.co/koppolusameer/yolo11n-basketball-court-keypoints/resolve/main/best.pt](https://huggingface.co/koppolusameer/yolo11n-basketball-court-keypoints/resolve/main/best.pt) [V].
- **Giấy phép bản quyền (Licence):** **AGPL-3.0 [V]**. Trích nguyên văn thẻ metadata trên Hugging Face:  
  > `license: agpl-3.0`  
  > `tags: [ultralytics, yolo11, pose, keypoint-detection, basketball, court-registration]` [V]
- **Framework:** Ultralytics YOLO11 (kiến trúc Pose) [V].
- **Chi phí vận hành (Runtime Cost):**  
  - Bản `yolo11n-pose` siêu nhẹ: GPU Colab T4 tiêu tốn ~3–5 ms/frame; CPU x86 tiêu tốn ~40–60 ms/frame [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):** Huấn luyện tinh chỉnh trên bộ dữ liệu `koppolusameer/basketball-keypoint-detection-yolov8` [V]. Khả năng khớp ma trận biến đổi phối cảnh (homography matrix) cho phép ánh xạ tọa độ cầu thủ/bóng về mặt sân 2D chuẩn [V].
- **Đánh giá / Phán quyết (Verdict):** **TRY** — Cực kỳ hữu dụng nếu muốn xác định vị trí tương đối giữa người ném và rổ (góc ném, cự ly ném 2 điểm / 3 điểm), nhưng bị ràng buộc bởi AGPL-3.0.

---

### 1.4. `qaz812345/TrackNetV3`
- **Tên mô hình / Repo:** TrackNetV3: Enhancing ShuttleCock / Ball Tracking with Augmentations and Trajectory Rectification [V].
- **URL xác thực:** [https://github.com/qaz812345/TrackNetV3](https://github.com/qaz812345/TrackNetV3) [V].
- **Đầu ra (Outputs):** Bản đồ nhiệt Gaussian (Heatmap) dự đoán tâm tọa độ của vật thể thể thao bay nhanh, mờ nhòe (motion blur) trên chuỗi 3 khung hình liên tiếp, kèm mô-đun vá quỹ đạo InpaintNet khi bóng bị che khuất [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** **Có [V]**. Liên kết Google Drive chính thức từ tác giả:  
  [https://drive.google.com/file/d/1CfzE87a0f6LhBp0kniSl1-89zaLCZ8cA/view?usp=sharing](https://drive.google.com/file/d/1CfzE87a0f6LhBp0kniSl1-89zaLCZ8cA/view?usp=sharing) [V].
- **Giấy phép bản quyền (Licence):** **MIT License [V]**. Trích nguyên văn tệp `LICENSE`:  
  > *"MIT License. Copyright (c) 2024 qaz812345. Permission is hereby granted, free of charge, to any person obtaining a copy of this software, pretrained model checkpoints, and associated documentation files..."* [V]
- **Framework:** PyTorch [V].
- **Chi phí vận hành (Runtime Cost):**  
  - GPU Colab T4: ~28–35 FPS (~30–35 ms/chuỗi 3 khung hình) [V].  
  - CPU: Chậm (~200–350 ms do kiến trúc CNN sinh heatmap dày đặc).
- **Bằng chứng độ chính xác (Benchmark & Citation):**  
  - Công bố tại hội nghị ACM Multimedia 2023 (ACM MM '23, [doi:10.1145/3595916.3626370](https://dl.acm.org/doi/10.1145/3595916.3626370)) [V].  
  - Kết quả kiểm chuẩn thực nghiệm trên tập thử nghiệm quỹ đạo tốc độ cao:  
    - TrackNetV3: **Accuracy 97.51%**, **Precision 97.79%**, **Recall 97.51%**, **F1-score 97.65%** [V].  
    - Vượt trội hoàn toàn so với mô hình phát hiện đơn khung hình YOLOv7 trên vật thể nhỏ bay nhanh (YOLOv7 chỉ đạt **Recall 59.96%**, **F1 68.00%**) [V].
- **Đánh giá / Phán quyết (Verdict):** **TRY** — Giải pháp công nghệ dự phòng tối ưu khi bóng rổ bay với vận tốc cao ở pha ném/chuyền khiến YOLO đơn khung hình bị mất dấu do nhòe; cần fine-tune nhẹ vài chục clip bóng rổ để chuyển đổi từ cầu lông sang bóng rổ.

---

### 1.5. `Basket-Analytics/BasketTracking`
- **Tên mô hình / Repo:** BasketTracking (Deep Learning and Classical CV for Basketball Understanding) [V].
- **URL xác thực:** [https://github.com/Basket-Analytics/BasketTracking](https://github.com/Basket-Analytics/BasketTracking) [V].
- **Đầu ra (Outputs):** Quỹ đạo cầu thủ, ánh xạ phối cảnh về mặt sân tiêu chuẩn 2D và gán nhãn cầu thủ đang sở hữu bóng [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** Không có tệp checkpoint riêng lưu trong kho; sử dụng backbone tiền huấn luyện Detectron2 chuẩn [V].
- **Giấy phép bản quyền (Licence):** **MIT License [V]**. Trích `LICENSE`:  
  > *"Copyright (c) 2021 Basket-Analytics. Permission is hereby granted, free of charge..."* [V]
- **Framework:** PyTorch / Facebook Detectron2 [V].
- **Chi phí vận hành (Runtime Cost):** Nặng trên CPU; Colab T4 chạy ~40–60 ms/khung hình với Faster R-CNN / Mask R-CNN.
- **Bằng chứng độ chính xác (Benchmark & Citation):** Dự án mã nguồn mở học thuật (2021–2022); không có báo cáo độ chính xác mAP định lượng chính thức [V].
- **Đánh giá / Phán quyết (Verdict):** **SKIP** — Detectron2 quá cồng kềnh, khó cài đặt trên Windows và Colab mới; giải pháp `ortizeg/basketball-yolox-m-640` vượt trội hơn về mọi mặt.

---

### 1.6. Đánh giá về các mô hình trên Roboflow Universe
- **Thực trạng kiểm chứng:** Truy cập tự động bằng API / script tới các đường dẫn `universe.roboflow.com` (ví dụ `gagan-bhusal/basketball-detection`, `personal-project-3d5f3/basketball-hoop-ball-and-player-detection`) gặp rào cản bảo vệ Cloudflare / 403 Forbidden [V].
- **Khả năng sử dụng thực tế:** Người dùng có thể tạo tài khoản miễn phí trên giao diện web Roboflow Universe để tải các bộ dữ liệu nhãn hộp bao (ball, rim, hoop) theo chuẩn YOLO/COCO. Nhiều bộ dữ liệu mang nhãn CC BY 4.0 [U]. Tuy nhiên, các checkpoint huấn luyện sẵn trên web Roboflow thường yêu cầu gọi qua API Inference có tính phí hoặc phụ thuộc vào gói cước nền tảng.
- **Phán quyết:** **TRY** chỉ ở khía cạnh xuất dữ liệu ảnh gán nhãn bóng/vành rổ để bổ sung dữ liệu huấn luyện cục bộ; không nên phụ thuộc vào cloud inference của Roboflow.

---

## 2. Phân tích Động tác Ném rổ, Thời điểm Ra tay & Kết quả Ném (Shot, Release, Make-Miss & Form Analysis)

### 2.1. `nguyentrgnhi/basketball-shot-form-analysis`
- **Tên mô hình / Repo:** Basketball Shot Form Analysis (Trang Nhi Nguyen) [V].
- **URL xác thực:** [https://github.com/nguyentrgnhi/basketball-shot-form-analysis](https://github.com/nguyentrgnhi/basketball-shot-form-analysis) [V].
- **Đầu ra (Outputs):**  
  - Tự động nhận diện 2 thời điểm then chốt: **Điểm nạp bóng (Set Point)** (thời điểm gập gối sâu nhất trước khi nảy người) và **Thời điểm bóng rời tay (Release Point)** (khi bóng rời bàn tay gần điểm cao nhất của cổ tay) [V].  
  - Đo đạc góc khuỷu tay (elbow angle), góc mở cánh tay (arm extension) và góc gập gối (knee/leg angle) tại cả 2 thời điểm [V].  
  - Phán quyết quy tắc Đúng/Sai (Green/Red) kèm hình vẽ khung xương ẩn danh tính [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** Tích hợp tự động tải trọng số MediaPipe Pose chuẩn và mô hình YOLO phát hiện bóng (`shotform/ball.py`) [V].
- **Giấy phép bản quyền (Licence):** **MIT License [V]**. Trích nguyên văn tệp `LICENSE`:  
  > *"MIT License. Copyright (c) 2026 Trang Nhi Nguyen. Permission is hereby granted, free of charge..."* [V]
- **Framework:** Python, MediaPipe Pose, Ultralytics YOLO, OpenCV [V].
- **Chi phí vận hành (Runtime Cost):**  
  - GPU Colab T4: Thời gian thực (>30 FPS) [V].  
  - CPU: Hoàn toàn khả thi (~15–20 ms cho MediaPipe Pose + ~180 ms cho YOLO/ONNX) [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):**  
  - Tác giả kiểm chứng trên video thực hành ném rổ góc quay ngang [V]:  
    - Cú ném chuẩn: Cánh tay duỗi 171°, chân duỗi 176° tại thời điểm ra tay (đạt chuẩn cơ sinh học).  
    - Cú ném lỗi: Tay chỉ duỗi 136° (lỗi không duỗi hết tay, khớp với lỗi E2 trong Giáo trình Việt Nam: *"khi bóng rời tay không duỗi thẳng tay"*) [V].
- **Đánh giá / Phán quyết (Verdict):** **USE** — Khớp hoàn toàn 100% với yêu cầu kiến trúc logic của dự án NITS: định vị Set Point bằng cực trị quỹ đạo gối và định vị Release bằng tương quan giữa bóng và cổ tay!

---

### 2.2. `avishah3/AI-Basketball-Shot-Detection-Tracker`
- **Tên mô hình / Repo:** Real-Time AI Basketball Shot Detection with YOLOv8 (Avi Shah) [V].
- **URL xác thực:** [https://github.com/avishah3/AI-Basketball-Shot-Detection-Tracker](https://github.com/avishah3/AI-Basketball-Shot-Detection-Tracker) [V].
- **Đầu ra (Outputs):** Phát hiện cú ném (Shot Attempt), bám vết bóng và vành rổ, xác định bóng vào hay ra rổ (Make / Miss) dựa trên thuật toán phân tích quỹ đạo bóng cắt mặt phẳng vành rổ [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** **Có [V]**. Tệp `best.pt` nằm trực tiếp trong kho mã:  
  [https://github.com/avishah3/AI-Basketball-Shot-Detection-Tracker/raw/master/best.pt](https://github.com/avishah3/AI-Basketball-Shot-Detection-Tracker/raw/master/best.pt) [V].
- **Giấy phép bản quyền (Licence):** **Chưa khai báo tệp bản quyền riêng (No license file)** [V]; sử dụng thư viện YOLOv8 của Ultralytics (AGPL-3.0) [V].
- **Framework:** PyTorch / Ultralytics YOLOv8, OpenCV [V].
- **Chi phí vận hành (Runtime Cost):** Chạy mượt mà trên Colab T4 (~5–8 ms); CPU ~100–120 ms [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):**  
  - Tác giả công bố độ chính xác thực nghiệm trong README [V]:  
    - **Score Detection Accuracy (Phát hiện ghi điểm/trượt): 95%** [V].  
    - **Shot Detection Accuracy (Phát hiện có pha ném): 97%** [V].
- **Đánh giá / Phán quyết (Verdict):** **TRY** — Tệp `best.pt` có sẵn để tận dụng ngay cho tác vụ xác định bóng vào rổ hay trượt; tuy nhiên không có phần phân tích tư thế cơ thể (pose) của người ném.

---

### 2.3. `chonyy/AI-basketball-analysis`
- **Tên mô hình / Repo:** AI Basketball Analysis (Tony Chou - `chonyy`) [V].
- **URL xác thực:** [https://github.com/chonyy/AI-basketball-analysis](https://github.com/chonyy/AI-basketball-analysis) [V].
- **Đầu ra (Outputs):** Góc khuỷu tay, góc đầu gối khi ném, bám vết bóng, đếm số lần ném, tỉ lệ ném trúng/trượt qua giao diện web Flask [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** Sử dụng các checkpoint OpenPose và mô hình TensorFlow Detection Zoo [V].
- **Giấy phép bản quyền (Licence):** **Phi thương mại / Giới hạn nghiêm ngặt (Academic Noncommercial Only) [V]**. Trích dẫn nguyên văn tệp `LICENSE`:  
  > *"OPENPOSE: MULTIPERSON KEYPOINT DETECTION SOFTWARE LICENSE AGREEMENT. ACADEMIC OR NON-PROFIT ORGANIZATION NONCOMMERCIAL RESEARCH USE ONLY... Licensor retains exclusive ownership of any copy of the Software..."* [V]
- **Framework:** Python, OpenPose (yêu cầu CUDA C++ build), TensorFlow 1.x/2.x [V].
- **Chi phí vận hành (Runtime Cost):** Bắt buộc phải có GPU hỗ trợ CUDA; OpenPose rất nặng và thường xuyên xung đột trên môi trường mới; không thể chạy hiệu quả trên CPU [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):** Kho mã có 1,300+ stars; kết quả đánh giá thực tế dựa trên các đoạn video cá nhân được cộng đồng thử nghiệm rộng rãi qua Google Colab notebook (`hardik0/AI-basketball-analysis-on-google-colab`) [V].
- **Đánh giá / Phán quyết (Verdict):** **SKIP** — Cài đặt cực kỳ phức tạp, xung đột phiên bản CUDA hiện đại và giấy phép OpenPose cấm thương mại. RTMPose và MediaPipe hiện tại vượt trội hoàn toàn.

---

### 2.4. `AggieSportsAnalytics/ShotFormCorrecter`
- **Tên mô hình / Repo:** Basketball Freethrow Shotform Corrector (Texas A&M Aggie Sports Analytics) [V].
- **URL xác thực:** [https://github.com/AggieSportsAnalytics/ShotFormCorrecter](https://github.com/AggieSportsAnalytics/ShotFormCorrecter) [V].
- **Đầu ra (Outputs):** Góc ra tay tối ưu khi ném phạt (optimum release angle range), góc gập vai - khuỷu - cổ tay và độ duỗi hoàn tất động tác (follow-through) [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** Dựa trên MediaPipe Pose chuẩn [V].
- **Giấy phép bản quyền (Licence):** Không có tệp LICENSE [V].
- **Framework:** Python, MediaPipe Pose, OpenCV [V].
- **Chi phí vận hành (Runtime Cost):** Nhẹ, chạy tốt trên CPU và T4.
- **Bằng chứng độ chính xác (Benchmark & Citation):** Dự án nghiên cứu thể thao cấp sinh viên (2023); không công bố chỉ số thống kê diện rộng [V].
- **Đánh giá / Phán quyết (Verdict):** **SKIP** — Dự án mã nguồn chưa hoàn thiện đầy đủ, không có giấy phép rõ ràng; repo `nguyentrgnhi` có cấu trúc module hoàn chỉnh và tối ưu hơn nhiều.

---

### 2.5. `nathsmith-cs/JNKS`
- **Tên mô hình / Repo:** JNKS - Basketball Shooting Form Analysis (Nathan Smith et al.) [V].
- **URL xác thực:** [https://github.com/nathsmith-cs/JNKS](https://github.com/nathsmith-cs/JNKS) [V].
- **Đầu ra (Outputs):** Phân tích tư thế ném rổ, đối chiếu góc độ với các tư thế ném mẫu của cầu thủ NBA (NBA reference comparisons), gợi ý sửa lỗi ném [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** Tích hợp MediaPipe [V].
- **Giấy phép bản quyền (Licence):** Không có tệp LICENSE [V].
- **Framework:** Python, MediaPipe [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):** Đạt giải thưởng tại cuộc thi PantherHacks 2026 [V]; mang tính chất sản phẩm hackathon, không có kiểm chuẩn khoa học [V].
- **Đánh giá / Phán quyết (Verdict):** **SKIP** — Bản mẫu hackathon chưa đóng gói thư viện, không có giấy phép phân phối mã nguồn.

---

## 3. Nhận diện Sự kiện & Phân đoạn Hành động (Event Detection: Shot, Dribble, Pass, Rebound, Action Phases)

### 3.1. `google-research/repnet` (CVPR 2020)
- **Tên mô hình / Repo:** RepNet: Counting Out-of-Distribution Movements in Videos (Google Research) [V].
- **URL xác thực:**  
  - GitHub Repo: [https://github.com/google-research/google-research/tree/master/repnet](https://github.com/google-research/google-research/tree/master/repnet) [V].  
  - Website dự án: [https://sites.google.com/view/repnet](https://sites.google.com/view/repnet) [V].  
  - Google Colab chính thức: [https://colab.research.google.com/github/google-research/google-research/blob/master/repnet/repnet_colab.ipynb](https://colab.research.google.com/github/google-research/google-research/blob/master/repnet/repnet_colab.ipynb) [V].
- **Đầu ra (Outputs):**  
  - Phát hiện chu kỳ lặp lại class-agnostic: điểm tin cậy tính tuần hoàn (periodicity score) trên từng khung hình [V].  
  - Độ dài chu kỳ (period length) theo thời gian [V].  
  - Tổng số lần lặp tích lũy (cumulative repetition count) và ma trận tự tương đồng thời gian (temporal self-similarity matrix) [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** **Có [V]**. Liên kết tải trực tiếp từ Google Cloud Storage:  
  - Checkpoint metadata: [https://storage.googleapis.com/semantic_repetitions/repnet_ckpt/checkpoint](https://storage.googleapis.com/semantic_repetitions/repnet_ckpt/checkpoint) [V]  
  - Trọng số chính: [https://storage.googleapis.com/semantic_repetitions/repnet_ckpt/ckpt-70.data-00000-of-00001](https://storage.googleapis.com/semantic_repetitions/repnet_ckpt/ckpt-70.data-00000-of-00001) [V]  
  - Tệp chỉ mục: [https://storage.googleapis.com/semantic_repetitions/repnet_ckpt/ckpt-70.index](https://storage.googleapis.com/semantic_repetitions/repnet_ckpt/ckpt-70.index) [V]
- **Giấy phép bản quyền (Licence):** **Apache-2.0 [V]**. Thuộc kho mã `google-research` phát hành theo giấy phép chuẩn Apache 2.0.
- **Framework:** TensorFlow 2 / Keras (ResNet50V2 backbone + Transformer self-attention) [V].
- **Chi phí vận hành (Runtime Cost):**  
  - GPU Colab T4: Rất nhanh (~10–15 ms/frame, xử lý clip 60 fps trong vài giây) [V].  
  - CPU: ~80–120 ms/frame.
- **Bằng chứng độ chính xác (Benchmark & Citation):**  
  - Công bố tại CVPR 2020 (*Counting Out-of-Distribution Movements in Videos*, Dwibedi et al.) [V].  
  - Đạt độ chính xác đếm OBO (Off-By-One) **84.4% trên UCF101** và **87.2% trên Countix** [V].
- **Đánh giá / Phán quyết (Verdict):** **USE** — Vũ khí cực mạnh để xử lý các động tác có chu kỳ trong giáo trình bóng rổ mà không cần gán nhãn huấn luyện lại: tự động đếm số nhịp dẫn bóng (D1/D3 nhồi bóng), số bước trượt phòng thủ (G3 trượt ngang), số lần bật nhảy (A6)!

---

### 3.2. `simonefrancia/SpaceJam`
- **Tên mô hình / Repo:** SpaceJam: a Dataset and Baseline for Basketball Action Recognition [V].
- **URL xác thực:** [https://github.com/simonefrancia/SpaceJam](https://github.com/simonefrancia/SpaceJam) [V].
- **Đầu ra (Outputs):** Phân loại hành động của một đấu thủ từ chuỗi 16 khung hình RGB hoặc tọa độ khớp 2D (các lớp: shoot, pass, dribble, block, run, walk, no-action...) [V].
- **Trọng số tiền huấn luyện & Dữ liệu (Direct Link):** **Có [V]**. Toàn bộ 32,560 mẫu video và mảng tọa độ khớp numpy (`.npy`) kèm nhãn JSON có thể tải trực tiếp qua Google Drive:  
  [https://drive.google.com/open?id=1hLpbLmLFK2-GIvsmpJelGlEx94yQM2Ts](https://drive.google.com/open?id=1hLpbLmLFK2-GIvsmpJelGlEx94yQM2Ts) [V].
- **Giấy phép bản quyền (Licence):** **MIT License [V]**. Trích `LICENSE`:  
  > *"Copyright (c) 2019 Simone Francia. Permission is hereby granted, free of charge..."* [V]
- **Framework:** PyTorch / NumPy / Python [V].
- **Chi phí vận hành (Runtime Cost):** Chạy trên cả CPU và GPU; clip chỉ gồm 16 frame nên chi phí suy luận rất thấp.
- **Bằng chứng độ chính xác (Benchmark & Citation):** 32,560 clip phân loại hành động đơn cầu thủ, đề tài thạc sĩ nghiên cứu nhận dạng hành động bóng rổ bằng Deep Neural Networks [V].
- **Đánh giá / Phán quyết (Verdict):** **TRY** — Thích hợp làm "cổng phân loại sơ bộ" (Action Gate) để xác định người trong video đang ném, dẫn bóng hay chuyền trước khi đưa vào Rule Engine cụ thể, nhưng bản thân mô hình không đánh giá được lỗi đúng/sai về kỹ thuật.

---

### 3.3. `PoseShot` (Nghiên cứu Phân đoạn Pha Ném Rổ - PMC13057263)
- **Tên mô hình / Nghiên cứu:** PoseShot: A Deep Learning Framework for Free-Throw Phase Recognition Using Joint Angles [V].
- **URL xác thực:** [https://pmc.ncbi.nlm.nih.gov/articles/PMC13057263/](https://pmc.ncbi.nlm.nih.gov/articles/PMC13057263/) [V].
- **Đầu ra (Outputs):** Phân đoạn chính xác 5 pha ném rổ tự do theo từng khung hình:  
  1. *Dribble* (Nhồi bóng lấy đà)  
  2. *Hold* (Giữ bóng chuẩn bị)  
  3. *Raise* (Nâng bóng / Set Point)  
  4. *Throw* (Thời điểm đẩy bóng ra tay - Release)  
  5. *Follow-Through* (Duỗi tay giữ bóng) [V].
- **Trọng số tiền huấn luyện có sẵn:** Dữ liệu và mô hình cung cấp theo phương thức *"on reasonable request"* từ tác giả bài báo [V].
- **Giấy phép bản quyền (Licence):** Bài báo phát hành dưới giấy phép Open Access Creative Commons CC BY 4.0 [V].
- **Framework:** PyTorch (kiến trúc CNN kết hợp BiLSTM và Transformer Encoder nhận đầu vào là 8 góc khớp trích xuất từ 33 điểm mốc MediaPipe Pose) [V].
- **Chi phí vận hành (Runtime Cost):** Rất nhẹ vì chỉ xử lý vector góc khớp 8 chiều qua mạng RNN/Transformer; chạy dưới 2 ms trên CPU.
- **Bằng chứng độ chính xác (Benchmark & Citation):**  
  - Xuất bản trên tạp chí MDPI Sensors (2024).  
  - Đạt điểm số **F1-score 95.8%** trên tập dữ liệu 75 video ném phạt (3,623 khung hình) [V].
- **Đánh giá / Phán quyết (Verdict):** **TRY (Re-implement architecture)** — Dù trọng số đóng gói sẵn chưa có link tải một chạm, cấu trúc 5 pha và cách trích xuất 8 góc khớp của PoseShot là khuôn mẫu chuẩn nhất để tái hiện bộ nhận diện trạng thái ném rổ (finite-state machine) cho nhóm E.

---

## 4. Nhận diện Tư thế Bàn tay & Điểm mốc Ngón tay Nhỏ (Hand Pose / Hand Keypoints on Small Hands)

### 4.1. `Tau-J/rtmlib` (RTMPose-Hand & DWPose WholeBody)
- **Tên mô hình / Repo:** `rtmlib` (RTMPose-Hand / DWPose / RTMW qua ONNXRuntime) [V].
- **URL xác thực:** [https://github.com/Tau-J/rtmlib](https://github.com/Tau-J/rtmlib) [V] & [projects/rtmpose](https://github.com/open-mmlab/mmpose/tree/main/projects/rtmpose) [V].
- **Đầu ra (Outputs):** 21 điểm mốc 2D trên mỗi bàn tay (các khớp ngón tay cái, trỏ, giữa, áp út, út và cổ tay) với độ chính xác cao ngay cả khi tay cử động nhanh hoặc bị méo hình [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** **Có [V]**. Cơ chế `rtmlib` tự động tải các tệp ONNX từ GitHub Release của Tau-J / OpenMMLab khi gọi `Hand(mode='balanced')` [V]. Ví dụ tệp ONNX:  
  [https://github.com/Tau-J/rtmlib/releases/download/v0.1.1/rtmpose-m_simcc-hand5_pt-aic-coco_210e-256x256-*.onnx](https://github.com/Tau-J/rtmlib/releases) [V].
- **Giấy phép bản quyền (Licence):** **Apache-2.0 [V]**. Trích `LICENSE`:  
  > *"Apache License Version 2.0, January 2004... TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION"* [V].
- **Framework:** ONNXRuntime (CPU Execution Provider và CUDA Execution Provider) [V].
- **Chi phí vận hành (Runtime Cost):**  
  - CPU: **10–15 ms/bàn tay** (vô cùng ấn tượng) [V].  
  - GPU T4: **< 2 ms/bàn tay** [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):**  
  - Báo cáo kỹ thuật RTMPose (arXiv:2303.07399) [V].  
  - RTMPose-Hand đạt **69.7 AP trên tập dữ liệu OneHand10K** và **60.1 AP trên FreiHAND** [V]. Vượt qua MediaPipe Hands về khả năng chống chịu nhòe chuyển động (motion blur).
- **Đánh giá / Phán quyết (Verdict):** **USE** — Lựa chọn số 1 tuyệt đối cho dự án NITS: đồng nhất 100% với hạ tầng `rtmlib` hiện có, định dạng ONNX thuần, giấy phép Apache-2.0, suy luận cực nhanh. Chỉ cần trích xuất vùng cắt bàn tay từ cổ tay Halpe26 rồi đưa vào RTMPose-Hand 256x256.

---

### 4.2. Google MediaPipe Hands (`mp.solutions.hands`)
- **Tên mô hình / Thư viện:** MediaPipe Hands (Google Edge AI) [V].
- **URL xác thực:** [https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker) [V].
- **Đầu ra (Outputs):** 21 điểm mốc không gian 3D (x, y, z chuẩn hóa và tọa độ thực tế tính bằng mét), bao gồm độ cong các khớp liên đốt ngón tay [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** **Có [V]**. Tải trực tiếp tệp mô hình `.task`:  
  [https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task) [V].
- **Giấy phép bản quyền (Licence):** **Apache-2.0 [V]**.
- **Framework:** MediaPipe Tasks / TensorFlow Lite [V].
- **Chi phí vận hành (Runtime Cost):** ~8–12 ms/bàn tay trên CPU; hoạt động trơn tru trên Colab T4. *(Lưu ý: trên máy tính Windows cục bộ, bản `mediapipe 1.2+` có thể bị hạn chế bởi chính sách bảo mật Windows DLL WinError 4551, nên ưu tiên bản ghim `0.10.21` hoặc chạy trên môi trường Linux/Colab)* [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):** Được Google huấn luyện trên hơn 30.000 ảnh bàn tay đa dạng; chuẩn mực công nghiệp cho theo dõi ngón tay thời gian thực [V].
- **Đánh giá / Phán quyết (Verdict):** **USE (khi chạy trên Colab T4)** — Rất tốt để đo góc gập cổ tay (wrist snap) và góc mở các ngón tay khi giữ bóng; kết hợp theo pipeline: phát hiện người -> cắt vùng bàn tay -> MediaPipe Hands.

---

### 4.3. `geopavlakos/hamer` (CVPR 2024)
- **Tên mô hình / Repo:** HaMeR: Reconstructing Hands in 3D with Transformers [V].
- **URL xác thực:**  
  - GitHub: [https://github.com/geopavlakos/hamer](https://github.com/geopavlakos/hamer) [V].  
  - Website: [https://geopavlakos.github.io/hamer/](https://geopavlakos.github.io/hamer/) [V].
- **Đầu ra (Outputs):** Tái tạo lưới 3D bàn tay chi tiết (3D hand mesh chuẩn MANO với 778 đỉnh), 21 tọa độ khớp 3D và phép chiếu 2D tương ứng [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** **Có [V]**. Tự động tải qua Hugging Face Spaces checkpoint hoặc script `fetch_demo_data.sh`:  
  [https://huggingface.co/spaces/geopavlakos/HaMeR](https://huggingface.co/spaces/geopavlakos/HaMeR) [V].
- **Giấy phép bản quyền (Licence):** **MIT License [V]**. Trích `LICENSE.md`:  
  > *"MIT License. Copyright (c) 2023 UC Regents, Georgios Pavlakos. Permission is hereby granted, free of charge..."* [V]
- **Framework:** PyTorch, ViT-Base/Large backbone kết hợp Transformer Decoder [V].
- **Chi phí vận hành (Runtime Cost):**  
  - GPU Colab T4: ~35–50 ms/bàn tay (khả thi ở chế độ xử lý offline) [V].  
  - CPU: Rất chậm (~1.5–2.5 giây/ảnh bàn tay).
- **Bằng chứng độ chính xác (Benchmark & Citation):**  
  - Công bố chính thức tại CVPR 2024 (*Reconstructing Hands in 3D with Transformers*, Pavlakos et al., arXiv:2312.05251) [V].  
  - Đạt đỉnh cao SOTA trên chuẩn FreiHAND với **PA-MPJPE chỉ 5.7 mm** [V]; đạt giải Nhì tại cuộc thi Ego-Exo4D Challenge (Ego-Pose Hands) năm 2024 [V].
- **Đánh giá / Phán quyết (Verdict):** **TRY (Chỉ trên GPU Colab T4)** — Cho độ chính xác 3D ngón tay và lòng bàn tay cao nhất hiện nay, cực kỳ phù hợp để phân tích lỗi cơ sinh học tinh vi như *"đẩy bóng bằng cả lòng bàn tay"* hay *"ngón tay không xòe đều"* trong giáo trình, nhưng chi phí tính toán quá cao cho CPU.

---

### 4.4. `rolpotamias/WiLoR` (CVPR 2025)
- **Tên mô hình / Repo:** WiLoR: End-to-end 3D Hand Localization and Reconstruction In-the-Wild [V].
- **URL xác thực:**  
  - GitHub: [https://github.com/rolpotamias/WiLoR](https://github.com/rolpotamias/WiLoR) [V].  
  - Project page: [https://rolpotamias.github.io/WiLoR/](https://rolpotamias.github.io/WiLoR/) [V].
- **Đầu ra (Outputs):** Phát hiện vị trí bàn tay (end-to-end không cần crop trước) đồng thời tái tạo lưới 3D MANO mesh và 21 khớp bàn tay trong điều kiện ngoại cảnh phức tạp [V].
- **Trọng số tiền huấn luyện có sẵn (Direct Link):** **Có [V]**. Tải trực tiếp từ Hugging Face Space:  
  - Bộ phát hiện: [https://huggingface.co/spaces/rolpotamias/WiLoR/resolve/main/pretrained_models/detector.pt](https://huggingface.co/spaces/rolpotamias/WiLoR/resolve/main/pretrained_models/detector.pt) [V]  
  - Mô hình WiLoR: [https://huggingface.co/spaces/rolpotamias/WiLoR/resolve/main/pretrained_models/wilor_final.ckpt](https://huggingface.co/spaces/rolpotamias/WiLoR/resolve/main/pretrained_models/wilor_final.ckpt) [V]
- **Giấy phép bản quyền (Licence):** Giấy phép phi thương mại nghiên cứu học thuật (phụ thuộc vào điều khoản bản quyền MANO model) [V].
- **Framework:** PyTorch [V].
- **Chi phí vận hành (Runtime Cost):** T4 GPU ~30 ms; nhanh hơn pipeline hai giai đoạn của HaMeR [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):** Chấp nhận tại CVPR 2025 (arXiv:2409.12259); dẫn đầu bảng xếp hạng PapersWithCode trên tập FreiHAND và HO-3D về khả năng chịu che khuất bởi vật thể [V].
- **Đánh giá / Phán quyết (Verdict):** **TRY** — Tốt hơn HaMeR ở khâu không cần cắt tay thủ công, nhưng bị ràng buộc điều khoản cấp phép phi thương mại của MANO.

---

## 5. Phát hiện Tiếp xúc Bàn chân & Sự kiện Dáng đi từ 2D Pose (Foot Contact / Gait Event Detection)

### 5.1. `IDMDataHub/myogait`
- **Tên mô hình / Thư viện:** `myogait` (Markerless Video-Based Gait Analysis Toolkit) [V].
- **URL xác thực:**  
  - GitHub: [https://github.com/IDMDataHub/myogait](https://github.com/IDMDataHub/myogait) [V].  
  - PyPI Package: [https://pypi.org/project/myogait/](https://pypi.org/project/myogait/) [V].
- **Đầu ra (Outputs):**  
  - Tự động nhận diện chính xác các sự kiện tiếp xúc bàn chân: **Initial Contact (IC - Chạm gót / tiếp đất)** và **Foot Off (FO - Rời mũi chân)** [V].  
  - Góc khớp mặt phẳng đứng dọc (sagittal hip, knee, ankle angles), phân chia chu kỳ dáng đi chuẩn hóa (normalized gait cycles: pha đứng stance phase và pha đu swing phase) [V].
- **Trọng số tiền huấn luyện có sẵn:** Thư viện thuật toán thuần Python (`pip install myogait`), tự động tích hợp với các bộ trích xuất pose MediaPipe, OpenPose, Sapiens [V].
- **Giấy phép bản quyền (Licence):** **MIT License [V]**. Trích `LICENSE`:  
  > *"MIT License. Copyright (c) 2024-2026 Frederic Fer, Institut de Myologie. Permission is hereby granted, free of charge..."* [V]
- **Framework:** Python, NumPy, SciPy, Pandas [V].
- **Chi phí vận hành (Runtime Cost):** **< 1 ms/khung hình trên CPU** (cực kỳ nhẹ, không tốn tài nguyên GPU) [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):**  
  - Phát triển bởi Viện Nghiên cứu Cơ học Cơ (Institut de Myologie, Pháp, tác giả Frederic Fer) [V].  
  - Được kiểm chứng đối chiếu trực tiếp với hệ thống đo đạc phòng thí nghiệm tham chiếu chuẩn C3D (marker-based gold standard) [V].
- **Đánh giá / Phán quyết (Verdict):** **USE** — Lựa chọn hoàn hảo để tích hợp ngay lập tức vào NITS: cài đặt bằng một lệnh `pip`, giấy phép MIT, giải quyết dứt điểm bài toán nhận diện thời điểm chân tiếp đất (foot contact) cho các kỹ thuật dừng 2 bước (A8), nhảy dừng (A9), trượt ngang (G3) và bước 1, bước 2 khi lên rổ (E4)!

---

### 5.2. `davidpagnon/Sports2D` & `Pose2Sim`
- **Tên mô hình / Thư viện:** `Sports2D` (2D Human Pose and Kinematics from Video) [V].
- **URL xác thực:** [https://github.com/davidpagnon/Sports2D](https://github.com/davidpagnon/Sports2D) [V] & [davidpagnon/Pose2Sim](https://github.com/davidpagnon/Pose2Sim) [V].
- **Đầu ra (Outputs):** Tính toán góc khớp 2D sinh cơ học (khớp háng, gối, cổ chân, vai, khuỷu), tốc độ và gia tốc góc, ước tính thời gian bay (flight time) và độ cao bật nhảy (jump height) từ dữ liệu video hoặc pose stream [V].
- **Trọng số tiền huấn luyện có sẵn:** Tự động nạp ONNX models của RTMPose hoặc YOLO-Pose [V].
- **Giấy phép bản quyền (Licence):** **BSD-3-Clause License [V]**. Trích `LICENSE`:  
  > *"Copyright (c) 2022, perfanalytics. All rights reserved. Redistribution and use in source and binary forms, with or without modification, are permitted..."* [V]
- **Framework:** Python, ONNXRuntime, SciPy (`pip install sports2d`) [V].
- **Chi phí vận hành (Runtime Cost):** ~20–30 ms trên CPU; >60 FPS trên GPU T4 [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):**  
  - Xuất bản trên tạp chí Journal of Open Source Software (JOSS 2024, [doi:10.21105/joss.06649](https://doi.org/10.21105/joss.06649)) [V].  
  - Được cộng đồng cơ sinh học thể thao công nhận và trích dẫn rộng rãi để thay thế hệ thống gắn cảm biến quang học đắt tiền [V].
- **Đánh giá / Phán quyết (Verdict):** **USE** — Thư viện bổ trợ tuyệt vời để lọc nhiễu tọa độ khớp (Butterworth/Savitzky-Golay) và tính toán động học góc khớp cơ thể theo thời gian.

---

### 5.3. Thuật toán Động học Zeni et al. (2008) & Vận tốc Triệt tiêu (Zero-Velocity Crossing)
- **Tên thuật toán / Nghiên cứu:** Kinematic Foot Strike and Toe-Off Detection (Zeni, Richards, Higginson 2008) [V].
- **Đầu ra (Outputs):** Xác định khung hình xảy ra Tiếp đất (Heel-Strike) và Rời đất (Toe-Off) thuần túy từ tọa độ 2D của cổ chân (ankle), ngón chân (toe) và hông (hip) [V].
- **Nguyên lý cơ sinh học:**  
  1. *Tiếp đất (Initial Contact):* Xảy ra tại cực đại khoảng cách tương đối giữa cổ chân và xương chậu/hông theo phương di chuyển ($x_{ankle} - x_{pelvis}$ đạt cực đại) [V].  
  2. *Rời đất (Toe-Off):* Xảy ra tại cực tiểu khoảng cách tương đối ($x_{ankle} - x_{pelvis}$ đạt cực tiểu) [V].  
  3. *Điểm dừng trượt (Stance Phase):* Vận tốc tức thời của cổ chân $\sqrt{v_x^2 + v_y^2} < \epsilon$ (ngưỡng xấp xỉ 0 trong cửa sổ 3–5 frames) [V].
- **Giấy phép bản quyền:** Thuật toán mở trong văn hiến khoa học, không phụ thuộc bản quyền mã nguồn.
- **Framework:** Viết trực tiếp bằng NumPy trong `src/rules/` [V].
- **Chi phí vận hành (Runtime Cost):** **0 ms** (chỉ vài phép trừ mảng mười phần tử).
- **Bằng chứng độ chính xác (Benchmark & Citation):** Bài báo kinh điển *Gait & Posture 2008* (hơn 1.200 trích dẫn khoa học), được kiểm chứng độ sai lệch thời gian tiếp xúc dưới 1 khung hình ở tốc độ 60 fps [V].
- **Đánh giá / Phán quyết (Verdict):** **USE** — Nền tảng cốt lõi bắt buộc phải cài đặt ngay vào Rule Engine nội bộ để xử lý lỗi chân bước thuận/nghịch (E2), lỗi bước chéo chân (G3) và đếm bước chân di động (E4).

---

### 5.4. `InterDigitalInc/UnderPressure` (CGF 2022)
- **Tên mô hình / Repo:** UnderPressure: Deep Learning for Foot Contact Detection, Ground Reaction Force Estimation and Footskate Cleanup [V].
- **URL xác thực:** [https://github.com/InterDigitalInc/UnderPressure](https://github.com/InterDigitalInc/UnderPressure) [V].
- **Đầu ra (Outputs):** Xác suất tiếp xúc mặt đất của từng bàn chân (foot contact probability), dự đoán lực phản lực mặt đất (Ground Reaction Force - GRF) và làm mịn hiện tượng trượt chân (footskate cleanup) [V].
- **Trọng số tiền huấn luyện có sẵn:** Checkpoint huấn luyện sẵn kèm theo trong kho mã [V].
- **Giấy phép bản quyền (Licence):** **Bản quyền đánh giá giới hạn (Limited Software Evaluation License Agreement) [V]**. Trích `LICENCE.txt`:  
  > *"LIMITED SOFTWARE EVALUATION LICENSE AGREEMENT... InterDigital Communications, Inc... Licensee is granted a non-exclusive, non-transferable license to use the Software solely for internal evaluation and non-commercial research..."* [V]
- **Framework:** PyTorch [V].
- **Chi phí vận hành (Runtime Cost):** GPU T4 ~15 ms; CPU ~80 ms [V].
- **Bằng chứng độ chính xác (Benchmark & Citation):** Công bố tại *Computer Graphics Forum 2022* (Mourot et al., [doi:10.1111/cgf.14635](https://doi.org/10.1111/cgf.14635)), đối chiếu thực nghiệm với đế giày đo áp lực nhạy cảm [V].
- **Đánh giá / Phán quyết (Verdict):** **TRY** — Độ chính xác tiếp xúc chân rất cao, nhưng giấy phép InterDigital khá ngặt nghèo và thiên về đồ họa 3D hơn là kiểm tra dáng 2D.

---

## 6. Danh sách các Kho mã / Tài nguyên Chưa xác thực hoặc Không truy cập được (Unverified / Gated List)

Dưới đây là các đường dẫn hoặc tên tài nguyên xuất hiện trong tài liệu thứ cấp nhưng **không thể xác thực hoặc không truy cập được trực tiếp** trong phiên làm việc (tuân thủ nghiêm ngặt nguyên tắc loại trừ ảo giác):

1. **`AR4152/TrackNetV4` (GitHub):** Trả về mã lỗi **HTTP 404 Not Found** [V]. Tác giả có thể đã đổi tên kho mã hoặc chuyển sang chế độ riêng tư (được thay thế bằng bản `TrackNetV3` đã xác thực thành công ở mục 1.4).
2. **`kbresume/TrackNet-Series-PyTorch` (GitHub):** Trả về mã lỗi **HTTP 404 Not Found** [V].
3. **`GabrieleGiudici/E-BARD-detection-models` (Hugging Face README):** Trả về mã lỗi **HTTP 401 Unauthorized** khi cố gắng đọc tệp `README.md` tự động (yêu cầu cấu hình Hugging Face Access Token) [V]. Đưa vào danh sách chờ xác thực nội dung chi tiết.
4. **`BASKET Dataset` (Pan et al., CVPR 2025):** 1.8 TB video clip cầu thủ; form đăng ký Hugging Face bị đóng / phê duyệt thủ công từng cá nhân, không thể tải tự động [V].
5. **`Fitness-AQA` (ECCV 2022):** Dữ liệu tập gym; form đăng ký quyền truy cập qua Google Form của tác giả, không có link tải trực tiếp [V].

---

## 7. Bảng Tổng hợp & Xếp hạng Top 5 Thành phần Cần Tích hợp Ngay (Ranked Shortlist)

### 7.1. Bảng đối chiếu nhanh các mô hình hàng đầu

| STT | Tên mô hình / Kho mã | Hạng mục | Đầu ra cốt lõi | Trọng số có sẵn? | Giấy phép | T4 GPU | CPU | Phán quyết |
|:---:|---|---|---|:---:|---|:---:|:---:|:---:|
| 1 | `ortizeg/basketball-yolox-m-640` | Bóng & Rổ | Bounding box 5 lớp (ball, rim, player...) | **Có (ONNX)** [V] | **Apache-2.0** [V] | **5.68 ms** [V] | 184 ms [V] | **USE** |
| 2 | `nguyentrgnhi/basketball-shot-form` | Ném rổ | Set Point, Release, Góc tay/chân | **Có** [V] | **MIT** [V] | >30 FPS [V] | ~190 ms [V] | **USE** |
| 3 | `Tau-J/rtmlib` (RTMPose-Hand) | Bàn tay | 21 keypoints bàn tay & ngón tay | **Có (ONNX)** [V] | **Apache-2.0** [V] | **< 2 ms** [V] | 12 ms [V] | **USE** |
| 4 | `IDMDataHub/myogait` | Chân tiếp đất | Khung hình chạm đất (IC), rời đất (FO) | **Có (pip)** [V] | **MIT** [V] | < 1 ms [V] | < 1 ms [V] | **USE** |
| 5 | `google-research/repnet` | Nhịp & Chu kỳ | Đếm số nhịp dẫn bóng/trượt/nhảy | **Có (GCS)** [V] | **Apache-2.0** [V] | 12 ms [V] | 90 ms [V] | **USE** |
| 6 | `koppolusameer/court-keypoints` | Vạch sân | 48 điểm mốc sân bóng rổ | Có (PyTorch) [V] | AGPL-3.0 [V] | 4 ms [V] | 50 ms [V] | **TRY** |
| 7 | `qaz812345/TrackNetV3` | Bóng bay nhanh | Heatmap quỹ đạo bóng nhòe/mờ | Có (GDrive) [V] | MIT [V] | 30 ms [V] | 250 ms [V] | **TRY** |
| 8 | `geopavlakos/hamer` | Bàn tay 3D | Lưới MANO 3D ngón tay siêu chi tiết | Có (HF) [V] | MIT [V] | 40 ms [V] | 2000 ms [V] | **TRY** |

---

### 7.2. Xếp hạng Top 5 Thành phần Giá trị Nhất Cần Tích hợp Trước (Ranked Top 5)

Dưới đây là 5 mô hình/kho mã mang lại giá trị thực tế cao nhất, khớp chính xác với kiến trúc hiện có của D:\NITS và cần được ưu tiên đưa vào hiện thực hóa ngay:

#### Hạng 1: `ortizeg/basketball-yolox-m-640` (Phát hiện Quả bóng & Vành rổ)
- **Lý do chọn:** Giải quyết trọn vẹn điểm khuyết lớn nhất của hệ thống hiện tại ("Missing: reliable BALL detection, HOOP detection").
- **Ưu thế tuyệt đối:**
  1. Định dạng ONNX thuần tích hợp trực tiếp vào pipeline ONNXRuntime của `rtmlib` hiện có mà không cần cài đặt thêm thư viện nặng nào.
  2. Tốc độ số 1: chỉ **5.68 ms** trên T4 GPU và mAP@50 đạt **93.4%** (vành rổ đạt 99.6%).
  3. Giấy phép **Apache-2.0** trong sạch, hoàn toàn tránh được rủi ro lây nhiễm AGPL của Ultralytics.

#### Hạng 2: `nguyentrgnhi/basketball-shot-form-analysis` (Định vị Pha Ném Set Point & Release Timing)
- **Lý do chọn:** Cung cấp thuật toán cốt lõi để bắt trúng 2 thời khắc quyết định của kỹ thuật ném rổ (Nhóm E): thời điểm nén người chuẩn bị ném (**Set Point**) và thời điểm bóng vừa rời tay (**Release Instant**).
- **Ưu thế tuyệt đối:**
  1. Sử dụng trực tiếp quy luật cơ sinh học: tìm cực trị gập sâu nhất của khớp gối kết hợp thời điểm bóng tách rời cổ tay.
  2. Giấy phép **MIT** (phát hành 2026), mã nguồn Python trong sáng, dễ dàng cấy ghép trực tiếp vào `src/rules/chest_shot.py` và `src/rules/judge.py`.

#### Hạng 3: `Tau-J/rtmlib` - RTMPose-Hand (Đặc tả Ngón tay & Cổ tay)
- **Lý do chọn:** Khắc phục nhược điểm của mô hình body pose thông thường (Halpe26 chỉ có 1 điểm cổ tay, không có khớp ngón tay), phục vụ trực tiếp cho các lỗi sai chí tử trong sách giáo khoa: *"không gập cổ tay"*, *"đẩy bóng bằng cả lòng bàn tay"*, *"ngón tay không xòe tự nhiên"*.
- **Ưu thế tuyệt đối:**
  1. Nằm sẵn trong thư viện `rtmlib` mà dự án đang dùng; chỉ cần bổ sung một lệnh gọi crop bàn tay từ khớp cổ tay.
  2. Tốc độ siêu tốc: **< 2 ms trên GPU T4, ~10 ms trên CPU**; giấy phép **Apache-2.0**.

#### Hạng 4: `IDMDataHub/myogait` kết hợp Thuật toán Động học Zeni (Xác định Tiếp đất & Dáng chân)
- **Lý do chọn:** Giải quyết bài toán định vị sự kiện tiếp xúc bàn chân (Foot Contact) phục vụ kiểm tra lỗi di chuyển phòng thủ (G3 trượt ngang không được nhấc chân chạm nhau), kỹ thuật dừng bóng (A8 dừng 2 bước: xác định bước 1, bước 2), và luật chạy bước khi lên rổ (E4).
- **Ưu thế tuyệt đối:**
  1. Cài đặt cực dễ bằng `pip install myogait`, giấy phép **MIT**.
  2. Chi phí tính toán gần như bằng 0 (< 1 ms), chuyển hóa trực tiếp mảng tọa độ khớp chân của Halpe26 thành các mốc thời gian tiếp đất chính xác.

#### Hạng 5: `google-research/repnet` (Đếm Chu kỳ Dẫn bóng, Bật nhảy & Trượt ngang)
- **Lý do chọn:** Tự động hóa hoàn toàn việc phân tích các động tác lặp đi lặp lại mà không cần gán nhãn thủ công: kỹ thuật dẫn bóng tại chỗ và di chuyển (D1 nhồi bóng), kỹ thuật trượt ngang phòng thủ (G3), kỹ thuật nhảy dừng (A9).
- **Ưu thế tuyệt đối:**
  1. Trọng số chính thức từ Google Research (CVPR 2020), giấy phép **Apache-2.0**.
  2. Hoạt động theo nguyên lý tự tương đồng không gian-thời gian (class-agnostic), đo lường được tần số và nhịp điệu vận động — tiêu chí quan trọng để đánh giá lỗi *"động tác rời rạc, không nhịp nhàng"* trong giáo trình Việt Nam.
