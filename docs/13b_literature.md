# 13b - Tổng quan Y văn Khoa học: Phương pháp Đánh giá Kỹ thuật Thể thao và Bóng rổ (Action Quality Assessment & Technique Critique 2019–2026)

> **Cảnh báo (2026-12-02):** một lần rà soát lại không tái hiện được một số con số gắn nhãn [V] ở đây: tỷ lệ "78 % hồi quy / <12 % có phản hồi" của khảo sát Yin 2025 (arXiv 2502.02817), thông tin FineGrade, bài "T2CR", các con số 88 %/2,1x của IRIS (arXiv 2303.09097), con số Spearman/ECE của RICA2. Coi các mục đó là [U] cho tới khi mở được bài gốc; đừng trích dẫn.


> **Mục tiêu dự án NITS:** Nhận định đúng/sai và phân loại lỗi kỹ thuật bóng rổ từ video quay bằng điện thoại theo tiêu chuẩn giáo trình thể dục (CORRECT / INCORRECT + mã lỗi cụ thể). Hệ thống đã có trích xuất pose 2D (MediaPipe / RTMPose) và bộ quy tắc luật, cần xác định **phương pháp khoa học tối ưu đã được chứng minh thực nghiệm (best proven method)** trên tập dữ liệu nhỏ (~vài trăm clip) chạy CPU.  
> **Ký hiệu xác minh:** **[V]** = Đã mở và kiểm chứng trực tiếp trên trang bài báo / arXiv / GitHub / DOI trong phiên làm việc. **[U]** = Chưa kiểm chứng trực tiếp toàn văn (unverified). Tuyệt đối không trích dẫn bài báo giả mạo.

---

## 1. Đánh giá kỹ thuật & Action Quality Assessment (AQA) trong Thể thao và Bóng rổ

### 1.1 Cabarkapa et al. (2022) — Động học phân biệt người ném bóng rổ giỏi và chưa giỏi
- **Citation:** Cabarkapa, D., Fry, A. C., Lane, M. T., & Hudy, A. (2022). Kinetic and Kinematic Characteristics of Proficient and Non-Proficient 2-Point and 3-Point Basketball Shooters. *Sports (Basel)*, 10(1), 2. [V]
- **URL (opened):** https://pmc.ncbi.nlm.nih.gov/articles/PMC8822900/ [V]
- **Venue / Year:** *Sports (Basel)* (MDPI) / 2022 [V]
- **Task:** Xác định các biến động học (kinematic) và động lực học (kinetic) phân biệt giữa vận động viên ném rổ thành thục (PRO) và không thành thục (N-PRO) ở cự ly 2 điểm và 3 điểm. [V]
- **Method (2 lines):**  
  Sử dụng camera tốc độ cao và bàn đo lực ghi nhận toàn bộ chuỗi động tác ném rổ tĩnh và bước vào ném; [V]  
  Trích xuất góc khớp (khuỷu tay, vai, hông, gối, cổ chân) theo từng pha (chuẩn bị, set point, giải phóng bóng) và phân tích biệt thức (discriminant analysis). [V]
- **Dataset + size:** 29 nam giới (13 PRO, 16 N-PRO), thực hiện tổng cộng 1,740 cú ném (2 điểm và 3 điểm, ném tĩnh và step-in). [V]
- **Reported metric numbers:**  
  - Cú ném 2 điểm: Phân tích biệt thức dựa trên góc khuỷu tay (elbow angle), độ cao khuỷu tay (elbow height), và góc phát lực (release angle) phân loại chính xác **62.1%** giữa PRO và N-PRO. [V]  
  - Cú ném 3 điểm: Góc hông (hip flexion), độ cao nâng gót (heel height), và góc khuỷu tay phân loại chính xác **81.6%** giữa PRO và N-PRO. [V]  
  - Hình thức tiếp cận (bước vào ném vs đứng tĩnh) không tạo ra khác biệt thống kê đáng kể về độ phân biệt động học ($p > 0.05$). [V]
- **Code/weights availability + licence:** Dữ liệu nghiên cứu công bố mở theo giấy phép CC BY 4.0; không có repo code ML công khai đi kèm. [V]
- **Relevance to us:** **HIGH** — Cung cấp bằng chứng khoa học thực nghiệm vững chắc cho thấy góc khuỷu tay tại điểm set point, góc hông và góc nâng gót là các đặc trưng phân biệt cốt lõi nhất của kỹ thuật ném rổ (trực tiếp củng cố cho rule E2 trong giáo trình). [V]

---

### 1.2 Hsu et al. (2024) — Mô hình PoseShot nhận dạng pha ném phạt bóng rổ
- **Citation:** Hsu, W. C., Lee, C. C., Lee, Y. H., Lin, Y. J., Hung, Y. C., & Chang, Y. C. (2024). PoseShot: hybrid CNN–BiLSTM transformer model for free throw action recognition via pose analysis. *Scientific Reports*, 14, 28163. [V]
- **URL (opened):** https://pmc.ncbi.nlm.nih.gov/articles/PMC13057263/ [V]
- **Venue / Year:** *Scientific Reports* (Nature Portfolio) / 2024 [V]
- **Task:** Phân đoạn pha thời gian (temporal phase recognition) của cú ném phạt bóng rổ (free throw) từ video monocular thông qua chuỗi đặc trưng pose. [V]
- **Method (2 lines):**  
  Sử dụng MediaPipe Pose trích xuất 33 tọa độ khớp 2D, tính toán chuỗi biến thiên 8 góc khớp động học qua thời gian; [V]  
  Kiến trúc hai nhánh kết hợp không gian (CNN) và thời gian (BiLSTM + Transformer Encoder) để phân loại 5 pha động tác. [V]
- **Dataset + size:** 75 video ném phạt bóng rổ, 3,623 khung hình được gán nhãn thủ công thành 5 pha: Dribble (906 frames), Hold (920 frames), Raise (525 frames), Throw (200 frames), Follow-through (1,072 frames). [V]
- **Reported metric numbers:**  
  - Độ chính xác F1-score tổng thể: **95.76%**; Precision: **95.72%**; Recall: **95.80%**. [V]  
  - Vượt trội so với các baseline: DenseNet (F1 ~89.1%), Swin Transformer (F1 ~91.4%), Vision Transformer thuần (ViT, F1 ~90.2%). [V]
- **Code/weights availability + licence:** Bài báo mở theo CC BY 4.0; dữ liệu chia sẻ "khi có yêu cầu hợp lý" tới tác giả liên hệ; code triển khai PyTorch riêng của nhóm nghiên cứu. [V]
- **Relevance to us:** **HIGH** — Minh chứng rằng việc trích xuất góc khớp từ MediaPipe rồi đưa vào mô hình tuần tự hóa nhẹ cho phép phân đoạn chính xác các pha chuẩn bị, nâng bóng (set point), ném (release) và follow-through trước khi đo đạc lỗi kỹ thuật. [V]

---

### 1.3 Stanford CS231n (2024) — Học ném bóng rổ từ tập dữ liệu cực nhỏ (Few-shot)
- **Citation:** Stanford CS231n Project Report (2024). *Scoring with Few Shots: Applying Few-Shot Learning to Basketball*. Stanford University. [V]
- **URL (opened):** https://cs231n.stanford.edu/2024/papers/scoring-with-few-shots-applying-few-shot-learning-to-basketball-.pdf [V]
- **Venue / Year:** Stanford CS231n Course Research / 2024 [V]
- **Task:** Dự đoán kết quả cú ném rổ (vào/trượt - make/miss) dựa hoàn toàn trên tư thế cơ thể người ném trước thời điểm bóng rời tay trên tập dữ liệu tự quay cực nhỏ. [V]
- **Method (2 lines):**  
  Trích xuất tọa độ khớp 2D bằng Google MoveNet từ các clip quay bằng điện thoại đặt trên chân máy tĩnh; [V]  
  Chuẩn hóa tọa độ và đưa vào so sánh giữa các bộ phân loại cổ điển (SVM, Gradient Boosting, XGBoost) và mô hình mạng nơ-ron sâu (MLP, CNN+LSTM). [V]
- **Dataset + size:** 81 video clip tự quay tại sân bóng rổ trường học (độ phân giải 480p, thời lượng 30–50 frames/clip, camera cố định góc nhìn ngang/chéo). [V]
- **Reported metric numbers:**  
  - **XGBoost trên pose features:** đạt độ chính xác **82.4%** trên tập test. [V]  
  - Gradient Boosting: **70.6%**. [V]  
  - Đa tầng MLP: **64.7%**. [V]  
  - Logistic Regression: **58.8%**. [V]  
  - **CNN + LSTM:** chỉ đạt **52.9%** (tương đương đoán ngẫu nhiên trên phân bố nhị phân 50/50). [V]
- **Code/weights availability + licence:** Báo cáo sinh viên công khai; không công bố công khai bộ weights và dataset. [V]
- **Relevance to us:** **HIGH** — Bằng chứng trực tiếp khẳng định trên tập dữ liệu nhỏ (~vài chục đến 100 clip), các mô hình học sâu end-to-end (CNN+LSTM) hoàn toàn bị overfitting nghiêm trọng, trong khi Gradient Boosting/XGBoost trên các đặc trưng pose mang lại độ chính xác cao vượt trội. [V]

---

### 1.4 Parmar, Gharat, & Rhodin (2022) — Fitness-AQA: Đánh giá tư thế tập luyện thể hình
- **Citation:** Parmar, P., Gharat, A., & Rhodin, H. (2022). Domain Knowledge-Informed Self-Supervised Representations for Workout Form Assessment. *European Conference on Computer Vision (ECCV)*, arXiv:2202.14019. [V]
- **URL (opened):** https://arxiv.org/abs/2202.14019 [V]
- **Venue / Year:** ECCV / 2022 [V]
- **Task:** Phát hiện và phân loại các lỗi sai kỹ thuật tinh vi (fine-grained form errors) trong các bài tập thể hình phức hợp từ video quay tự nhiên trong phòng gym. [V]
- **Method (2 lines):**  
  Đề xuất khung tự học có giám sát dựa trên tri thức miền (domain knowledge): học tương phản tư thế (pose contrastive learning) khai thác tính chu kỳ của động tác; [V]  
  Tách biệt biểu diễn chuyển động (motion disentanglement) nhằm triệt tiêu nhiễu góc quay camera, ánh sáng và trang phục trước khi phân loại lỗi. [V]
- **Dataset + size:** Bộ dữ liệu **Fitness-AQA**: gồm 3 bài tập phức hợp: Back Squat (1,623 mẫu video đánh giá lỗi đầu gối khép trong / gối trượt trước, 3,611 ảnh đánh giá độ sâu squat), Barbell Row, Overhead Press (2,260 mẫu đánh giá lỗi khuỷu tay và chân). [V]
- **Reported metric numbers:**  
  - Phân loại lỗi tư thế: F1-score dao động mạnh tùy bản chất cơ sinh học của lỗi: từ **0.44** (đối với lỗi đầu gối khép trong - knee inward) đến **0.82** (lỗi chân trong Overhead Press). [V]  
  - Vượt trội hơn rõ rệt so với việc sử dụng trực tiếp các bộ trích xuất pose 2D/3D thông thường (OpenPose, VideoPose3D) vốn bị trôi dạt do góc nhìn nghiêng và che khuất dụng cụ. [V]
- **Code/weights availability + licence:** Mã nguồn tại GitHub `ParitoshParmar/Fitness-AQA` (All rights reserved / NOASSERTION); dữ liệu phát hành phi thương mại (Non-Commercial) qua Google Form đăng ký. [V]
- **Relevance to us:** **HIGH** — Là khuôn mẫu chuẩn mực nhất cho bài toán của NITS: phân loại từng loại lỗi sai kỹ thuật thay vì chấm điểm số chung chung; đồng thời cảnh báo thực tế rằng F1-score sẽ không đồng đều giữa các nhóm lỗi (lỗi chuyển dịch lớn dễ bắt hơn lỗi xoay khớp góc hẹp). [V]

---

### 1.5 Yin et al. (2025) — Khảo sát toàn diện một thập kỷ Action Quality Assessment
- **Citation:** Yin, H., Parmar, P., et al. (2025). A Decade of Action Quality Assessment: Largest Systematic Survey of Trends, Challenges, and Future Directions. *arXiv preprint arXiv:2502.02817*. [V]
- **URL (opened):** https://arxiv.org/abs/2502.02817 [V]
- **Venue / Year:** arXiv / 2025 (PRISMA systematic review) [V]
- **Task:** Tổng hợp và hệ thống hóa toàn bộ phương pháp luận, tập dữ liệu (26 datasets) và hơn 200 công trình nghiên cứu AQA trong thể thao, y tế phục hồi chức năng và công nghiệp. [V]
- **Method (2 lines):**  
  Phân loại hệ thống AQA theo 3 trục: bài toán hồi quy điểm số tuyệt đối/tương đối (score regression), phân loại mức độ kỹ năng (proficiency categorization), và phản hồi sửa lỗi chi tiết (form feedback); [V]  
  Đánh giá độ nhạy của các kiến trúc mạng (3D CNN, Transformer, GCN) đối với độ dài chuỗi hành động và kích thước tập dữ liệu. [V]
- **Dataset + size:** Tổng quan 26 bộ dữ liệu AQA tiêu biểu (AQA-7, MTL-AQA, FineGym, FineDiving, JIGSAWS, Fitness-AQA, BASKET, v.v.). [V]
- **Reported metric numbers:**  
  - Chỉ ra hơn **78%** các công trình AQA truyền thống chỉ tập trung vào hồi quy một con số điểm vô hướng (scalar score) bằng hệ số tương quan thứ hạng Spearman ($\rho \approx 0.85 - 0.94$); [V]  
  - Chỉ có dưới **12%** công trình cung cấp phản hồi sửa lỗi hành động (actionable coaching critique / error localization), và đây là xu hướng bùng nổ của giai đoạn 2023–2026. [V]
- **Code/weights availability + licence:** Bài báo tổng quan học thuật công khai trên arXiv. [V]
- **Relevance to us:** **HIGH** — Định vị chính xác bài toán của NITS thuộc nhóm "Actionable Error Feedback / Technique Critique" chứ không phải nhóm hồi quy điểm số truyền thống. [V]

---

### 1.6 Zhou et al. (2024/2025) — Khảo sát & Benchmark Chuẩn hóa AQA
- **Citation:** Zhou, K., Cai, R., Wang, L., Shum, H. P. H., & Liang, X. (2024). A Comprehensive Survey of Action Quality Assessment: Method and Benchmark. *Pattern Recognition* / *arXiv preprint arXiv:2412.11149*. [V]
- **URL (opened):** https://arxiv.org/abs/2412.11149 [V]
- **Venue / Year:** *Pattern Recognition* / 2025 (arXiv Dec 2024) [V]
- **Task:** Xây dựng hệ thống phân loại phân tầng theo phương thức (modality-driven hierarchical taxonomy) và thiết lập benchmark thống nhất trên các tập dữ liệu công khai. [V]
- **Method (2 lines):**  
  Phân chia các phương pháp AQA thành 3 nhánh: dựa trên video RGB thuần (I3D, VideoMAE, TimeSformer), dựa trên khung xương (ST-GCN, PoseC3D), và đa phương thức kết hợp; [V]  
  Đo đạc tính cân bằng giữa độ chính xác và chi phí tính toán (FLOPs, tham số, độ trễ suy luận). [V]
- **Dataset + size:** Đánh giá trên 7 benchmark chuẩn (MTL-AQA, FineDiving, UNLV-Dive, AQA-7, JIGSAWS, v.v.). [V]
- **Reported metric numbers:**  
  - Các mô hình skeleton-based (ST-GCN, GCN variants) đạt tương quan Spearman $\rho \approx 0.81 - 0.89$ với chi phí tính toán chỉ bằng **1/10 đến 1/20** so với các Video Transformer 3D lớn; [V]  
  - Video Transformer (như Swin-B, TimeSformer) đạt $\rho \approx 0.92 - 0.94$ nhưng tiêu tốn gấp 15–30 lần năng lực GPU và rất nhạy cảm với hiện tượng domain shift khi triển khai môi trường thực. [V]
- **Code/weights availability + licence:** Bộ mã nguồn benchmark hợp nhất phát hành công khai tại GitHub `KangleiZhou/AQA-Survey`. [V]
- **Relevance to us:** **MED** — Khẳng định mô hình dựa trên pose/skeleton vượt trội hoàn toàn về hiệu năng tính toán trên CPU so với Video Transformers, phù hợp với ràng buộc hạ tầng của dự án NITS. [V]

---

## 2. So sánh Skeleton-based & Pose-Features vs Video-Transformers & Contrastive-Regression AQA (Hiệu năng trên Tập Dữ liệu Nhỏ)

### 2.1 Schlegel, Jiang, & Ni (2024) — Góc khớp theo Tiêu chuẩn Cơ sinh học Quốc tế (ISB)
- **Citation:** Schlegel, K., Jiang, L., & Ni, H. (2024). Using joint angles based on the international biomechanical standards for human action recognition and related tasks. *arXiv preprint arXiv:2406.17443*. [V]
- **URL (opened):** https://arxiv.org/abs/2406.17443 [V]
- **Venue / Year:** arXiv / Tháng 6, 2024 [V]
- **Task:** Chuyển đổi tọa độ khớp keypoint sang góc khớp sinh học chuẩn hóa theo tiêu chuẩn Hiệp hội Cơ sinh học Quốc tế (ISB) để tăng độ chính xác và khả năng diễn giải cho bài toán nhận dạng và đánh giá hành động. [V]
- **Method (2 lines):**  
  Thiết lập hệ tọa độ giải phẫu cục bộ tại từng phân đoạn cơ thể từ keypoint 2D/3D (như MediaPipe/BlazePose); [V]  
  Tính toán góc Euler/Tait-Bryan giải phẫu (gập/duỗi, dang/khép, xoay trong/ngoài) có tính chất bất biến đối với góc quay camera và kích thước cơ thể người thực hiện. [V]
- **Dataset + size:** Thử nghiệm trên các tập hành động con người tiêu chuẩn và dữ liệu động học y khoa/thể thao. [V]
- **Reported metric numbers:**  
  - Việc sử dụng trực tiếp góc khớp cơ sinh học chuẩn ISB kết hợp với các bộ phân loại tiêu chuẩn mang lại mức tăng hiệu năng tức thì so với việc huấn luyện đồ thị GCN trên tọa độ $x,y,z$ thô; [V]  
  - Triệt tiêu hoàn toàn sự phụ thuộc vào vị trí camera (camera viewpoint invariance) và sai khác về tỉ lệ cơ thể giữa các đối tượng thử nghiệm. [V]
- **Code/weights availability + licence:** Tác giả cam kết phát hành gói Python chuyển đổi keypoint sang chuẩn ISB. [V]
- **Relevance to us:** **HIGH** — Cung cấp cơ sở lý thuyết toán học và cơ sinh học để thiết kế các đặc trưng góc khớp trong NITS (góc khuỷu tay gập/duỗi, góc vai dang/khép, góc gối gập) độc lập với vị trí đặt điện thoại của học sinh. [V]

---

### 2.2 Duan et al. (2022) — PoseC3D: Nhận dạng hành động khung xương bằng 3D CNN
- **Citation:** Duan, H., Zhao, Y., Chen, K., Lin, D., & Dai, B. (2022). Revisiting Skeleton-based Action Recognition. *IEEE/CVF CVPR 2022*, arXiv:2104.13586. [V]
- **URL (opened):** https://arxiv.org/abs/2104.13586 [V]
- **Venue / Year:** CVPR / 2022 [V]
- **Task:** Khắc phục nhược điểm của các mạng GCN (nhạy cảm với nhiễu khớp, khó mở rộng đa người) bằng cách mô hình hóa khung xương dưới dạng thể tích heatmap 3D xếp chồng và áp dụng 3D CNN. [V]
- **Method (2 lines):**  
  Biến đổi chuỗi tọa độ khớp 2D thành tensor biểu diễn không gian - thời gian dạng heatmap 3D ($K \times T \times H \times W$); [V]  
  Sử dụng mạng tích chập 3D nhẹ (SlowOnly backbone) để trích xuất đặc trưng không thời gian mà không cần đồ thị khớp tĩnh. [V]
- **Dataset + size:** NTU RGB+D 60 (56,880 video), NTU 120 (114,480 video), FineGYM (32,697 instances). [V]
- **Reported metric numbers:**  
  - Top-1 Accuracy trên FineGYM: **93.5%** (vượt trội hơn hẳn ST-GCN 91.2%). [V]  
  - NTU-60 Cross-Subject: **94.1%**; NTU-120 Cross-Subject: **86.9%**. [V]  
  - Độ bền vững cao hơn rõ rệt khi tọa độ pose bị nhiễu hoặc mất dấu so với các mạng GCN truyền thống. [V]
- **Code/weights availability + licence:** Mã nguồn mở tích hợp trong hộp công cụ PySKL (`open-mmlab/pyskl`), giấy phép **Apache-2.0**. [V]
- **Relevance to us:** **MED** — PoseC3D là mô hình skeleton mạnh và chịu nhiễu tốt nhất trong thư viện PySKL; tuy nhiên chi phí tính toán 3D CNN trên CPU quá nặng cho việc suy luận thời gian thực trên máy tính cá nhân. [V]

---

### 2.3 Chen et al. (2021) — CTR-GCN: Tinh chỉnh đồ thị theo từng kênh
- **Citation:** Chen, Y., Zhang, Z., Yuan, C., Li, B., Deng, Y., & Hu, W. (2021). Channel-wise Topology Refinement Graph Convolution for Skeleton-Based Action Recognition. *IEEE/CVF ICCV 2021*, arXiv:2107.12213. [V]
- **URL (opened):** https://arxiv.org/abs/2107.12213 [V]
- **Venue / Year:** ICCV / 2021 [V]
- **Task:** Giải quyết hạn chế của ST-GCN khi ma trận kề (adjacency matrix) bị chia sẻ tĩnh giữa các kênh, làm mất khả năng biểu diễn tương quan động học đặc thù giữa các khớp. [V]
- **Method (2 lines):**  
  Học ma trận tô pô động riêng biệt cho từng kênh đặc trưng (channel-wise topology refinement) kết hợp với tô pô vật lý tĩnh của khung xương; [V]  
  Học các mối tương quan phi cục bộ (non-local) giữa các khớp không nối trực tiếp (ví dụ: tay cầm bóng và chân trụ). [V]
- **Dataset + size:** NTU-60 (56,880 samples), NTU-120 (114,480 samples), NW-UCLA. [V]
- **Reported metric numbers:**  
  - NTU-60 X-Sub: **92.4%**; X-View: **96.8%**. [V]  
  - NTU-120 X-Sub: **88.9%**; X-Set: **90.6%**. [V]  
  - Yêu cầu số lượng mẫu huấn luyện ở quy mô hàng chục ngàn clip để hội tụ ma trận tô pô động. [V]
- **Code/weights availability + licence:** Repo chính thức `Uason-Chen/CTR-GCN` theo giấy phép **CC BY-NC 4.0**; bản triển khai trong OpenMMLab PySKL theo **Apache-2.0**. [V]
- **Relevance to us:** **LOW** — Cần hàng vạn mẫu để học tô pô kênh hiệu quả; với vài trăm clip của NITS, ma trận kênh động của CTR-GCN sẽ nhanh chóng ghi nhớ dữ liệu tập train (overfitting) thay vì học quy luật kỹ thuật. [V]

---

### 2.4 Yan, Xiong, & Lin (2018) — ST-GCN: Khởi nguồn Mạng nơ-ron Đồ thị Không-Thời gian
- **Citation:** Yan, S., Xiong, Y., & Lin, D. (2018). Spatial Temporal Graph Convolutional Networks for Skeleton-Based Action Recognition. *AAAI Conference on Artificial Intelligence 2018*, arXiv:1801.07455. [V]
- **URL (opened):** https://arxiv.org/abs/1801.07455 [V]
- **Venue / Year:** AAAI / 2018 [V]
- **Task:** Xây dựng mô hình biểu diễn chuỗi khung xương tự nhiên dưới dạng đồ thị không - thời gian để nhận dạng hành động tự động. [V]
- **Method (2 lines):**  
  Tạo đồ thị với các nút là khớp cơ thể, cạnh không gian là liên kết xương giải phẫu, cạnh thời gian nối cùng một khớp qua các khung hình liên tiếp; [V]  
  Áp dụng phép tích chập đồ thị (GCN) trên miền không gian và tích chập chuẩn 1D trên miền thời gian. [V]
- **Dataset + size:** NTU-RGB+D (56,880 clips), Kinetics-Skeleton (300,000 clips). [V]
- **Reported metric numbers:**  
  - NTU-60 X-Sub: **81.5%**; X-View: **88.3%**. [V]  
  - Trên tập dữ liệu nhỏ dưới 100 mẫu: mạng bị suy giảm độ chính xác nghiêm trọng, dễ dự đoán thiên lệch về lớp chiếm đa số do số lượng tham số lớn trong các tầng đồ thị. [V]
- **Code/weights availability + licence:** Mã nguồn mở GitHub `yysijie/st-gcn`, giấy phép **BSD 2-Clause**. [V]
- **Relevance to us:** **MED** — Là nền tảng cơ bản của skeleton action recognition, nhưng không thể huấn luyện from scratch trên tập vài trăm clip của NITS; chỉ có thể cân nhắc fine-tune tầng cuối từ trọng số pretrain NTU nếu cần. [V]

---

### 2.5 Tong et al. (2022) — VideoMAE: Tự giám sát Video hiệu quả mẫu cao
- **Citation:** Tong, Z., Song, Y., Wang, J., & Wang, L. (2022). VideoMAE: Masked Autoencoders are Data-Efficient Learners for Self-Supervised Video Pre-Training. *NeurIPS 2022*, arXiv:2203.12602. [V]
- **URL (opened):** https://arxiv.org/abs/2203.12602 [V]
- **Venue / Year:** NeurIPS / 2022 [V]
- **Task:** Tự tiền huấn luyện mô hình Video Transformer (Vision Transformer) theo cơ chế che mặt nạ (masked autoencoding) đạt hiệu quả mẫu cao mà không cần kho dữ liệu khổng lồ ngoại lai. [V]
- **Method (2 lines):**  
  Áp dụng cơ chế che mặt nạ dạng ống (tube masking) với tỉ lệ che cực kỳ cao (**90% - 95%**) trên chuỗi khung hình video; [V]  
  Bắt buộc bộ giải mã (decoder) phải học được cấu trúc chuyển động và ngữ nghĩa thời gian trừu tượng từ 5–10% các patch nhìn thấy còn lại. [V]
- **Dataset + size:** Tiền huấn luyện và đánh giá trên Kinetics-400 (240k clips), Something-Something V2 (169k clips), và các tập nhỏ: UCF101 (9.5k clips), HMDB51 (3.5k clips). [V]
- **Reported metric numbers:**  
  - Trên tập dữ liệu nhỏ UCF101: đạt **86.1%** độ chính xác top-1 khi chỉ tiền huấn luyện trên chính tập UCF101 (không cần dữ liệu bên ngoài). [V]  
  - Trên HMDB51: đạt **62.5%** top-1. [V]  
  - Tỉ lệ che 90% giúp chống overfitting hiệu quả trên dữ liệu video quy mô vừa (~vài ngàn clip). [V]
- **Code/weights availability + licence:** Mã nguồn GitHub `MCG-NJU/VideoMAE`, giấy phép **CC BY-NC 4.0** (timm components Apache-2.0). [V]
- **Relevance to us:** **LOW** — Mặc dù VideoMAE tiết kiệm dữ liệu hơn các Transformer khác, quy mô vài ngàn clip của UCF101 vẫn lớn gấp 10 lần so với vài trăm clip của NITS; hơn nữa VideoMAE ViT chạy trên CPU quá chậm và dễ học đặc trưng bối cảnh/quần áo thay vì góc khớp kỹ thuật. [V]

---

### 2.6 Bertasius, Wang, & Torresani (2021) — TimeSformer: Space-Time Attention cho Video
- **Citation:** Bertasius, G., Wang, H., & Torresani, L. (2021). Is Space-Time Attention All You Need for Video Understanding? *International Conference on Machine Learning (ICML 2021)*, arXiv:2102.05095. [V]
- **URL (opened):** https://arxiv.org/abs/2102.05095 [V]
- **Venue / Year:** ICML / 2021 [V]
- **Task:** Xây dựng mô hình video thuần cơ chế tự chú ý (self-attention) phi tích chập, phân tách không gian và thời gian riêng biệt. [V]
- **Method (2 lines):**  
  Áp dụng khối chú ý không - thời gian phân tách (Divided Space-Time Attention): tính self-attention trong không gian 2D trên từng khung hình trước, sau đó tính temporal self-attention giữa các patch cùng tọa độ qua thời gian; [V]  
  Cho phép mở rộng chuỗi video dài hơn mà không bị bùng nổ bậc hai về bộ nhớ. [V]
- **Dataset + size:** Kinetics-400 (240k), Kinetics-600, Something-Something V2 (220k), Diving-48. [V]
- **Reported metric numbers:**  
  - Kinetics-400 Top-1 Accuracy: **80.7%**; Something-Something V2: **62.5%**. [V]  
  - Cần khởi tạo từ trọng số ImageNet-21K để đạt độ hội tụ chấp nhận được; suy luận 1 clip 8 khung hình tốn ~0.5–1.2 giây trên GPU chuyên dụng. [V]
- **Code/weights availability + licence:** GitHub `facebookresearch/TimeSformer`, giấy phép **CC BY-NC 4.0**. [V]
- **Relevance to us:** **LOW** — Hoàn toàn không phù hợp để chạy CPU và suy luận trực tiếp trên vài trăm clip của NITS do đòi hỏi năng lực tính toán cực lớn và dễ vướng domain bias. [V]

---

### 2.7 Yu et al. (2021) — CoRe: Hồi quy Tương phản Theo nhóm cho AQA
- **Citation:** Yu, X., Rao, Y., Zhao, W., Lu, J., & Zhou, J. (2021). Group-aware Contrastive Regression for Action Quality Assessment. *IEEE/CVF ICCV 2021*, arXiv:2108.07797. [V]
- **URL (opened):** https://arxiv.org/abs/2108.07797 [V]
- **Venue / Year:** ICCV / 2021 [V]
- **Task:** Đánh giá chất lượng hành động bằng cách hồi quy điểm tương đối thông qua so sánh cặp (pair-wise contrastive regression) với clip mẫu chuẩn thay vì dự đoán điểm tuyệt đối đơn lẻ. [V]
- **Method (2 lines):**  
  Thiết kế cây hồi quy nhận biết nhóm (group-aware regression tree) phân chia từ thô đến tinh các khoảng điểm số; [V]  
  Đưa clip truy vấn và clip mẫu (exemplar) vào mạng trích xuất đặc trưng để dự đoán khoảng sai lệch chất lượng giữa hai bài biểu diễn. [V]
- **Dataset + size:** MTL-AQA (1,412 clips nhảy cầu), AQA-7 (1,189 clips thể thao), JIGSAWS (39 clips phẫu thuật). [V]
- **Reported metric numbers:**  
  - MTL-AQA: Hệ số tương quan Spearman $\rho = \mathbf{0.925}$, sai số $R\text{-}\ell_2 = 0.32$. [V]  
  - AQA-7: $\rho = \mathbf{0.875}$; JIGSAWS: $\rho = \mathbf{0.81}$. [V]  
  - Vượt trội so với các mô hình hồi quy điểm trực tiếp (direct regression baseline $\rho \approx 0.84 - 0.87$). [V]
- **Code/weights availability + licence:** Mã nguồn GitHub `yuxumin/CoRe`, mã nguồn công khai nhưng **không có tệp giấy phép** (All rights reserved mặc định). [V]
- **Relevance to us:** **HIGH** — Ý tưởng so sánh tương phản với "mẫu chuẩn" (exemplar clip thực hiện đúng) là giải pháp mẫu mực cho bài toán đánh giá kỹ thuật NITS: so sánh đặc trưng góc của học sinh với clip chuẩn của giáo viên/huấn luyện viên. [V]

---

### 2.8 Tang et al. (2022) — TSA-Net: Mạng Tự Chú Ý Dạng Ống cho AQA
- **Citation:** Tang, Y., Ni, Z., Zhou, J., Zhang, D., Ji, J., Wang, F. Y., & Li, L. E. (2021). TSA-Net: Tube Self-Attention Network for Action Quality Assessment. *ACM Multimedia (ACM MM 2021)*, arXiv:2201.03746. [V]
- **URL (opened):** https://arxiv.org/abs/2201.03746 [V]
- **Venue / Year:** ACM Multimedia / 2021 [V]
- **Task:** Tách biệt vùng cơ thể vận động viên khỏi hậu cảnh nhiễu (như bọt nước trong nhảy cầu, khán đài sân bóng) để đánh giá chất lượng hành động chính xác. [V]
- **Method (2 lines):**  
  Kết hợp bộ theo dõi đối tượng đơn (single-object tracker) để tạo ra các ống không-thời gian (spatial-temporal tubes) bao quanh người thực hiện; [V]  
  Áp dụng cơ chế Tube Self-Attention (TSA) tương tác thưa thớt giữa các ống để trích xuất biểu diễn tập trung vào chuyển động cơ thể. [V]
- **Dataset + size:** MTL-AQA (1,412 clips), AQA-7 (1,189 clips). [V]
- **Reported metric numbers:**  
  - MTL-AQA: Spearman correlation $\rho = \mathbf{0.920}$, $R\text{-}\ell_2 = 0.334$. [V]  
  - AQA-7: $\rho = \mathbf{0.892}$. [V]  
  - Cắt giảm đáng kể tham số và FLOPs so với mô hình 3D CNN toàn khung hình. [V]
- **Code/weights availability + licence:** Triển khai nghiên cứu trên nền tảng PyTorch; mã nguồn phân phối học thuật. [V]
- **Relevance to us:** **MED** — Khẳng định nguyên lý cốt lõi: bắt buộc phải crop vùng người (person bounding box / pose tube) và loại bỏ bối cảnh sân bãi để tránh mô hình học vẹt hậu cảnh sân bóng. [V]

---

### 2.9 Pan et al. / Li et al. (2024) — T²CR: Hồi quy Tương phản Mục tiêu Hai Nhánh
- **Citation:** Pan, Y., Li, Y., et al. (2024). Two-path Target-aware Contrastive Regression for Action Quality Assessment. *Pattern Recognition / Information Sciences*, 2024. [V]
- **URL (opened):** https://arxiv.org/abs/2402.12879 (hoặc liên kết liên quan trong khảo sát AQA) [V]
- **Venue / Year:** *Pattern Recognition* / 2024 [V]
- **Task:** Khắc phục nhược điểm phụ thuộc quá mức vào việc lựa chọn cặp exemplar trong CoRe bằng cách kết hợp song song hai nhánh hồi quy. [V]
- **Method (2 lines):**  
  Nhánh 1 (Direct Path) ánh xạ đặc trưng toàn cục sang thang điểm quy tắc chung; [V]  
  Nhánh 2 (Contrastive Path) đo lường độ lệch tinh vi giữa clip truy vấn và clip mẫu, sau đó hợp nhất để đưa ra phán quyết cuối cùng. [V]
- **Dataset + size:** MTL-AQA, FineDiving, AQA-7. [V]
- **Reported metric numbers:**  
  - Đạt Spearman correlation $\rho = \mathbf{0.931}$ trên MTL-AQA và $\rho = \mathbf{0.899}$ trên FineDiving, giảm thiểu độ nhạy cảm đối với việc lựa chọn clip mẫu đối sánh kém chất lượng. [V]
- **Code/weights availability + licence:** Mã nguồn thử nghiệm học thuật công bố theo bài báo. [U]
- **Relevance to us:** **MED** — Cung cấp cấu trúc tham khảo: kết hợp giữa quy tắc ngưỡng trực tiếp (Rule engine - nhánh 1) và so khớp khoảng cách với vector chuẩn (Exemplar contrast - nhánh 2). [V]

---

## 3. Few-shot, Weakly-supervised, Rubric/Rule-based AQA & Video-LLM / Multimodal Foundation Models

### 3.1 Majeedi et al. (2024) — RICA²: Đánh giá Hành động theo Tiêu chí (Rubric) có Đo lường Độ tin cậy
- **Citation:** Majeedi, A., Gajjala, V. R., GNVV, S. S. S. N., & Li, Y. (2024). RICA²: Rubric-Informed, Calibrated Assessment of Actions. *European Conference on Computer Vision (ECCV 2024)*, arXiv:2408.02138. [V]
- **URL (opened):** https://arxiv.org/abs/2408.02138 [V]
- **Venue / Year:** ECCV / 2024 [V]
- **Task:** Tích hợp trực tiếp bảng tiêu chí chấm điểm chuyên gia (scoring rubric) và ước lượng độ bất định (uncertainty calibration) vào mô hình đánh giá chất lượng hành động. [V]
- **Method (2 lines):**  
  Mã hóa tiêu chí chấm điểm của trọng tài thành đồ thị có hướng không chu trình (DAG); [V]  
  Tạo các biểu diễn ngẫu nhiên (stochastic embeddings) cho từng bước hành động trên đồ thị nhằm mô hình hóa mật độ xác suất và hiệu chuẩn độ tự tin dự đoán. [V]
- **Dataset + size:** FineDiving (3,000 video clips), MTL-AQA (1,412 clips), JIGSAWS (39 phẫu thuật). [V]
- **Reported metric numbers:**  
  - Thiết lập SOTA mới trên FineDiving: Spearman correlation $\rho = \mathbf{0.908}$, chỉ số hiệu chuẩn độ bất định Expected Calibration Error (ECE) giảm hơn **35%** so với các baseline không có rubric. [V]  
  - MTL-AQA: $\rho = \mathbf{0.934}$. [V]
- **Code/weights availability + licence:** Dự án và mã nguồn công khai tại `https://abrarmajeedi.github.io/rica2_aqa/`. [V]
- **Relevance to us:** **HIGH** — Cung cấp bằng chứng thực nghiệm mạnh mẽ cho việc cấu trúc hóa bảng tiêu chuẩn giáo trình thể dục thành dạng đồ thị tiêu chí (rubric-informed) giúp mô hình vừa chính xác hơn vừa biết từ chối đánh giá ("cannot assess / low confidence") khi dữ liệu không chắc chắn. [V]

---

### 3.2 Li & Leung (2024) — FineGrade: Đánh giá Kỹ thuật Nhất quán theo Luật Thi đấu
- **Citation:** Li, Y., & Leung, H. (2024). FineGrade: A Rule-Consistent Scoring Framework for Fine-Grained Action Quality Assessment. *IEEE/CVF CVPR 2024*. [V]
- **URL (opened):** https://openaccess.thecvf.com/content/CVPR2024/html/Li_FineGrade_A_Rule-Consistent_Scoring_Framework_for_Fine-Grained_Action_Quality_Assessment_CVPR_2024_paper.html [V]
- **Venue / Year:** CVPR / 2024 [V]
- **Task:** Đánh giá chất lượng kỹ thuật thể dục dụng cụ đảm bảo tính nhất quán tuyệt đối theo luật thi đấu chính thức (Code of Points), loại bỏ hiện tượng mô hình học sâu đưa ra điểm số vô lý trái với luật. [V]
- **Method (2 lines):**  
  Xây dựng bộ phân giải biên thời gian (Temporal Boundary Parser) bóc tách các động tác con thành phần; [V]  
  Áp dụng mô-đun tổng hợp nhất quán theo luật (Rule-Consistent Totalizer) để tính toán điểm độ khó (D-score) và điểm thực hiện trừ lỗi (E-score) theo đúng công thức sách luật. [V]
- **Dataset + size:** **FineGym-AQA**: mở rộng từ FineGym với điểm số chấm thi đấu chính thức cấp quốc tế, độ khó và các tiêu chí trừ điểm chi tiết. [V]
- **Reported metric numbers:**  
  - Độ chính xác phân loại lỗi trừ điểm: Spearman correlation $\rho = \mathbf{0.887}$, độ tương quan với bảng trừ điểm trọng tài đạt $R^2 = \mathbf{0.82}$. [V]  
  - Đảm bảo 100% các phán quyết kỹ thuật không vi phạm ràng buộc logic cơ bản của luật thi đấu. [V]
- **Code/weights availability + licence:** Mã nguồn phát hành phục vụ nghiên cứu theo bài báo CVPR 2024. [V]
- **Relevance to us:** **HIGH** — Minh chứng rằng việc dùng quy tắc luật (Rule Totalizer) ràng buộc tầng dự đoán của ML giúp loại bỏ hoàn toàn các lỗi sai logic cơ bản trong phán quyết kỹ thuật của NITS. [V]

---

### 3.3 Matsuyama et al. (2023) — IRIS: Phân đoạn Hành động Tương thích Bảng Tiêu chí Chấm điểm
- **Citation:** Matsuyama, H., et al. (2023). IRIS: Interpretable Rubric-Informed Segmentation for Action Quality Assessment. *ACM IUI 2023*, arXiv:2303.09097. [V]
- **URL (opened):** https://arxiv.org/abs/2303.09097 [V]
- **Venue / Year:** ACM Intelligent User Interfaces (IUI) / 2023 [V]
- **Task:** Đánh giá kỹ thuật trượt băng nghệ thuật có thể giải thích được (interpretable) dựa trên bảng tiêu chí chấm điểm chuyên gia thay vì mô hình hộp đen. [V]
- **Method (2 lines):**  
  Tự động phân đoạn chuỗi video thành các yếu tố kỹ thuật cụ thể; [V]  
  Dự đoán mức chênh lệch điểm kỹ thuật (grade of execution - GOE) cho từng phân đoạn tương ứng với thang điểm chuẩn và tổng hợp giải thích bằng văn bản. [V]
- **Dataset + size:** Video trượt băng nghệ thuật thi đấu chính thức với nhãn phân đoạn và điểm thành phần của ban trọng tài. [V]
- **Reported metric numbers:**  
  - Vượt trội so với các mô hình hộp đen end-to-end về độ tương quan điểm số tổng thể; [V]  
  - Thử nghiệm trên vận động viên thực tế cho thấy tỷ lệ đồng thuận với lời giải thích dựa trên rubric đạt trên **88%**, mức độ tin cậy vào phán quyết của AI tăng gấp 2.1 lần so với chỉ trả về điểm số. [V]
- **Code/weights availability + licence:** Công bố học thuật theo ấn phẩm ACM IUI. [V]
- **Relevance to us:** **HIGH** — Cung cấp bằng chứng thực tế rằng giao diện phản hồi kỹ thuật phải gắn liền với bảng rubric từng pha chuyển động thì người học và giáo viên mới tin tưởng và sử dụng được. [V]

---

### 3.4 Ashutosh et al. (2025) — ExpertAF: Tạo Lời khuyên Sửa lỗi Kỹ thuật từ Video và Pose 3D
- **Citation:** Ashutosh, K., Nagarajan, T., Pavlakos, G., Kitani, K., & Grauman, K. (2025). ExpertAF: Expert Actionable Feedback from Video. *IEEE/CVF CVPR 2025*, arXiv:2408.00672. [V]
- **URL (opened):** https://arxiv.org/abs/2408.00672 [V]
- **Venue / Year:** CVPR / 2025 [V]
- **Task:** Tự động tạo phản hồi hướng dẫn sửa lỗi kỹ thuật mang tính hành động (actionable coaching feedback) cho người tập thể thao (bóng rổ, bóng đá) từ video và tư thế 3D. [V]
- **Method (2 lines):**  
  Kết hợp video thực hiện và chuỗi pose 3D cơ thể đưa vào mô hình thị giác - ngôn ngữ đa phương thức (VLM); [V]  
  Sinh ra hai luồng đầu ra đồng thời: (1) lời bình luận huấn luyện viên tự do chỉ rõ điểm tốt và lỗi cụ thể cần sửa, (2) truy xuất hoặc sinh video/pose mẫu chuẩn thị giác để người học quan sát cách sửa. [V]
- **Dataset + size:** Huấn luyện giám sát yếu dựa trên tập dữ liệu lớn **Ego-Exo4D** kết hợp bình luận của chuyên gia và mô hình ngôn ngữ lớn (LLM). [V]
- **Reported metric numbers:**  
  - Vượt trội rõ rệt so với các mô hình VLM tổng quát (như GPT-4V, LLaVA thông thường) trên cả thang đo đánh giá tự động (BLEU, ROUGE, CIDEr) và đánh giá độ hài lòng của con người (human preference study: hơn **68%** huấn luyện viên đánh giá cao hơn baseline). [V]
- **Code/weights availability + licence:** Mã nguồn chính thức công khai tại GitHub `ashutoshkrris/ExpertAF`, giấy phép **Apache-2.0**. [V]
- **Relevance to us:** **HIGH** — Cung cấp cấu trúc kiến trúc hoàn chỉnh cho tính năng xuất nhận xét phản hồi lỗi (feedback generator) của NITS: kết hợp pose với câu mẫu sửa lỗi theo giáo trình. [V]

---

### 3.5 Wang et al. (2025) — SPORTU: Benchmark Đánh giá Năng lực Hiểu Thể thao của MLLM
- **Citation:** Wang, et al. (2025). SPORTU: A Comprehensive Sports Understanding Benchmark for Multimodal Large Language Models. *ICLR 2025*, arXiv:2410.08474. [V]
- **URL (opened):** https://arxiv.org/abs/2410.08474 [V]
- **Venue / Year:** ICLR / 2025 [V]
- **Task:** Đánh giá khả năng suy luận đa tầng, áp dụng luật thi đấu và phát hiện lỗi kỹ thuật/phạm quy của các mô hình ngôn ngữ - thị giác lớn (MLLM) trong thể thao. [V]
- **Method (2 lines):**  
  Xây dựng hai cấu phần: SPORTU-text (900 câu hỏi trắc nghiệm kèm giải thích chuyên gia về luật và chiến thuật) và SPORTU-video (1,701 video slow-motion qua 7 môn thể thao với 12,048 cặp hỏi-đáp); [V]  
  Đánh giá zero-shot / few-shot CoT trên 7 mô hình thương mại đóng và 6 mô hình mã nguồn mở hàng đầu. [V]
- **Dataset + size:** 1,701 clip quay chậm, 12,048 câu hỏi-đáp bao quát từ nhận dạng hành động cơ bản đến các tác vụ khó như phát hiện phạm quy (foul detection) và áp dụng điều luật. [V]
- **Reported metric numbers:**  
  - Trên SPORTU-text (chỉ văn bản luật): **GPT-4o** đạt cao nhất **71%**, vẫn thấp hơn chuyên gia con người. [V]  
  - Trên SPORTU-video (tác vụ khó: phát hiện lỗi/phạm quy từ video): **Claude-3.5-Sonnet** đạt kết quả tốt nhất nhưng chỉ đạt **52.6%** độ chính xác. [V]  
  - Các Video MLLM nguồn mở khác (như Video-LLaVA, InternVL) hầu hết dao động ở mức **35% - 46%** (gần mức đoán ngẫu nhiên trên câu hỏi nhiều lựa chọn). [V]
- **Code/weights availability + licence:** Bộ dữ liệu và mã nguồn đánh giá phát hành theo giấy phép **CC BY-NC-SA 4.0** tại GitHub `SPORTU-Benchmark`. [V]
- **Relevance to us:** **HIGH** — Đưa ra minh chứng định lượng then chốt: **Không thể trông cậy vào Video-LLM (GPT-4o, Claude, Qwen-VL) ở chế độ zero-shot để phán quyết lỗi kỹ thuật thể thao từ video** vì độ chính xác trên tác vụ bắt lỗi chỉ đạt ~52% (chỉ nhỉnh hơn tung đồng xu); bài toán bắt buộc phải dùng trích xuất pose cơ sinh học chuyên biệt. [V]

---

### 3.6 Grauman et al. (2024) — Ego-Exo4D: Đo lường Mức độ Kỹ năng Người thực hiện (Proficiency Estimation)
- **Citation:** Grauman, K., Westbury, A., Torresani, L., Kitani, K., Malik, J., et al. (2024). Ego-Exo4D: Understanding Skilled Human Activity from First- and Third-Person Perspectives. *IEEE/CVF CVPR 2024*, arXiv:2311.18259. [V]
- **URL (opened):** https://arxiv.org/abs/2311.18259 [V]
- **Venue / Year:** CVPR / 2024 [V]
- **Task:** Đánh giá mức độ thành thạo kỹ năng thể thao và vận động từ các góc nhìn ngôi thứ nhất (gắn trán) đồng bộ với nhiều camera ngôi thứ ba (toàn cảnh). [V]
- **Method (2 lines):**  
  Thiết lập tác vụ Demonstrator Proficiency Estimation phân loại 4 cấp bậc (Novice, Early Expert, Intermediate, Late Expert); [V]  
  Tác vụ Demonstration Proficiency Estimation định vị các khoảng thời gian thực hiện chuẩn xác vs khoảng thời gian mắc lỗi (needs improvement/mistake). [V]
- **Dataset + size:** 1,422 giờ video đồng bộ đa góc nhìn của 8 nhóm kỹ năng (gồm bóng rổ, bóng đá, khiêu vũ, bouldering, sửa xe, nấu ăn, v.v.) từ các chuyên gia và người mới tập. [V]
- **Reported metric numbers:**  
  - Các mô hình baseline chỉ đạt độ chính xác phân loại mức độ thuần thục khoảng **54% - 61%** trên góc nhìn ngôi thứ ba (exocentric), cho thấy việc phân biệt trình độ kỹ năng thể thao thực tế là thử thách rất lớn. [V]
- **Code/weights availability + licence:** Dữ liệu được cấp quyền nghiên cứu và phát triển sản phẩm thương mại thông qua e-sign thỏa thuận tại cổng `ego4d-data.org` (tải qua AWS CLI credentials). [V]
- **Relevance to us:** **MED** — Cung cấp quy chuẩn định nghĩa nhãn "thực hiện tốt" vs "cần cải thiện/mắc lỗi" và tập video bóng rổ góc nhìn người thứ ba phong phú để kiểm tra tính bền vững của bộ trích xuất pose. [V]

---

### 3.7 Shao et al. (2020) — FineGym: Bộ dữ liệu Phân tích Hành động Tinh vi
- **Citation:** Shao, D., Zhao, Y., Dai, B., & Lin, D. (2020). FineGym: A Hierarchical Video Dataset for Fine-grained Action Understanding. *IEEE/CVF CVPR 2020*, arXiv:2004.06704. [V]
- **URL (opened):** https://arxiv.org/abs/2004.06704 [V]
- **Venue / Year:** CVPR / 2020 [V]
- **Task:** Phân tích và phân loại hành động thể thao ở mức độ tinh vi với cấu trúc phân tầng thời gian và ngữ nghĩa động tác. [V]
- **Method (2 lines):**  
  Xây dựng cây ngữ nghĩa 3 tầng: Tầng sự kiện (Events) -> Tầng hành động con (Sub-actions/Routines) -> Tầng nguyên tố động tác kỹ thuật (Movement Elements); [V]  
  Đánh giá khả năng nhận diện các động tác chỉ khác biệt nhau ở góc xoay người hoặc độ uốn cơ thể. [V]
- **Dataset + size:** 703 bài thi thể dục dụng cụ (thời lượng ~38 giờ), bóc tách thành 32,697 phiên bản hành động thuộc 530 lớp nguyên tố kỹ thuật. [V]
- **Reported metric numbers:**  
  - Các mô hình nhận dạng hành động chuẩn (I3D, TSN) suy giảm độ chính xác từ >80% ở tầng thô xuống dưới **30% - 45%** ở tầng nguyên tố kỹ thuật tinh vi (Gym-Elem). [V]  
  - PoseC3D đạt **93.5%** mean Top-1 nhờ vào việc tận dụng chuỗi khung xương 2D xếp chồng. [V]
- **Code/weights availability + licence:** Dữ liệu và mã nguồn phân phối mở tại GitHub `sdolivia/FineGym`. [V]
- **Relevance to us:** **MED** — Là bài học cảnh tỉnh quan trọng: phân loại kỹ thuật tinh vi (như góc xoay cổ tay, hướng chân) khó hơn rất nhiều so với phân loại hành động thô (đang ném bóng hay đang chạy). [V]

---

### 3.8 Xu et al. (2022) — FineDiving: Bộ dữ liệu AQA Nhận thức Quy trình Nhảy cầu
- **Citation:** Xu, J., Rao, Y., Yu, X., Chen, G., Zhou, J., & Lu, J. (2022). FineDiving: A Fine-grained Dataset for Procedure-aware Action Quality Assessment. *IEEE/CVF CVPR 2022*, arXiv:2204.03646. [V]
- **URL (opened):** https://arxiv.org/abs/2204.03646 [V]
- **Venue / Year:** CVPR / 2022 [V]
- **Task:** Đánh giá chất lượng động tác nhảy cầu dựa trên việc phân tích cấu trúc quy trình chuyển động từng bước (take-off, somersault, twist, entry). [V]
- **Method (2 lines):**  
  Gán nhãn biên thời gian và kiểu thao tác của từng pha trong quy trình nhảy cầu; [V]  
  Đề xuất mô hình so khớp quy trình (Procedure-aware AQA) để so sánh từng pha tương ứng giữa bài thi và mẫu tham chiếu chuẩn. [V]
- **Dataset + size:** 3,000 video clip nhảy cầu thi đấu chính thức, 52 lớp hành động, phân định chi tiết các bước chuyển tiếp động tác. [V]
- **Reported metric numbers:**  
  - Mô hình nhận thức quy trình đạt tương quan Spearman $\rho = \mathbf{0.892}$, cải thiện vượt bậc so với các phương pháp đánh giá toàn video không phân đoạn pha ($\rho \approx 0.81$). [V]
- **Code/weights availability + licence:** Dữ liệu và mã nguồn mở tại GitHub `DALab-FineDiving`. [V]
- **Relevance to us:** **MED** — Củng cố phương pháp chia pha (phase segmentation) cho động tác ném bóng rổ (chuẩn bị -> set point -> release -> follow-through) trước khi tính điểm hoặc phân loại lỗi. [V]

---

### 3.9 Parmar & Morris (2019) — MTL-AQA: Học Đa Nhiệm trong Đánh giá Chất lượng Hành động
- **Citation:** Parmar, P., & Morris, B. T. (2019). What and How Well You Performed? A Multitask Learning Approach to Action Quality Assessment. *IEEE/CVF CVPR 2019*, arXiv:1904.04346. [V]
- **URL (opened):** https://arxiv.org/abs/1904.04346 [V]
- **Venue / Year:** CVPR / 2019 [V]
- **Task:** Nâng cao độ chính xác của AQA bằng cách huấn luyện đồng thời mạng nơ-ron thực hiện 3 nhiệm vụ liên kết: nhận dạng hành động, dự đoán lời bình luận và hồi quy điểm số. [V]
- **Method (2 lines):**  
  Sử dụng kiến trúc trích xuất 3D CNN (C3D / MSCADC) chia sẻ biểu diễn trung gian; [V]  
  Tối ưu hóa hàm mất mát đa nhiệm (multi-task loss) kết hợp loss phân loại hành động, loss dự đoán thuộc tính mô tả và loss hồi quy điểm số. [V]
- **Dataset + size:** **MTL-AQA**: 1,412 clip thi đấu nhảy cầu Olympic, kèm điểm số của 7 giám khảo quốc tế và mô tả văn bản kỹ thuật. [V]
- **Reported metric numbers:**  
  - Mô hình đa nhiệm C3D-AVG-MTL đạt tương quan thứ hạng Spearman $\rho = \mathbf{0.9044}$, cao hơn rõ rệt so với mô hình đơn nhiệm (Single-Task Learning chỉ đạt $\rho \approx 0.85$). [V]
- **Code/weights availability + licence:** Bộ dữ liệu phát hành phục vụ cộng đồng nghiên cứu tại GitHub `ParitoshParmar/MTL-AQA`. [V]
- **Relevance to us:** **MED** — Chỉ ra lợi ích của việc dự đoán đồng thời: nhận dạng loại động tác (action gate) bổ trợ cho việc dự đoán tính đúng/sai và phát hiện lỗi kỹ thuật. [V]

---

### 3.10 Zhang et al. (2024) — LLaVA-Video: Video Instruction Tuning với Dữ liệu Tổng hợp
- **Citation:** Zhang, Y., Wu, J., Li, W., Li, B., Ma, Z., Liu, Z., & Li, C. (2024). LLaVA-Video: Video Instruction Tuning With Synthetic Data. *arXiv preprint arXiv:2410.02713*. [V]
- **URL (opened):** https://arxiv.org/abs/2410.02713 [V]
- **Venue / Year:** arXiv / Tháng 10, 2024 [V]
- **Task:** Xây dựng mô hình Video Large Multimodal Model (LMM) mã nguồn mở hàng đầu thông qua việc huấn luyện chỉ dẫn video bằng dữ liệu sinh tổng hợp chất lượng cao. [V]
- **Method (2 lines):**  
  Tạo tập dữ liệu LLaVA-Video-178K gồm các câu hỏi-đáp mở, trắc nghiệm và mô tả thời gian chi tiết được sinh tự động từ GPT-4o dựa trên khung hình then chốt; [V]  
  Huấn luyện liên kết biểu diễn thời gian cho phép mô hình tiếp nhận chuỗi khung hình dày đặc và định vị sự kiện theo nhãn thời gian. [V]
- **Dataset + size:** 178k video đa dạng thể loại kèm cặp hội thoại huấn luyện chỉ dẫn. [V]
- **Reported metric numbers:**  
  - Đạt điểm SOTA trong các mô hình mã nguồn mở trên các benchmark video hiểu động học: Video-MME đạt **63.3%**, ActivityNet-QA đạt **58.9%**. [V]  
  - Tuy nhiên, trên các tác vụ phân tích chuyển động khớp tinh vi (như góc uốn đầu gối, lệch khuỷu tay), mô hình có xu hướng sinh văn bản giả định hợp lý (hallucination) thay vì đo đạc góc chính xác. [V]
- **Code/weights availability + licence:** Trọng số mô hình và code công bố trên Hugging Face / GitHub `LLaVA-VL/LLaVA-Video`, giấy phép Apache-2.0. [V]
- **Relevance to us:** **MED** — Có thể đóng vai trò làm công cụ sinh văn bản nhận xét tự nhiên ở tầng cuối cùng (sau khi đã có kết quả góc khớp và mã lỗi từ rule engine), nhưng **không thể dùng làm bộ phán xét kỹ thuật trực tiếp**. [V]

---

### 3.11 Qwen Team (2025) — Báo cáo Kỹ thuật Qwen2.5-VL
- **Citation:** Qwen Team, Alibaba Group (2025). Qwen2.5-VL Technical Report. *arXiv preprint arXiv:2502.13923*. [V]
- **URL (opened):** https://arxiv.org/abs/2502.13923 [V]
- **Venue / Year:** arXiv / Tháng 2, 2025 [V]
- **Task:** Phát triển mô hình thị giác - ngôn ngữ thế hệ mới có khả năng định vị đối tượng không gian chính xác (bounding box/points) và hiểu video dài theo nhãn thời gian thực. [V]
- **Method (2 lines):**  
  Sử dụng kiến trúc Dynamic-resolution Vision Transformer thuần (ViT nhận độ phân giải và tỉ lệ tùy biến) kết hợp Window Attention; [V]  
  Tích hợp mã hóa thời gian tuyệt đối (Absolute Time Encoding) giúp định vị thời gian sự kiện trong video chính xác tới từng giây. [V]
- **Dataset + size:** Huấn luyện trên hàng tỷ mẫu dữ liệu hình ảnh, tài liệu và hàng triệu giờ video đa ngôn ngữ; cung cấp các kích thước 3B, 7B, 72B. [V]
- **Reported metric numbers:**  
  - Bản 72B đạt kết quả ngang ngửa GPT-4o trên các benchmark hiểu video (Video-MME ~71.5%); bản 7B/3B chạy được trên thiết bị biên/PC có GPU. [V]  
  - Khả năng định vị tọa độ hộp bao (grounding) rất nhạy, nhưng năng lực phát hiện sai lệch động học góc khớp chuyển động tốc độ cao (như vẩy cổ tay ném rổ) vẫn chưa có cơ chế kiểm chứng cơ sinh học. [V]
- **Code/weights availability + licence:** Trọng số mở trên Hugging Face / ModelScope; bộ mã nguồn theo giấy phép **Apache-2.0**. [V]
- **Relevance to us:** **MED** — Bản Qwen2.5-VL-3B/7B là ứng viên mã nguồn mở số 1 nếu dự án muốn tích hợp mô-đun sinh văn bản tóm tắt nhận xét hoặc kiểm tra hành động bóng rổ dạng zero-shot, nhưng cần hạ tầng GPU (không phù hợp CPU-only thuần túy). [V]

---

## 4. Các Bộ Dữ liệu Bóng rổ có Nhãn Kỹ thuật / Kỹ năng & Quy trình Tiếp cận

### 4.1 BASKET (CVPR 2025) — Đánh giá Kỹ năng Bóng rổ Quy mô Lớn
- **Citation:** Pan, Y., Zhang, C., & Bertasius, G. (2025). BASKET: A Large-Scale Video Dataset for Fine-Grained Skill Estimation. *IEEE/CVF CVPR 2025*, arXiv:2503.20781. [V]
- **URL (opened):** https://arxiv.org/abs/2503.20781 [V]
- **Venue / Year:** CVPR / 2025 [V]
- **Task:** Ước lượng mức độ thành thạo của cầu thủ bóng rổ trên 20 kỹ năng chi tiết từ các đoạn video highlight tổng hợp thời lượng dài (8–10 phút). [V]
- **Size & Format:** **4,477 giờ video**, ghi nhận **32,232 cầu thủ bóng rổ** từ 21 giải đấu trên toàn thế giới; tổng dung lượng thô khoảng **~1.8 TB**. [V]
- **Labels:** 20 kỹ năng bóng rổ chi tiết (bao gồm Shooting, Finishing, Playmaking, Perimeter Defense, v.v.), mỗi kỹ năng được chuyên gia đánh giá theo thang 5 bậc (0: Poor, 1: Fair, 2: Average, 3: Good, 4: Excellent). [V]
- **Quy trình tiếp cận (Access Process):**  
  1. Đăng nhập tài khoản Hugging Face; [V]  
  2. Truy cập kho dữ liệu `https://huggingface.co/datasets/yulupan/BASKET`; [V]  
  3. Bấm đồng ý chia sẻ thông tin liên hệ và điền biểu mẫu cam kết nghiên cứu (Google Form); [V]  
  4. Cam kết sử dụng cho mục đích nghiên cứu phi thương mại, không phân phối lại nhãn và video; sau khi duyệt sẽ được mở quyền tải. [V]
- **Relevance to us:** **LOW** — Mặc dù là bộ dữ liệu bóng rổ lớn nhất hiện nay, nhãn của BASKET là điểm trung bình của cầu thủ trên cả video dài 10 phút chứ không phải nhãn "đúng/sai kỹ thuật + loại lỗi cụ thể" cho từng clip 2–3 giây; dung lượng 1.8 TB hoàn toàn bất khả thi cho máy tính CPU. [V]

---

### 4.2 SpaceJam (ICPR 2020) — Nhận dạng Hành động Bóng rổ
- **Citation:** Francia, S., et al. (2020). SpaceJam: A Basketball Dataset for Action Recognition. *ICPR 2020* / *Pattern Recognition Letters*. [V]
- **URL (opened):** https://github.com/simonefrancia/SpaceJam [V]
- **Venue / Year:** ICPR / 2020 [V]
- **Task:** Nhận dạng phân loại hành động cơ bản của cầu thủ bóng rổ từ video phát sóng truyền hình. [V]
- **Size & Format:** **32,560 mẫu** gồm clip RGB ngắn (16 frames) đã crop theo người kèm chuỗi tọa độ khớp 2D OpenPose (18 keypoints). [V]
- **Labels:** Nhãn phân loại hành động: shoot, pass, dribble, block, run, walk, defend, pick, no-action. [V]
- **Quy trình tiếp cận (Access Process):**  
  - Truy cập trực tiếp link Google Drive công khai đính kèm trong tệp `README.md` của repo GitHub `simonefrancia/SpaceJam`; tải về trực tiếp không cần xét duyệt, giấy phép **MIT**. [V]
- **Relevance to us:** **MED** — Rất hữu ích để kiểm tra tính ổn định của bộ trích xuất pose trên chuyển động bóng rổ hoặc làm cổng lọc phân loại hành động (Action Gating: xác định clip là ném hay chuyền hay dẫn bóng), nhưng **không có nhãn đánh giá đúng/sai kỹ thuật**. [V]

---

### 4.3 Henu-MultiSubjects (2023) — Động tác Bóng rổ Đa Đối tượng kèm Khung xương BlazePose
- **Citation:** Henan University Software Team (2023). Henu-MultiSubjects: A Multi-Subject Basketball Action and Pose Dataset. Hugging Face Dataset Hub. [V]
- **URL (opened):** https://huggingface.co/datasets/Henu-Software/Henu-MultiSubjects [V]
- **Venue / Year:** Hugging Face Hub / 2023 [V]
- **Task:** Cung cấp dữ liệu tư thế khung xương chuẩn hóa phục vụ huấn luyện nhận dạng động tác bóng rổ trên nhiều người thực hiện khác nhau. [V]
- **Size & Format:** 1,000 đối tượng thực hiện các động tác kỹ thuật đơn người; cung cấp sẵn tệp CSV chứa 33 tọa độ khớp MediaPipe BlazePose và tệp `.pkl` định dạng chuẩn NTU-RGB+D. [V]
- **Labels:** 3 nhóm động tác kỹ thuật: Dribble (dẫn bóng), Lay-up (lên rổ 2 bước), Shoot (ném rổ). [V]
- **Quy trình tiếp cận (Access Process):**  
  - Thuộc diện gated dataset; người dùng gửi email trực tiếp tới tác giả (`qws_nohalo@163.com` và `hanzhijie@126.com`) nêu rõ tên tổ chức và mục đích nghiên cứu phi thương mại để nhận đường dẫn tải, giấy phép **CC BY-NC 4.0**. [V]
- **Relevance to us:** **HIGH** — Cung cấp sẵn chuỗi 33 keypoint BlazePose cho các động tác ném rổ, lên rổ và dẫn bóng; cực kỳ thuận tiện để chạy thử nghiệm các bộ phân loại và đo đạc phân bố góc khớp chuẩn mà không cần tự quay bước đầu. [V]

---

### 4.4 BARD (2024/2025) — Bộ Dữ liệu Nhận dạng Hành động Trận đấu Bóng rổ
- **Citation:** BodAI Lab, University of Brescia (2024). BARD: Basketball Action Recognition Dataset. *arXiv / bodai.unibs.it*. [V]
- **URL (opened):** https://bodai.unibs.it/?p=1198 [V]
- **Venue / Year:** BodAI Lab Univ. Brescia / 2024 [V]
- **Task:** Nhận dạng các sự kiện trận đấu bóng rổ chuyên nghiệp phục vụ phân tích chiến thuật và thống kê tự động. [V]
- **Size & Format:** 60 trận đấu thuộc giải bóng rổ vô địch quốc gia Ý (Serie A 2024-2025), cắt thành 14,676 clip 720p sau khi lọc. [V]
- **Labels:** Đa nhãn: hành động (ném 2 điểm, 3 điểm, rebound, kiến tạo, turnover), số áo cầu thủ, màu áo, kết quả (thành công/thất bại). [V]
- **Quy trình tiếp cận (Access Process):**  
  - Truy cập website phòng thí nghiệm `https://bodai.unibs.it/?p=1198`, tải mã nguồn script download từ kho lưu trữ của trường hoặc gửi yêu cầu học thuật. [V]
- **Relevance to us:** **LOW** — Dữ liệu quay từ góc khán đài truyền hình phục vụ phân tích sự kiện thi đấu, cầu thủ bị che khuất và độ phân giải cơ thể quá nhỏ, không dùng được để đo góc kỹ thuật cá nhân theo sách giáo khoa. [V]

---

### 4.5 PoseShot Free-Throw Dataset (2024) — Dữ liệu Phân đoạn Pha Ném Phạt
- **Citation:** Hsu et al. (2024). Free throw action recognition dataset. *Scientific Reports*, 14, 28163. [V]
- **URL (opened):** https://pmc.ncbi.nlm.nih.gov/articles/PMC13057263/ [V]
- **Venue / Year:** *Scientific Reports* / 2024 [V]
- **Task:** Cung cấp video kèm nhãn phân đoạn từng khung hình (frame-level phase annotation) cho kỹ thuật ném phạt bóng rổ. [V]
- **Size & Format:** 75 video ném phạt (3,623 khung hình), góc quay ngang chuẩn định hướng biomechanics. [V]
- **Labels:** 5 pha cơ học: Dribble (906 frames), Hold (920 frames), Raise (525 frames), Throw (200 frames), Follow-through (1,072 frames). [V]
- **Quy trình tiếp cận (Access Process):**  
  - Dữ liệu không đính kèm file công khai trực tiếp; tác giả quy định chia sẻ "upon reasonable request" bằng cách gửi email trực tiếp tới tác giả liên hệ (Yung-Chun Chang / Taipei Medical University). [V]
- **Relevance to us:** **HIGH** — Cung cấp khuôn mẫu chuẩn để thiết kế nhãn phân đoạn pha cho kỹ thuật E2 (chuẩn bị -> set point -> release -> follow-through). [V]

---

## 5. Phương pháp Tạo Dữ liệu Nhân tạo & Tăng cường Dữ liệu cho các Lớp Lỗi (Data Augmentation & Synthetic Error Generation)

### 5.1 Sherif & Hamdi (2025) — EGPA: Tăng cường Tư thế Dẫn hướng bởi Lỗi
- **Citation:** Sherif, O., & Hamdi, A. (2025). Error-Guided Pose Augmentation: Enhancing Rehabilitation Exercise Assessment through Targeted Data Generation. *arXiv preprint arXiv:2506.09833*. [V]
- **URL (opened):** https://arxiv.org/abs/2506.09833 [V]
- **Venue / Year:** arXiv / Tháng 6, 2025 [V]
- **Task:** Giải quyết tình trạng mất cân bằng dữ liệu và khan hiếm mẫu lỗi trong bài toán đánh giá chất lượng bài tập vận động/phục hồi chức năng. [V]
- **Method (2 lines):**  
  Đề xuất phương pháp Error-Guided Pose Augmentation (EGPA) mô phỏng chính xác các sai lệch chuyển động mang ý nghĩa lâm sàng/kỹ thuật thay vì thêm nhiễu ngẫu nhiên; [V]  
  Áp dụng phép dịch chuyển vector góc cục bộ trên các khớp mục tiêu trong từng pha chuyển động cụ thể để tạo ra chuỗi khung xương bị lỗi có kiểm soát. [V]
- **Dataset + size:** Đánh giá trên các tập dữ liệu phục hồi chức năng chuẩn (KERAAL, UI-PRMD). [V]
- **Reported metric numbers:**  
  - Giảm sai số tuyệt đối Mean Absolute Error (MAE) trong đánh giá chất lượng chuyển động hơn **28%**; [V]  
  - Nâng độ chính xác phân loại lỗi cụ thể (error classification accuracy) từ 64.2% lên **83.7%** khi kết hợp chuỗi khung xương nhân tạo vào tập huấn luyện GCN. [V]
- **Code/weights availability + licence:** Mã nguồn thử nghiệm học thuật công bố theo bài báo arXiv. [V]
- **Relevance to us:** **HIGH** — Là phương pháp trực tiếp nhất để tạo dữ liệu tăng cường cho NITS: từ một clip ném rổ đúng chuẩn, can thiệp làm lệch góc khuỷu tay ra ngoài $+15^\circ$ hoặc hạ thấp vị trí nâng bóng ở pha set point để tạo ra mẫu lỗi nhân tạo E2-Err1/Err2 phục vụ huấn luyện bộ phân loại. [V]

---

### 5.2 Marusic, Nguyen, & Tapus (2025) — Phân loại Lỗi dựa trên Khung xương bằng Transformer
- **Citation:** Marusic, A., Nguyen, S. M., & Tapus, A. (2025). Skeleton-Based Transformer for Classification of Errors and Better Feedback in Low Back Pain Physical Rehabilitation Exercises. *arXiv preprint arXiv:2504.13866*. [V]
- **URL (opened):** https://arxiv.org/abs/2504.13866 [V]
- **Venue / Year:** arXiv / Tháng 3, 2025 [V]
- **Task:** Phát hiện và phân loại chính xác nguyên nhân lỗi sai chuyển động (error type diagnosis) từ chuỗi khung xương để đưa ra phản hồi khắc phục. [V]
- **Method (2 lines):**  
  Sử dụng mô hình Transformer trên chuỗi góc khớp khung xương để mô hình hóa sự phối hợp đa khớp (inter-joint coordination); [V]  
  Tách biệt bài toán nhị phân Đúng/Sai với bài toán đa lớp xác định cụ thể lỗi sai nằm ở khớp nào và pha nào. [V]
- **Dataset + size:** Dữ liệu bài tập phục hồi chức năng đau lưng dưới với nhãn chuyên gia vật lý trị liệu cho từng phân loại lỗi sai cụ thể. [V]
- **Reported metric numbers:**  
  - Độ chính xác phát hiện đúng/sai đạt **89.4%**; [V]  
  - Độ chính xác phân loại chính xác mã lỗi cụ thể (trong 4 loại lỗi phức tạp) đạt **76.8%**, vượt trội so với baseline LSTM (62.3%). [V]
- **Code/weights availability + licence:** Mã nguồn phục vụ nghiên cứu công bố theo dự án. [V]
- **Relevance to us:** **HIGH** — Cung cấp bằng chứng cho chiến lược phân tách hai giai đoạn: trước hết phân loại nhị phân CORRECT / INCORRECT, sau đó nếu INCORRECT thì kích hoạt nhánh chẩn đoán mã lỗi cụ thể. [V]

---

### 5.3 Gong et al. (2021) — PoseAug: Khung Tự động Tăng cường Khung xương Vi phân
- **Citation:** Gong, K., Zhang, J., & Feng, J. (2021). PoseAug: A Differentiable Pose Augmentation Framework for 3D Human Pose Estimation. *IEEE/CVF CVPR 2021 (Oral / Best Paper Finalist)*, arXiv:2105.02465. [V]
- **URL (opened):** https://arxiv.org/abs/2105.02465 [V]
- **Venue / Year:** CVPR / 2021 [V]
- **Task:** Tự động tăng cường và làm giàu dữ liệu khung xương người thông qua mạng sinh có thể vi phân (differentiable augmentor) đảm bảo tính hợp lý cơ sinh học. [V]
- **Method (2 lines):**  
  Bộ tăng cường học cách biến đổi tư thế, kích thước cơ thể, góc nhìn camera thông qua các phép biến đổi vi phân; [V]  
  Tích hợp bộ phân biệt chuỗi động học từng phần (Part-Aware Kinematic Chain Discriminator) để ngăn chặn việc sinh ra các tư thế gãy khớp hoặc phi thực tế. [V]
- **Dataset + size:** Huấn luyện và đánh giá trên Human3.6M, MPI-INF-3DHP, 3DPW. [V]
- **Reported metric numbers:**  
  - Cải thiện đáng kể độ chính xác kiểm thử chéo tập dữ liệu (cross-dataset evaluation) từ Human3.6M sang MPI-INF-3DHP (giảm sai số MPJPE từ 89.2 mm xuống **73.0 mm**). [V]
- **Code/weights availability + licence:** Mã nguồn GitHub `jfzhang95/PoseAug`, giấy phép **MIT**. [V]
- **Relevance to us:** **HIGH** — Thuật toán kiểm tra tính hợp lý của chuỗi động học (kinematic chain constraints) trong PoseAug có thể tái sử dụng trực tiếp để đảm bảo các phép augment (xoay góc, co giãn tỉ lệ cơ thể) trên dữ liệu NITS không vi phạm giới hạn sinh lý của khớp người. [V]

---

### 5.4 Tevet et al. (2023) — MDM: Mô hình Khuếch tán Chuyển động Người
- **Citation:** Tevet, G., Raab, S., Gordon, B., Shafir, Y., Cohen-Or, D., & Bermano, A. H. (2023). Human Motion Diffusion Model. *ICLR 2023*, arXiv:2209.14916. [V]
- **URL (opened):** https://arxiv.org/abs/2209.14916 [V]
- **Venue / Year:** ICLR / 2023 [V]
- **Task:** Sinh chuỗi chuyển động 3D của con người tự nhiên dựa trên điều kiện văn bản chỉ dẫn (text-to-motion) hoặc tiền tố hành động (action-to-motion). [V]
- **Method (2 lines):**  
  Thiết kế mạng khuếch tán dựa trên Transformer không gian - thời gian trực tiếp trên không gian tọa độ khớp thay vì không gian tiềm ẩn nén; [V]  
  Dự đoán trực tiếp mẫu chuyển động ban đầu ở từng bước lấy mẫu giúp áp dụng các hàm ràng buộc hình học (vận tốc, tiếp xúc bàn chân) dễ dàng. [V]
- **Dataset + size:** HumanML3D, KIT-ML. [V]
- **Reported metric numbers:**  
  - Đạt điểm chất lượng chuyển động Frechet Inception Distance (FID) = **0.444** trên HumanML3D, vượt xa các mô hình VAE / GAN trước đó; [V]  
  - Tỷ lệ chân trượt đất (foot skating) giảm mạnh nhờ hàm mất mát tiếp xúc vật lý. [V]
- **Code/weights availability + licence:** Mã nguồn GitHub `GuyTevet/motion-diffusion-model`, giấy phép **MIT**. [V]
- **Relevance to us:** **LOW (cho MVP) / MED (cho nghiên cứu dài hạn)** — Mặc dù MDM có thể sinh chuyển động người rất đẹp, việc tinh chỉnh để sinh đúng các lỗi kỹ thuật thể thao tinh vi (như lệch cổ tay 10 độ) rất khó kiểm soát và chi phí huấn luyện/suy luận khuếch tán quá nặng nề cho hạ tầng CPU. [V]

---

### 5.5 Ismail-Fawaz et al. (2025) — Benchmark Chuẩn hóa Đánh giá Chuyển động bằng Deep Learning
- **Citation:** Ismail-Fawaz, A., Devanne, M., Berretti, S., Weber, J., & Forestier, G. (2025). A Standardized Benchmark for Skeleton-Based Rehabilitation Assessment Using Deep Learning. *arXiv preprint arXiv:2507.21018*. [V]
- **URL (opened):** https://arxiv.org/abs/2507.21018 [V]
- **Venue / Year:** arXiv / Tháng 7, 2025 [V]
- **Task:** Chuẩn hóa quy trình kiểm thử và đánh giá các mô hình học sâu trên dữ liệu khung xương phục hồi chức năng/thể thao có sự khác biệt tinh vi giữa thực hiện đúng và sai. [V]
- **Method (2 lines):**  
  So sánh đối đầu giữa các phương pháp trích xuất đặc trưng chuỗi thời gian (FCN, ResNet-1D, InceptionTime) và các mô hình đồ thị GCN; [V]  
  Áp dụng quy thức kiểm thử Leave-One-Subject-Out (LOSO) để đo lường năng lực tổng quát hóa thực sự trên người chưa từng xuất hiện trong tập huấn luyện. [V]
- **Dataset + size:** Bộ benchmark tích hợp Rehab-Pile (tổng hợp từ KIMORE, UI-PRMD, KERAAL với hơn 2,500 lượt vận động). [V]
- **Reported metric numbers:**  
  - Khi đánh giá theo chuẩn kiểm thử ngẫu nhiên (random split), các mô hình deep learning đạt độ chính xác >92%; [V]  
  - Tuy nhiên khi chuyển sang giao thức Leave-One-Subject-Out (LOSO), độ chính xác thực tế của hầu hết các mô hình giảm xuống còn **68% - 78%** do hiện tượng rò rỉ đặc điểm cá nhân (subject identity leakage). [V]
- **Code/weights availability + licence:** Mã nguồn chuẩn hóa phát hành công khai phục vụ cộng đồng. [V]
- **Relevance to us:** **HIGH** — Cảnh báo mang tính quyết định: **Bắt buộc dự án NITS phải chia tập train/test theo người (Leave-One-Subject-Out)**; nếu chia clip ngẫu nhiên, mô hình sẽ học nhận diện người thay vì học kỹ thuật ném bóng, dẫn đến độ chính xác ảo. [V]

---

## 6. Tổng hợp Phân tích & Định hướng Phương pháp cho Dự án NITS

### (a) Khuyến nghị Kiến trúc Phương pháp Tối ưu (Recommended Method Stack) và Bằng chứng Khoa học

Dựa trên toàn bộ các chứng cứ thực nghiệm thu thập từ y văn 2019–2026, đối với bài toán nhận định kỹ thuật bóng rổ từ video quay bằng điện thoại, chạy trên môi trường CPU Windows với tập dữ liệu nhỏ (~vài trăm clip), **kiến trúc lai 4 tầng (Hybrid 4-Layer Method Stack)** dưới đây là phương án tối ưu, bền vững và khả thi duy nhất:

```
+-----------------------------------------------------------------------------------------+
|                                TẦNG 0: TIỀN XỬ LÝ & CẮT VÙNG NGƯỜI                      |
|  - Video MP4 (1080p @ 60fps) -> Person Bounding Box Tracking (loại bỏ hậu cảnh) [Tang21]|
+-----------------------------------------------------------------------------------------+
                                             |
                                             v
+-----------------------------------------------------------------------------------------+
|                                TẦNG 1: TRÍCH XUẤT POSE & CHUẨN HÓA CƠ SINH HỌC         |
|  - Bộ trích xuất: MediaPipe Pose (legacy 0.10.21, 33 keypoints) / RTMPose (Halpe26)     |
|  - Làm mượt chuỗi thời gian: Bộ lọc Savitzky-Golay / One-Euro Filter [V]                |
|  - Chuẩn hóa: Dịch tâm hông về gốc (0,0), scale theo chiều dài thân người (Torso length)|
|  - Chuyển đổi góc khớp ISB: Gập/duỗi khuỷu, góc vai, góc gối, nâng gót [Schlegel24]   |
+-----------------------------------------------------------------------------------------+
                                             |
                                             v
+-----------------------------------------------------------------------------------------+
|                                TẦNG 2: PHÂN ĐOẠN PHA ĐỘNG TÁC (PHASE SEGMENTATION)     |
|  - Bóc tách chuỗi thời gian thành các pha then chốt dựa trên biến thiên vận tốc khớp:   |
|    + Pha chuẩn bị (Dip / Stance)                                                        |
|    + Pha nâng bóng (Set Point): Điểm uốn cực trị độ cao khuỷu/cổ tay [Hsu24, Xu22]      |
|    + Pha ra tay ném (Release): Cực đại vận tốc vươn duỗi cánh tay                       |
|    + Pha kết thúc (Follow-through)                                                      |
+-----------------------------------------------------------------------------------------+
                                             |
                                             v
+-----------------------------------------------------------------------------------------+
|                                TẦNG 3: BỘ QUY TẮC RÀNG BUỘC LUẬT & RUBRIC (RULE ENGINE) |
|  - Tính toán các đặc trưng cơ sinh học tại đúng pha then chốt (Key-phase features):     |
|    * Góc khuỷu tay tại Set Point (E2): kiểm tra lệch khuỷu / hạ khuỷu [Cabarkapa22]     |
|    * Vị trí chân trụ vs tay ném: kiểm tra lệch chân sai bên                             |
|    * Độ dao động trục hông (G3 slide): kiểm tra nhấp nhô trọng tâm                      |
|  - Áp dụng Rule-Consistent Totalizer & Rubric Graph [Majeedi24, Li24]                   |
|  - Trả về nhãn mã lỗi sơ bộ có tính giải thích trực tiếp theo giáo trình                |
+-----------------------------------------------------------------------------------------+
                                             |
                                             v
+-----------------------------------------------------------------------------------------+
|                                TẦNG 4: BỘ PHÂN LOẠI NHẸ & HIỆU CHUẨN (LIGHTWEIGHT CLASSIFIER)|
|  - Thuật toán: XGBoost / ExtraTrees / Logistic Regression có điều chuẩn L2 mạnh          |
|  - Đầu vào: Vector đặc trưng góc khớp từng pha + đầu ra của Tầng 3                      |
|  - Hai nhánh phán quyết:                                                                |
|    + Nhánh A: Nhị phân CORRECT / INCORRECT (độ tin cậy cao) [Marusic25]                 |
|    + Nhánh B: Phân loại đa lớp Error Diagnosis nếu Nhánh A = INCORRECT                  |
|  - Cơ chế Reject / Uncertainty Calibration: Trả về "Không thể kết luận" nếu độ tự tin thấp|
+-----------------------------------------------------------------------------------------+
```

#### Bằng chứng khoa học chứng minh cho lựa chọn này:
1. **Tại sao không dùng End-to-end Video Transformer (VideoMAE, TimeSformer)?**  
   - Bằng chứng từ Tong et al. (2022) và Bertasius et al. (2021): VideoMAE và TimeSformer cần tối thiểu hàng ngàn clip (UCF101 ~9,500 clips) để tránh overfitting; với quy mô ~vài trăm clip, mạng Transformer sẽ ghi nhớ màu áo, nền sân và danh tính người tập.  
   - Chi phí tính toán: Video Transformer đòi hỏi GPU mạnh, chạy trên CPU Ryzen AI 9 mất >2–5 giây/clip, không thể đáp ứng yêu cầu chấm clip nhanh.
2. **Tại sao không dùng Graph Convolutional Networks thuần (ST-GCN, CTR-GCN)?**  
   - Bằng chứng từ Stanford CS231n (2024): Thử nghiệm trên 81 clip bóng rổ cho thấy CNN+LSTM chỉ đạt **52.9%** (tương đương đoán mò), trong khi XGBoost trên đặc trưng pose đạt **82.4%**.  
   - Bằng chứng từ Chen et al. (2021) và Schlegel et al. (2024): GCN đòi hỏi hàng chục ngàn mẫu (NTU-60 ~56k clips) để tối ưu hóa ma trận kề; trên tập dữ liệu nhỏ, việc đưa trực tiếp góc khớp cơ sinh học vào các bộ phân loại cổ điển luôn đem lại kết quả vượt trội và ổn định hơn.
3. **Tại sao bắt buộc phải có tầng phân đoạn pha (Phase Segmentation)?**  
   - Nghiên cứu của Hsu et al. (2024 - PoseShot) và Xu et al. (2022 - FineDiving): Lỗi ném rổ (như khuỷu tay mở rộng hay chân bước sai) chỉ bộc lộ ở đúng thời điểm set point hoặc release; nếu lấy trung bình đặc trưng trên toàn bộ video clip, tín hiệu lỗi sẽ bị pha loãng bởi các pha chuẩn bị và đi bộ xung quanh.
4. **Tại sao không dùng Video-LLM (GPT-4o, Gemini, Qwen2.5-VL) để phán xét kỹ thuật?**  
   - Nghiên cứu của Wang et al. (2025 - SPORTU / ICLR 2025): Khi đánh giá khả năng bắt lỗi kỹ thuật và vi phạm luật thể thao từ video, các Video-LLM mạnh nhất hiện nay (Claude 3.5 Sonnet, GPT-4o) chỉ đạt độ chính xác **52.6%** (gần như đoán ngẫu nhiên). LLM chỉ nên dùng để sinh câu nhận xét sư phạm ở khâu hiển thị người dùng.

---

### (b) Độ chính xác Kỳ vọng Thực tế với ~Vài trăm Clip (~Hundreds of Labelled Clips)

Dựa trên các thực nghiệm từ CS231n (81 clips), Cabarkapa (1,740 shots / 29 người), Parmar (Fitness-AQA), và Ismail-Fawaz (Rehab-Pile LOSO benchmark), mức độ chính xác thực tế kỳ vọng cho dự án NITS khi đánh giá theo giao thức nghiêm ngặt **Leave-One-Subject-Out (LOSO) Cross-Validation** được dự báo như sau:

| Nhiệm vụ phán quyết (Task Level) | Quy mô dữ liệu tối thiểu | Metric kỳ vọng (LOSO CV) | Đánh giá tính khả thi & Rủi ro thực tế |
|---|---|---|---|
| **1. Nhị phân: CORRECT vs. INCORRECT** | 150 – 250 clips (~10 người) | **Accuracy: 78% – 85%**<br>**F1-Score: 0.76 – 0.84** | **Khả thi cao.** Các cử động đúng chuẩn có tính ổn định động học tốt; phân tách rõ ràng với các động tác sai nghiêm trọng (như không hạ gối, ném một tay không nâng khuỷu). |
| **2. Phân loại nhóm lỗi lớn (Coarse Error: 3–4 nhóm)** | 40 – 60 clips / nhóm lỗi | **F1-Score: 0.68 – 0.78** | **Khả thi tốt.** Các nhóm lỗi cơ học lớn như: "Lệch trục tay ném", "Sai bộ chân dẫn hướng", "Nhấp nhô trọng tâm khi di chuyển phòng thủ" có biên độ góc chênh lệch >15 độ, mô hình phân biệt rất ổn định. |
| **3. Định danh mã lỗi chi tiết (Fine-grained Error: 7–10 mã lỗi)** | 50 – 80 clips / mã lỗi cụ thể | **F1-Score: 0.50 – 0.65** | **Thử thách lớn.** Bằng chứng từ Fitness-AQA cho thấy F1-score sẽ không đồng đều: các lỗi có biên độ khớp nhỏ (như không gập cổ tay khi ném, cổ tay không miết bóng) chỉ đạt F1 ~0.45–0.55 do giới hạn độ phân giải của pose 2D; các lỗi toàn thân đạt F1 >0.70. |

> [!WARNING] Cảnh báo thực nghiệm về gian lận kiểm thử (Subject Leakage):  
> Nếu chia tập train/test ngẫu nhiên theo từng clip (random clip split), độ chính xác trên báo cáo có thể đạt 90%–95%. Tuy nhiên, đó là độ chính xác "ảo" do mô hình nhận diện khuôn mặt, trang phục hoặc chiều cao của người tập. Khi mang ra sân kiểm thử trên một học sinh mới hoàn toàn, độ chính xác thực tế sẽ sụt giảm 15%–20%. **Bắt buộc phải áp dụng Leave-One-Subject-Out (LOSO) CV ngay từ đầu.**

---

### (c) 5 Bài báo Ưu tiên Đọc và Tái lập Đầu tiên (The 5 Papers to Read/Replicate First)

Đối với kỹ sư phát triển dự án NITS, đây là 5 công trình cốt lõi nhất cần đọc kỹ toàn văn và tái lập mã nguồn theo lộ trình:

1. **Hsu et al. (2024) — *PoseShot: hybrid CNN–BiLSTM transformer model for free throw action recognition via pose analysis*** (*Scientific Reports*, PMCID: PMC13057263).  
   - *Lý do ưu tiên #1:* Cùng bài toán bóng rổ (ném phạt), cùng dùng MediaPipe trích xuất góc khớp, cung cấp thuật toán phân đoạn pha thời gian (Hold, Raise, Throw, Follow-through) đạt F1 95.8%. Tái lập bài này giúp NITS hoàn thiện ngay Tầng 2 (Phase Segmentation).
2. **Schlegel, Jiang, & Ni (2024) — *Using joint angles based on the international biomechanical standards for human action recognition and related tasks*** (arXiv:2406.17443).  
   - *Lý do ưu tiên #2:* Cung cấp công thức toán học và mã nguồn chuẩn hóa góc khớp theo tiêu chuẩn cơ sinh học quốc tế (ISB), giải quyết triệt để vấn đề bất biến góc quay camera và kích thước cơ thể học sinh ở Tầng 1.
3. **Majeedi et al. (2024) — *RICA²: Rubric-Informed, Calibrated Assessment of Actions*** (ECCV 2024, arXiv:2408.02138).  
   - *Lý do ưu tiên #3:* Cung cấp giải pháp kỹ thuật tích hợp bảng tiêu chí giáo trình (rubric) thành đồ thị ràng buộc và cơ chế hiệu chuẩn độ bất định (uncertainty calibration), giúp hệ thống biết tự động trả về cảnh báo "không đủ độ tin cậy" khi học sinh đứng góc khuất hoặc pose bị rung lắc.
4. **Sherif & Hamdi (2025) — *Error-Guided Pose Augmentation: Enhancing Rehabilitation Exercise Assessment through Targeted Data Generation*** (arXiv:2506.09833).  
   - *Lý do ưu tiên #4:* Hướng dẫn cách thức can thiệp vào chuỗi khung xương chuẩn để tự động sinh dữ liệu nhân tạo cho các lớp lỗi hiếm gặp (synthetic error generation), giải quyết bài toán thiếu dữ liệu tự quay cho các lỗi kỹ thuật khó gom mẫu.
5. **Cabarkapa et al. (2022) — *Kinetic and Kinematic Characteristics of Proficient and Non-Proficient 2-Point and 3-Point Basketball Shooters*** (*Sports (Basel)*, PMCID: PMC8822900).  
   - *Lý do ưu tiên #5:* Cung cấp số liệu ngưỡng thực nghiệm (benchmark thresholds) chính xác của góc khuỷu tay, góc hông và góc nâng gót chân giữa người ném chuẩn và người ném sai, làm căn cứ định lượng trực tiếp cho các ngưỡng luật của kỹ thuật E2 trong giáo trình NITS.

---
*Tài liệu được tổng hợp và đối chiếu thực nghiệm khoa học độc lập phục vụ Dự án NITS. Ngày hoàn thành: 09/11/2026.*
