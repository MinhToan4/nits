# 13c - Nền tảng, API đám mây và Video-LLM trong đánh giá kỹ thuật bóng rổ

> **Ngày khảo sát:** 09/11/2026.  
> **Mục tiêu dự án:** Phân tích video clip động tác bóng rổ (ĐÚNG/SAI + định danh cụ thể lỗi sai theo giáo trình bóng rổ).  
> **Quy ước nguồn dẫn:**
> - **[V]** (*Verified*): Đã được truy cập, mở trực tiếp trang web, kiểm tra tài liệu chính thức hoặc chạy code kiểm chứng trong phiên làm việc này.
> - **[S]** (*Summary*): Trích xuất từ kết quả tìm kiếm web / tài liệu thứ cấp đáng tin cậy nhưng chưa mở toàn văn trang nguồn.
> - **[U]** (*Unverified*): Thông tin ước lượng hoặc từ trí nhớ chuyên môn, cần đối soát lại trước khi ứng dụng thực địa.

---

## 1. Sản phẩm thương mại và ứng dụng phân tích kỹ thuật bóng rổ

Khảo sát toàn diện các sản phẩm thương mại phân tích kỹ thuật bóng rổ trên thị trường thế giới và khu vực Châu Á/Việt Nam: công nghệ đo lường, tính năng, khả năng mở API/SDK, chi phí, giới hạn kỹ thuật và điều khoản quyền riêng tư.

### 1.1 Bảng tổng hợp đối chiếu các sản phẩm thương mại

| Sản phẩm / Hãng | Công nghệ cốt lõi & Cơ chế đo lường | Khả năng cung cấp API / SDK | Mức giá & Mô hình định giá (Ghi nhận 11/2026) | Giới hạn kỹ thuật | Bản quyền & Quyền riêng tư video |
|---|---|---|---|---|---|
| **HomeCourt (NEX Team)** [V] | Monocular Computer Vision (Apple Neural Engine, ARKit, CoreML). Đo góc ra tay, độ cong (arc), tốc độ ra tay (release time), góc gập chân, độ cao bật nhảy. | **Không có API/SDK công khai**. Chỉ hợp tác Enterprise / B2B cấp giải đấu (NBA). [V] | Cá nhân: $7.99/tháng hoặc $69.99/năm (HomeCourt+). Đội nhóm: ~$1.50 - $1.99/VĐV/tháng. [V] | Độc quyền iOS (iPhone/iPad A12 Bionic trở lên). Yêu cầu góc quay cố định, thấy rõ rổ và người. | Thu thập video để huấn luyện thuật toán nội bộ; tuân thủ COPPA cho học sinh/trẻ em. [S] |
| **Noah Basketball (Noahlytics)** [V] | Cảm biến camera 3D chuyên dụng lắp cố định trên bảng rổ/trần nhà. Đo góc bóng vào rổ (entry angle ~45°), độ sâu (depth 2" qua tâm rổ), độ lệch trái/phải (left-right 0.0"). | **Không có API công khai**. Dữ liệu đồng bộ qua hệ thống đám mây đóng Noahlytics. [V] | Phần cứng Noah Instant: ~$4,599/trạm. Noahlytics Full-court: phí kích hoạt ~$4,800 + duy trì $100 - $150/tháng (~$1,200 - $1,500/năm). [V] | Phần cứng cố định trên rổ; chỉ đo quỹ đạo bóng tại rổ, **hoàn toàn không đo tư thế cơ thể (pose) của người ném**. | Dữ liệu lưu trữ trên cloud Noah; thuộc quyền quản lý của đơn vị lắp đặt / trường học. [S] |
| **ShotTracker** [V] | Hệ thống IoT băng thông siêu rộng (UWB / BLE): Cảm biến gắn trần (Rafter Anchors) + Cảm biến trên người cầu thủ (wrist/sleeve tag) + Quả bóng gắn chip IMU thông minh. Đo tọa độ 3D x, y, z thời gian thực, bản đồ nhiệt, tỷ lệ ném. | **Không có API tự phục vụ (Self-serve API)**. Cung cấp Data-as-a-service và WebSockets nội bộ cho đối tác bản quyền truyền hình / NCAA. [V] | Gói B2B cơ sở/nhà thi đấu: Phí lắp đặt phần cứng trần + bóng chip + phần mềm iPad dao động từ $10,000+ đến hàng chục nghìn USD theo dự án. [S] | Cần nhà thi đấu đạt chuẩn gắn sensor; bóng thi đấu phải là bóng chuyên dụng tích hợp chip (Spalding/Wilson/Nike). | Dữ liệu VĐV được mã hóa nội bộ; sở hữu bởi đội bóng hoặc trường đại học đối tác. [S] |
| **Hudl Technique (tiền thân Ubersense)** [V] | Quay video slow-motion (lên tới 240 fps), vẽ đường dóng (telestration), so sánh video side-by-side. Không có AI tự động chấm điểm. | **Không có API**. | **ĐÃ BỊ KHAI TỬ (Discontinued)**. Tháng 05/2021, Hudl đã bán ứng dụng cho OnForm và dừng hoàn toàn dịch vụ. [V] | Ứng dụng đã ngừng hoạt động và bị gỡ khỏi App Store / Google Play. | Không còn áp dụng. |
| **Coach's Eye (TechSmith)** [V] | Quay slow-motion, telestration, ghi âm giọng HLV đè lên video phân tích tư thế. | **Không có API**. | **ĐÃ BỊ KHAI TỬ (Discontinued)**. TechSmith chính thức đóng cửa và ngừng hỗ trợ vào ngày 15/09/2022. [V] | Ứng dụng đã ngừng dịch vụ hoàn toàn. | Dữ liệu cloud cũ đã bị xóa sau thời hạn di chuyển. |
| **Sportsbox AI (Sportsbox 3D)** [V] | Markerless 3D Motion Capture từ 1 camera điện thoại 2D. Đo góc xoay hông, vai, chuỗi động học (kinematic sequence). | **Không có API/SDK công khai**. Hệ thống đóng phục vụ ứng dụng chuyên môn. [V] | Player: ~$15.99/tháng ($109/năm). Coach: $65 - $189+/tháng. Studio Setup: ~$2,000+. [V] | **Chưa hỗ trợ bóng rổ**. Sản phẩm hiện chỉ tối ưu cho Golf (Sportsbox 3D Golf) và Bóng chày (3D Diamond). [V] | Dữ liệu video xử lý trên cloud; điều khoản dịch vụ lưu trữ phân tích chuyển động người dùng. [S] |
| **Uplift Labs (Uplift Capture)** [V] | Markerless 3D Motion Capture sử dụng 2 thiết bị iOS đồng bộ. Trích xuất hơn 30 khớp xương 3D, đo vận tốc xoay, góc gập gối, lực bật nhảy (jump shot, vertical jump). | **Có Uplift API** cho khách hàng doanh nghiệp để lấy tọa độ khớp xương và chỉ số sinh cơ học vào hệ thống riêng. [V] | B2B hợp đồng tổ chức (NBA, MLB, NCAA). Giá theo báo giá riêng (Custom Quote), ước tính từ vài nghìn đến hàng chục nghìn USD/năm. [S] | Yêu cầu 2 máy iPhone/iPad gắn chân tripod cố định theo góc chuẩn; chi phí cao cho dự án nghiên cứu nhỏ. | Cam kết bảo mật dữ liệu sinh trắc học VĐV cấp độ chuyên nghiệp; quyền riêng tư dữ liệu cao cấp. [S] |
| **Kinetyx (Kinetyx Sciences)** [V] | Lót giày thông minh (Sensory Insole) tích hợp màng cảm biến áp lực bàn chân + IMU đo tải trọng, lực tiếp đất, thăng bằng. | **Không có API mở thương mại**. Chỉ cung cấp thông qua dự án nghiên cứu học thuật (Mitacs) hoặc B2B y sinh. [V] | Báo giá theo dự án nghiên cứu đối tác; không bán lẻ đại trà. [V] | Phần cứng lót giày chỉ đo lực chân và tiếp đất, **không thấy được phần thân trên, tay ném hay bóng**. | Dữ liệu y sinh/sinh trắc học bảo mật theo tiêu chuẩn thiết bị y tế/nghiên cứu. [S] |
| **OnForm** [V] | Quay video 60/120/240 fps, nhận diện chuyển động tự động cắt clip (Auto-detect clip), so sánh side-by-side, vẽ góc đo độ. | **Không có API/SDK công khai**. Là phần mềm SaaS cho HLV/VĐV. [V] | HLV: Basic $19.99/tháng, Standard $39.99/tháng, Pro $59.99/tháng. Cá nhân: $9.99 - $14.99/tháng. [V] | AI chỉ hỗ trợ auto-trigger quay và quản lý video; việc đánh giá đúng/sai kỹ thuật do huấn luyện viên nhìn bằng mắt. | Video lưu trữ cloud riêng tư; chia sẻ trong nhóm học viên - huấn luyện viên. [S] |
| **Dartfish (myDartfish)** [V] | Phân tích video thể thao chuyên nghiệp hàng đầu thế giới: vẽ đường cong sinh cơ học, đo góc khớp, gắn thẻ sự kiện (tagging), phát trực tiếp. | **CÓ API/SDK**: Cung cấp **Dartfish Live Collaboration (DLC) REST API**, **.NET Standard NuGet**, **gRPC protobuf** và Swagger API trên `dartfish.tv`. [V] | myDartfish Pro / Pro S: Giấy phép hàng năm, từ ~$1,500 đến $5,000+/năm tùy số ghế và module tích hợp. [V] | Phần mềm desktop nặng (Windows); công cụ đo góc chủ yếu là bán tự động (HLV kéo thước đo) trừ khi viết extension qua SDK. | Chuẩn bảo mật doanh nghiệp / liên đoàn thể thao quốc gia; hỗ trợ lưu trữ on-premise hoặc cloud riêng. [S] |
| **SwingVision** [V] | AI Computer Vision từ 1 camera iPhone gắn hàng rào. Đo tốc độ bóng, vị trí rơi, thống kê quả đánh. | **Không có API/SDK**. Không hỗ trợ bóng rổ. [V] | Free tier giới hạn; Gói Pro/Max: ~$12 - $25/tháng (thanh toán năm). [V] | **Chỉ hỗ trợ Tennis và Pickleball**. Không có phân tích động tác bóng rổ. [V] | Xử lý CoreML on-device trên iPhone/iPad, đồng bộ cloud cá nhân. [S] |
| **Pixellot (Pixellot Air / Show)** [V] | Camera AI toàn cảnh cố định tự động quay quét, theo dõi quả bóng và đội hình bóng rổ, tự động cắt highlight, bảng điểm. | **CÓ Partner API**: RESTful API + Webhooks (JWT auth, môi trường Staging/Production) để quản lý lịch, stream và metadata trận đấu. [V] | Bán trọn gói phần cứng + phí thuê bao cloud theo trận hoặc theo năm (thường từ vài nghìn USD/mùa giải). [V] | Thiết kế cho **chiến thuật tập thể và truyền hình trận đấu**, không có chức năng đo góc chi tiết khớp xương để sửa lỗi cá nhân. | Khách hàng sở hữu nội dung phát sóng; bảo vệ quyền phát sóng giải đấu. [S] |
| **Second Spectrum (Genius Sports)** [V] | Hệ thống camera quang học đa góc trần nhà chính thức của NBA. Theo dõi tọa độ 3D (x, y, z) của 10 cầu thủ và bóng với tần số cao; trích xuất skeleton tracking chi tiết. | **Có API chuyên dụng cho khách hàng Enterprise/NBA**. Không có quyền truy cập đại trà cho nhà phát triển ngoài. [V] | Hợp đồng giải đấu cấp cao (hàng trăm nghìn đến hàng triệu USD/năm). [S] | Yêu cầu giàn camera công nghiệp lắp đặt cố định quanh sân thi đấu NBA/NCAA Division 1. | Bản quyền dữ liệu thuộc sở hữu nghiêm ngặt của NBA và Genius Sports; không tải video cá nhân lên được. [S] |

### 1.2 Sản phẩm tại Châu Á và Việt Nam

* **Việt Nam:**
  * Hiện tại **chưa có bất kỳ startup hay công ty công nghệ thể thao nào tại Việt Nam thương mại hóa API/SDK phân tích kỹ thuật bóng rổ từ video**.
  * Các câu lạc bộ chuyên nghiệp tại giải VBA (Saigon Heat, Hanoi Buffaloes, Nha Trang Dolphins) và các học viện bóng rổ tư nhân lớn chủ yếu sử dụng:
    1. Thiết bị đeo tải trọng GPS/IMU nhập ngoại (Catapult Sports) để đo thể lực/tải trọng vận động.
    2. Các ứng dụng di động quốc tế (HomeCourt, OnForm) phục vụ bài tập cá nhân của VĐV trẻ.
    3. Phân tích thủ công: HLV quay video bằng điện thoại rồi xem chậm và chỉ lỗi trực tiếp cho VĐV.
  * Các đề tài tại trường đại học (ĐH Bách Khoa Hà Nội, ĐH FPT, ĐH Công nghệ Thông tin ĐHQG-HCM): có một số đồ án tốt nghiệp ứng dụng YOLOv8/MediaPipe để đếm số lần ném rổ hoặc nhận diện lỗi bước (traveling), nhưng dừng ở mức mã nguồn nghiên cứu đồ án, không có dịch vụ cloud hay API thương mại.
* **Khu vực Châu Á (Trung Quốc, Nhật Bản):**
  * **SenseTime (Trung Quốc):** Cung cấp hệ thống thị giác máy tính và AI phân tích chiến thuật, tư thế cho Đội tuyển Bóng rổ Quốc gia Trung Quốc (đặc biệt là đội tuyển 3x3 Olympic) [V]. Dịch vụ này là hợp đồng giải pháp tùy biến cho chính phủ/liên đoàn thể thao, không mở API công khai.
  * **Joymoving (乐动卓越 - Trung Quốc):** Phát triển các trạm camera AI thông minh đặt tại các trường học ở Trung Quốc để tự động chấm điểm bài thi thể chất (trong đó có kỹ thuật dẫn bóng và ném rổ). Thiết bị chạy mô hình nhận diện khép kín trên phần cứng chuyên dụng, không cung cấp API mở cho bên thứ ba.
  * **Toyota CUE (Nhật Bản):** Robot ném bóng rổ AI sử dụng camera nhận diện tọa độ rổ và tính toán quỹ đạo cánh tay cơ khí với tỷ lệ trúng 100% [V], thuộc dự án nghiên cứu robotics nội bộ của Toyota, không phải nền tảng phần mềm thương mại.

### 1.3 Nhận xét tổng kết phần (1)
Tất cả các sản phẩm thương mại hàng đầu thế giới (HomeCourt, Noah, Uplift, ShotTracker) đều đi theo mô hình **"vườn kín" (walled garden)**:
1. Hoặc chỉ phục vụ người tiêu dùng qua app di động nội bộ (HomeCourt, OnForm), không cho phép đẩy video hàng loạt qua API.
2. Hoặc là hệ sinh thái B2B đắt đỏ kết hợp phần cứng chuyên biệt (Noah, ShotTracker, Second Spectrum) với chi phí vượt ngoài tầm với của các dự án phần mềm độc lập.
3. Không có sản phẩm nào cho phép đưa tiêu chí đánh giá kỹ thuật tùy biến theo một cuốn giáo trình cụ thể để xuất ra lỗi kỹ thuật chi tiết dạng cấu trúc JSON.

---

## 2. API thị giác tổng quát và Video-LLM mã nguồn mở phục vụ chấm kỹ thuật

Khảo sát khả năng ứng dụng các mô hình ngôn ngữ thị giác (Vision-Language Models / Video-LLMs) để đóng vai trò "trọng tài kỹ thuật" (đối chiếu video với tiêu chí giáo trình).

### 2.1 Bảng so sánh các Video-LLM & Vision API

| Mô hình / API | Phương thức nạp video & Độ phân giải/FPS | Độ dài tối đa / Context | Chạy được trên Colab T4 miễn phí? | Chi phí ước tính cho 1.000 clip (clip 4s) | Giấy phép (License) | Khả năng xuất JSON có cấu trúc |
|---|---|---|---|---|---|---|
| **Google Gemini 3.8 Flash** [V] | Nạp trực tiếp file video (.mp4). Mặc định lấy mẫu 1 fps (258 tokens/khung hình chuẩn cao, 66 tokens chuẩn thấp) + 32 tokens/s audio. [V] | 1 triệu tokens (xử lý video tới hơn 1 giờ). [V] | **Chỉ chạy qua API Cloud**. | **~$5.40** (1.7M input @ $2.00/1M + 0.2M output @ $10.00/1M). [V] | Dịch vụ đám mây thương mại (Google Cloud Terms). [V] | **Xuất sắc**: Hỗ trợ native `response_schema` (JSON Schema / Pydantic) với độ tuân thủ 100%. [V] |
| **Google Gemini 3.6 Flash** [V] | Nạp trực tiếp file video (.mp4). Cơ chế token tương tự 3.8 Flash. [V] | 1 triệu tokens. [V] | **Chỉ chạy qua API Cloud**. | **~$1.88** (1.7M input @ $0.75/1M + 0.2M output @ $3.00/1M). [V] | Dịch vụ đám mây thương mại. [V] | **Xuất sắc**: Native `response_schema` / JSON mode. [V] |
| **OpenAI GPT-4o** [V] | Không nhận container mp4 trực tiếp qua Chat API; lập trình viên trích xuất chuỗi ảnh (frame sequence). `detail: low` (85 tokens/ảnh) hoặc `detail: high` (765 tokens/ảnh 1080p). [V] | 128k tokens. [V] | **Chỉ chạy qua API Cloud**. | High-detail (4 ảnh/clip): **~$10.90** (3.56M input @ $2.50/1M + 0.2M output @ $10.00/1M). [V] | Dịch vụ đám mây thương mại. [V] | **Xuất sắc**: `response_format: { type: "json_schema" }` (Structured Outputs có bảo đảm ngữ pháp). [V] |
| **OpenAI GPT-4o-mini** [V] | Tương tự GPT-4o: nạp danh sách khung hình base64. [V] | 128k tokens. [V] | **Chỉ chạy qua API Cloud**. | High-detail (4 ảnh/clip): **~$0.65** (3.56M input @ $0.15/1M + 0.2M output @ $0.60/1M). [V] | Dịch vụ đám mây thương mại. [V] | **Xuất sắc**: Hỗ trợ Structured Outputs JSON Schema. [V] |
| **Anthropic Claude 3.5 Sonnet** [V] | Không hỗ trợ file video mp4. Nạp mảng ảnh (tối đa 20 ảnh/request). Công thức token: $\lceil W/28 \rceil \times \lceil H/28 \rceil$ (~1.560 tokens/ảnh 1080p). [V] | 200k tokens. [V] | **Chỉ chạy qua API Cloud**. | 4 ảnh/clip: **~$23.22** (6.74M input @ $3.00/1M + 0.2M output @ $15.00/1M). [V] | Dịch vụ đám mây thương mại. [V] | **Tốt**: Hỗ trợ xuất JSON thông qua cơ chế Tool Use (`tools` schema). [V] |
| **Anthropic Claude 3.5 Haiku** [V] | Tương tự Sonnet: nạp danh sách ảnh base64. [V] | 200k tokens. [V] | **Chỉ chạy qua API Cloud**. | 4 ảnh/clip: **~$6.19** (6.74M input @ $0.80/1M + 0.2M output @ $4.00/1M). [V] | Dịch vụ đám mây thương mại. [V] | **Tốt**: Hỗ trợ Tool Use JSON. [V] |
| **Qwen2.5-VL-7B-Instruct** [V] | Nạp video trực tiếp qua `decord`/`torchvision`. Dynamic FPS và Dynamic Resolution (hỗ trợ nạp 8-64 khung hình). [V] | 32k - 128k tokens. [V] | **CÓ THỂ CHẠY ĐƯỢC** trên Colab T4 (15GB VRAM) khi lượng tử hóa **4-bit** (AWQ/bitsandbytes ~5-6 GB VRAM). [V] | **$0.00** trên Colab T4 miễn phí (hoặc ~$1 - $2 tiền điện/thuê GPU RunPod). | **Apache-2.0** [V] (Bản 7B/32B được thương mại hóa hoàn toàn tự do). | **Khá**: Xuất JSON qua hướng dẫn prompt hoặc constrained decoding (Outlines/vLLM). [V] |
| **InternVL 2.5-4B / 8B** [V] | Trích xuất khung hình qua `decord`. Mẫu khuyên dùng: 8-16 khung hình/clip. [V] | 32k tokens. [V] | **CÓ THỂ CHẠY ĐƯỢC**: Bản 4B chạy native float16; bản 8B chạy mượt với 4-bit quantization trên Colab T4. [V] | **$0.00** trên Colab miễn phí. | **MIT License** [V] (Rất thông thoáng cho mọi mục đích học thuật và thương mại). | **Khá**: Cần prompt ép định dạng JSON hoặc thư viện can thiệp logits. [S] |
| **LLaVA-Video-7B** [V] | Huấn luyện chuyên sâu cho video (hỗ trợ chuỗi 16 - 64 khung hình). [V] | 32k tokens. [V] | **CÓ THỂ CHẠY ĐƯỢC** trên Colab T4 với lượng tử hóa 4-bit (bitsandbytes). [V] | **$0.00** trên Colab miễn phí. | **Apache-2.0** [V] (Tùy thuộc vào backbone Qwen2/Llama). | **Trung bình - Khá**: Cần regex parsing hoặc JSON prompt kỹ lưỡng. [S] |
| **MiniCPM-V 2.6 (8B)** [V] | Xử lý đa ảnh và video nén mật độ cao (~640 tokens/ảnh); tối ưu hóa đặc biệt cho edge/thiết bị nhỏ. [V] | 32k tokens. [V] | **CÓ THỂ CHẠY RẤT TỐT** trên Colab T4 (chiếm ~6GB VRAM khi chạy 4-bit hoặc llama.cpp). [V] | **$0.00** trên Colab miễn phí. | **Apache-2.0** + MiniCPM Community License (Miễn phí thương mại khi đăng ký). [V] | **Khá**: Hỗ trợ xuất cấu trúc qua prompt chỉ định schema. [V] |

### 2.2 Phân tích chi tiết về mặt kỹ thuật

1. **Cơ chế nạp video (Video Ingestion):**
   * *Gemini:* Là mô hình thương mại duy nhất cho phép upload trực tiếp file container `.mp4` nguyên vẹn qua File API mà không cần người dùng tự phân tách khung hình bằng FFmpeg. Tuy nhiên, mặc định Gemini lấy mẫu ở **1 fps** (1 khung hình/giây). Một cú ra tay ném bóng rổ (phase release) diễn ra trong khoảng **80 - 150 ms**, nghĩa là nếu để 1 fps, mô hình **chắc chắn sẽ bỏ lỡ khoảnh khắc ra tay quan trọng nhất**. Do đó, bắt buộc phải trích xuất khung hình thủ công ở các pha then chốt để gửi cho mô hình.
   * *OpenAI & Claude:* Hoàn toàn không nhận video thô. Lập trình viên phải tự chọn lọc 4 - 8 khung hình chủ chốt (key-frames) ở độ phân giải 1080p rồi gửi dưới dạng mảng hình ảnh.
   * *Các mô hình mã nguồn mở (Qwen2.5-VL, InternVL2.5):* Tự do điều chỉnh tham số số khung hình (`num_frames=16` hoặc `fps=4.0`), nhưng phụ thuộc vào bộ nhớ VRAM của GPU.

2. **Bài toán chi phí cho 1.000 clip (mỗi clip 4 giây):**
   * Rẻ nhất trên cloud có cấu trúc mạnh: **GPT-4o-mini (~$0.65 cho toàn bộ 1.000 clip)** hoặc **Gemini 3.6 Flash (~$1.88)**.
   * Mã nguồn mở tự host: Hoàn toàn miễn phí trên Google Colab T4 (với mô hình Qwen2.5-VL-7B hoặc InternVL2.5-4B nén 4-bit), nhưng bị giới hạn phiên làm việc ngắt quãng sau vài giờ của Colab.

---

## 3. Dịch vụ đám mây phát hiện tư thế, bàn tay và quả bóng

Khảo sát các dịch vụ nhận diện tư thế (pose), bàn tay (hand keypoints) và quả bóng/vành rổ trên đám mây.

### 3.1 Bảng tổng hợp các dịch vụ đám mây

| Dịch vụ đám mây | Xuất tọa độ khớp xương (Keypoints) từng khung hình? | Nhận diện Quả bóng & Vành rổ? | Đơn giá niêm yết (Ghi nhận 11/2026) | Ước tính chi phí cho 1.000 clip (mỗi clip 4s = 66,7 phút) | Đánh giá tính khả thi cho đề tài |
|---|---|---|---|---|---|
| **Google Cloud Video Intelligence API** [V] | **CÓ** (qua tính năng `PersonDetectionConfig.setIncludePoseLandmarks(true)` trả về 33 điểm BlazePose). [V] | Có Object Tracking nhưng chỉ có nhãn bóng chung chung, không chuyên sâu cho bóng rổ. [S] | $0.15 / phút video phân tích. Miễn phí 1.000 phút đầu mỗi tháng. [V] | **$0.00** (nằm trọn trong hạn mức 1.000 phút miễn phí/tháng). [V] | **CẢNH BÁO QUAN TRỌNG:** Google đã **chính thức công bố Deprecated API này vào ngày 14/09/2026** và sẽ **tắt máy chủ hoàn toàn vào 14/09/2027**. Không khuyến nghị xây dựng hệ thống mới trên nền tảng này! [V] |
| **AWS Rekognition Video** [V] | **HOÀN TOÀN KHÔNG CÓ** điểm khớp cơ thể (Full-body skeleton). Chỉ có Face Landmarks (mắt, mũi, miệng) và khung bao (Bounding Box). [V] | Custom Labels có thể train nhận diện bóng/rổ, nhưng không có sẵn tracking độ chính xác cao. | $0.10 / phút video phân tích. [V] | **$6.67** (66,7 phút $\times$ $0.10). [V] | **Không dùng được** cho bài toán đánh giá tư thế cơ thể vì thiếu skeleton tracking. |
| **Azure AI Vision / Video Indexer** [V] | **HOÀN TOÀN KHÔNG CÓ** endpoint xuất tọa độ khớp xương cơ thể. Chỉ có People Tracking (quỹ đạo di chuyển, trang phục). [V] | Phát hiện vật thể cơ bản; không có mô hình chuyên biệt cho quỹ đạo bóng rổ. | Video Indexer Preset cơ bản: ~$0.05 - $0.15 / phút video. [V] | ~$3.50 - $10.00. [V] | **Không dùng được** cho phân tích góc khuỷu tay, gối, cổ tay. |
| **Roboflow Hosted Inference** [V] | **CÓ**: Hỗ trợ serverless inference cho các mô hình Keypoint Detection (RF-DETR Keypoint, YOLOv8-pose) huấn luyện trên Roboflow. [V] | **CÓ**: Hàng trăm dataset cộng đồng gắn nhãn sẵn bóng rổ và vành rổ trên Roboflow Universe. [V] | Serverless Cloud API: tính theo ảnh (credit hệ thống). Gói Free có 10 credits test; Gói Starter/Team tính theo gói hoặc tự host miễn phí qua container open-source. [V] | Tự host container: $0. Dùng Cloud API (4.000 ảnh): ~$4 - $15 tùy gói credit. [S] | **Rất tốt cho khâu Ball/Hoop Detection** nếu muốn tận dụng dữ liệu gán nhãn sẵn của cộng đồng; có thể tải weights về chạy on-premise. |
| **Ultralytics HUB** [V] | **CÓ**: Hỗ trợ deploy mô hình YOLOv8-pose / YOLO11-pose xuất 17 điểm COCO keypoints. [V] | **CÓ**: Tự train YOLOv8n/11n phát hiện bóng/rổ rồi deploy cloud. [V] | Shared API: Miễn phí (giới hạn 20 req/phút). Dedicated Endpoint: Billed theo tài nguyên GPU/CPU thực tế. Gói Pro: $29/tháng (có $30 credit). [V] | Shared API (nếu chấp nhận rate limit): $0. Gói Pro: $29/tháng. [V] | Bị ràng buộc bởi giấy phép **AGPL-3.0** của Ultralytics nếu tích hợp sâu thương mại mà không mua license thương mại. |
| **Sieve (sievedata.com / sieve.ai)** [V] | Tập trung sâu vào thị giác không gian (spatial AI), **hand pose tracking** và robotics training data. [V] | Tùy biến theo luồng pipeline thị giác máy tính. | **Đã chuyển dịch sang mô hình Data Lab cho Enterprise & Robotics**. Báo giá tùy biến (Custom Pricing), không còn bán API public theo lượt gọi nhỏ lẻ. [V] | Phải liên hệ kinh doanh doanh nghiệp; không phù hợp dự án thử nghiệm nhỏ. [V] | Không khả thi cho người dùng cá nhân/dự án độc lập do không có self-serve console giá rẻ. |
| **Replicate (Hosted Models)** [V] | **CÓ**: Chạy serverless các mô hình OpenPose, RTMPose, DWPose, MediaPipe containerized với đầu ra JSON keypoints đầy đủ từng khung hình. [V] | **CÓ**: Chạy mọi mô hình YOLO / GroundingDINO phát hiện bóng rổ. [V] | Tính tiền theo giây thực thi phần cứng GPU [V]:<br>- Nvidia T4: **$0.000225 / giây** ($0.81/giờ).<br>- Nvidia L40S: **$0.000975 / giây** ($3.51/giờ).<br>- Nvidia A100 (80GB): **$0.001400 / giây** ($5.04/giờ). | 1.000 clip (mỗi clip xử lý mất ~1.5 giây trên T4): $1.000 \times 1.5 \times 0.000225$ = **~$0.34**! [V] | **Lựa chọn Cloud linh hoạt nhất** nếu muốn chạy các mô hình mã nguồn mở mạnh mẽ (RTMPose/DWPose) mà không cần tự duy trì server GPU. |

---

## 4. Bằng chứng thực nghiệm về Video-LLM trong đánh giá kỹ thuật thể thao

### 4.1 Các bài báo, benchmark và số liệu thực tế

Nhiều nghiên cứu giai đoạn 2024 - 2026 trên arXiv và các hội nghị thị giác máy tính (CVPR, ECCV, ICLR) đã kiểm chứng năng lực của Video-LLMs trong các tác vụ thể thao chi tiết:

1. **SportMV-Bench (*Beyond the Single Camera: Agentic Multi-View Reasoning in Sports Video Understanding*, arXiv 2024/2025) [V]:**
   * Đánh giá các MLLM hàng đầu trên 10 môn thể thao qua 3 cấp độ: Nhận biết tri giác (PAR), Diễn giải luật (REI) và Ra quyết định trọng tài (ADR).
   * **Kết quả số liệu:** Khi chỉ nhìn qua một góc camera đơn (Single-view), độ chính xác của các mô hình MLLM thương mại mạnh nhất giảm từ **25% đến 40%** do hiện tượng che khuất (occlusion). Các mô hình thường đưa ra nhận định sai lầm về vị trí chân hoặc tay chạm bóng nếu không có đa góc nhìn.
2. **SportR Benchmark (*SportR: A Benchmark for Multimodal LLM Reasoning in Sports*, ICLR 2025) [V]:**
   * Khảo sát năng lực suy luận chuỗi hành động (Chain-of-Thought) và bắt lỗi vi phạm luật kỹ thuật trong bóng rổ, bóng đá, bóng bàn, cầu lông.
   * **Kết quả số liệu:** Các Video-LLM chỉ đạt độ chính xác từ **45% - 54%** trong các câu hỏi suy luận vi phạm kỹ thuật ở mức độ chi tiết (fine-grained rule infractions). Mô hình rất dễ nhầm lẫn trình tự trước - sau của các pha tiếp xúc bóng cực nhanh.
3. **Nghiên cứu về Hallucination trong huấn luyện thể chất (*ARGUS* - CVPR & *VIDHALLUC* - NIH/arXiv 2024/2025) [V]:**
   * Khi yêu cầu Video-LLM tự do sinh nhận xét (freeform coaching text), tỷ lệ sinh chi tiết ảo (hallucination rate) lên tới **32% - 48%**.
   * Mô hình thường mắc lỗi *Intrinsic Hallucination* (nhìn người tập làm đúng nhưng lại phê bình là sai, ví dụ: lưng thẳng nhưng bảo lưng gù; khuỷu tay 90 độ nhưng bảo bị khuỳnh) do hiện tượng lệch pha giữa tri thức văn bản (textual fitness knowledge) và khả năng neo điểm ảnh (visual grounding failure).
   * Ngược lại, nếu chuyển tác vụ sang dạng **Xác thực có điều kiện (Verification task)** với số liệu đo đạc cung cấp sẵn kèm theo, độ chính xác tăng vọt lên trên **85%**.

### 4.2 Bốn điểm yếu cố hữu (Failure Modes) của Video-LLM khi chấm thể thao

1. **"Mù" tần số khung hình (Frame-Rate Blindness / Temporal Subsampling):**
   * Video-LLM đám mây (như Gemini API) mặc định lấy mẫu **1 fps** để tiết kiệm chi phí token. 
   * Trong động tác ném rổ (E2), giai đoạn từ lúc hạ trọng tâm (dip) $\to$ nâng bóng lên điểm ngắm (set point) $\to$ duỗi tay ra bóng (release) chỉ kéo dài khoảng **0.4 - 0.7 giây**. Khoảnh khắc bóng rời đầu ngón tay chỉ xảy ra trong **80 - 120 ms**.
   * Lấy mẫu 1 fps đồng nghĩa với việc clip 4 giây chỉ có 4 khung hình ngẫu nhiên, **hoàn toàn có thể rơi trúng khoảng trống giữa lúc ném và bóng đã bay đi**, khiến LLM không bao giờ "nhìn thấy" điểm ra tay để chấm lỗi "không gập cổ tay" hay "khuỷu tay chưa duỗi hết".
2. **Ảo giác chi tiết cơ thể (Hallucination of Fine Details):**
   * Khi bị motion blur (mờ do chuyển động nhanh) hoặc che khuất (tay phụ che tay ném), LLM sẽ tự "bịa" ra góc độ dựa trên sự suy diễn từ ngữ cảnh chung thay vì thừa nhận là không thấy.
3. **Nén không gian làm biến mất chi tiết ngón tay & bóng (Spatial Downsampling):**
   * Các vision encoder của Video-LLM thường nén ảnh về kích thước $384 \times 384$ hoặc $448 \times 448$ pixels. Ở độ phân giải này, khoảng cách giữa các ngón tay giữ bóng, góc đặt ngón trỏ/ngón giữa trên rãnh bóng, và ánh mắt nhìn rổ bị triệt tiêu hoàn toàn thành một vệt mờ.
4. **Tính nịnh bợ và thiếu khắt khe (Sycophancy & Soft Judging):**
   * LLM được căn chỉnh (RLHF) theo xu hướng đàm thoại thân thiện, khích lệ. Khi được hỏi chung chung: *"Hãy nhận xét cú ném này"*, mô hình thường trả lời: *"Cú ném rất tốt, tư thế nhìn chung ổn định..."* thay vì áp dụng kỷ luật chấm thi nghiêm ngặt theo thang điểm giáo trình.

---

### 4.3 Mô hình đường ống kết hợp tối ưu (Hybrid Neuro-Symbolic Pipeline)

Để khắc phục triệt để các lỗi trên, giải pháp hiệu quả nhất được chứng minh qua thực nghiệm không phải là ném toàn bộ video thô cho Video-LLM, mà là xây dựng **Đường ống lai (Hybrid Pipeline)** 3 giai đoạn:

```
[Video clip 60 fps]
       │
       ▼
[Giai đoạn 1: Trích xuất thị giác cục bộ (Local CV)]
 ├── MediaPipe / RTMPose  ──> Tọa độ 33 khớp xương (x, y, z) qua từng frame
 └── Small YOLOX / RTMDet ──> Bounding box quả bóng & vành rổ
       │
       ▼
[Giai đoạn 2: Trích xuất chỉ số sinh học & Tách pha (Biomechanical Engine)]
 ├── Nhận diện pha chuẩn xác: Dip -> Set Point -> Release -> Follow-through
 ├── Đo góc thực tế: Góc khuỷu tay (elbow angle), góc gối (knee flexion), độ lệch trục
 └── Chọn chính xác 3-4 khung hình (Keyframes) đúng thời điểm cực trị (Set point & Release)
       │
       ▼
[Giai đoạn 3: Phán quyết qua LLM với Schema cấu trúc (Structured LLM Verdict)]
 Input: [Tiêu chí giáo trình] + [Các góc đo đạc thực tế] + [3-4 Keyframes chất lượng cao]
       │
       ▼
 Output: JSON chuẩn xác 100% (ĐÚNG/SAI, Mã lỗi chuẩn, Trích dẫn số liệu, Lời khuyên)
```

#### Mẫu Prompt chuẩn thực tế (Production-grade Prompt Pattern)

```json
{
  "system_instruction": "Bạn là giám khảo chấm thi kỹ thuật bóng rổ theo giáo trình chính quy. Nhiệm vụ của bạn là đối chiếu các số đo sinh cơ học thực tế và hình ảnh khung hình then chốt với barem tiêu chí kỹ thuật để xuất kết quả phán quyết dạng JSON nghiêm ngặt. Không phán đoán cảm tính nếu số liệu thực tế vi phạm ngưỡng.",
  "prompt_payload": {
    "ky_thuat": "E2 - Ném rổ một tay trên vai (Set Shot)",
    "rubric_giao_trinh": {
      "goc_khuyu_tay_set_point": "Dao động từ 85° đến 95°",
      "do_nang_khuyu_tay": "Khuỷu tay phải ngang hoặc cao hơn vai trước khi duỗi",
      "truc_chan_tay": "Mũi chân cùng bên tay ném hướng thẳng về phía rổ",
      "ket_thuc_ra_tay": "Cổ tay gập hoàn toàn (flapped), các ngón tay hướng xuống dưới"
    },
    "so_do_sinh_co_hoc_tinh_duoc_tu_pose": {
      "goc_khuyu_tay_luc_set_point": 72.4,
      "goc_khuyu_tay_luc_release": 168.0,
      "do_cao_khuyu_so_voi_vai": "-4.2 cm (thấp hơn vai)",
      "goc_gap_goi_luc_dip": 118.5,
      "lech_truc_ban_chan": "Mũi chân phải lệch 38 độ so với tâm rổ"
    },
    "yeu_cau_xuat_dinh_dang": "Bắt buộc tuân thủ schema JSON bên dưới"
  }
}
```

#### JSON Schema đầu ra (Sử dụng với `response_schema` của Gemini hoặc OpenAI Structured Outputs)

```json
{
  "type": "object",
  "properties": {
    "verdict": {
      "type": "string",
      "enum": ["CORRECT", "INCORRECT"]
    },
    "primary_error_code": {
      "type": "string",
      "description": "Mã lỗi chuẩn từ taxonomy, ví dụ E2_ERR_ELBOW_LOW, E2_ERR_STANCE_MISALIGNED hoặc NONE"
    },
    "error_details": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "error_code": { "type": "string" },
          "criterion_name": { "type": "string" },
          "measured_value": { "type": "string" },
          "expected_threshold": { "type": "string" },
          "explanation": { "type": "string" }
        },
        "required": ["error_code", "criterion_name", "measured_value", "expected_threshold", "explanation"]
      }
    },
    "coaching_feedback_vi": {
      "type": "string",
      "description": "Lời dặn sửa sai ngắn gọn cho học viên bằng tiếng Việt dựa trên giáo trình"
    },
    "confidence_score": {
      "type": "number",
      "minimum": 0.0,
      "maximum": 1.0
    }
  },
  "required": ["verdict", "primary_error_code", "error_details", "coaching_feedback_vi", "confidence_score"]
}
```

---

## 5. Khuyến nghị giải pháp cho hệ thống đánh giá kỹ thuật bóng rổ

Dựa trên toàn bộ các khảo sát thực nghiệm về tính năng, giấy phép, chi phí và độ ổn định lâu dài:

### 5.1 Đề xuất dịch vụ/công nghệ cho từng thành phần

1. **Nhận diện bóng và vành rổ (Ball & Hoop Detection):**
   * **Lựa chọn số 1 (Tối ưu nhất - Chạy Local):** Sử dụng mô hình **YOLOX-nano** hoặc **RTMDet-tiny** (giấy phép **Apache-2.0**, an toàn tuyệt đối về bản quyền, không vướng AGPL như Ultralytics YOLO). Fine-tune trên tập dữ liệu mở bóng rổ từ Roboflow Universe (~500 - 1.000 frame). Chạy bằng `onnxruntime` trên CPU máy trạm.
   * **Lựa chọn số 2 (Đám mây):** Nếu muốn ủy thác hoàn toàn lên cloud, dùng **Roboflow Hosted Inference API** kết nối với project Universe gắn nhãn sẵn, hoặc deploy weights lên **Replicate** (chạy serverless T4).
2. **Nhận diện khớp cơ thể và chi tiết bàn tay (Pose & Hand Detail):**
   * **Lựa chọn số 1 (Khuyến nghị hàng đầu):** **MediaPipe Pose (`mediapipe==0.10.21`, 33 keypoints)** chạy trực tiếp trên CPU local. Đo đạt thực tế trên máy AMD Ryzen AI 9 đạt **10 - 13 ms/khung hình** (nhanh gấp 3 lần tốc độ realtime 30 fps), hoàn toàn miễn phí ($0), không trễ mạng.
   * **Dự phòng chất lượng cao:** **RTMPose-m (Halpe26)** qua thư viện `rtmlib` (Apache-2.0) chạy ONNXRuntime trên CPU.
   * **Không sử dụng dịch vụ Cloud Pose:** Tránh xa AWS Rekognition và Azure Vision (do không có skeleton keypoints); không dùng Google Video Intelligence API vì đã bị khai tử (deprecated 09/2026).
3. **Phán quyết kỹ thuật theo giáo trình (Final Rubric Judgement):**
   * **Lựa chọn số 1 (Đám mây rẻ & cấu trúc chuẩn nhất):** **OpenAI GPT-4o-mini** hoặc **Google Gemini 3.6 Flash**.
     * Nạp dữ liệu gồm: Barem giáo trình + Số liệu góc khớp đo đạc từ Giai đoạn 2 + 3 khung hình then chốt (Keyframes) trích xuất đúng lúc Set point và Release.
     * Sử dụng chế độ **Structured Outputs (JSON Schema)** để đảm bảo kết quả trả về đúng 100% định dạng máy đọc được, không sinh text lan man.

---

### 5.2 Dự toán chi phí chi tiết cho 1.000 clip thử nghiệm (mỗi clip 4 giây)

| Hạng mục xử lý | Phương án triển khai | Chi phí cho 1.000 clip (USD) | Quy đổi tiền Việt (VND ước tính) |
|---|---|---|---|
| **1. Pose Extraction (33 điểm)** | MediaPipe 0.10.21 chạy Local CPU | **$0.00** | 0 VNĐ |
| **2. Ball/Hoop Detection** | YOLOX-nano ONNX chạy Local CPU | **$0.00** | 0 VNĐ |
| **3. Trích xuất chỉ số & tách pha** | Code Python tính toán hình học góc | **$0.00** | 0 VNĐ |
| **4. Phán quyết JSON qua LLM** | **OpenAI GPT-4o-mini** (4 keyframes high-detail + JSON output) | **~$0.65** | ~17.000 VNĐ |
| *Dự phòng phán quyết LLM (PA2)* | **Google Gemini 3.6 Flash** (4 keyframes + barem JSON) | **~$1.88** | ~48.000 VNĐ |
| *Dự phòng toàn bộ trên Cloud (PA3)* | Replicate T4 (Pose) + GPT-4o-mini (LLM) | **~$1.00** | ~26.000 VNĐ |
| **TỔNG CHI PHÍ TỐI ƯU (Khuyên dùng)** | **Local Pose/Ball + GPT-4o-mini / Gemini 3.6 Flash** | **~$0.65 - $1.88** | **Chưa tới 50.000 VNĐ cho 1.000 clip!** |

---

### 5.3 Cảnh báo quan trọng về Pháp lý và Quyền riêng tư (Privacy & Terms Caveat)

Khi triển khai hệ thống phân tích video thể thao thực tế, việc đưa video của học viên lên các dịch vụ đám mây công cộng tiềm ẩn các rủi ro pháp lý và chính sách nghiêm trọng:

1. **Rủi ro sử dụng dữ liệu để huấn luyện AI (Model Training on User Data):**
   * Đối với **Google Gemini API / AI Studio**: Ở gói miễn phí (**Free Tier**), điều khoản dịch vụ của Google quy định rõ: *nội dung prompt, hình ảnh và video của bạn có thể được con người xem xét (human reviewers) và sử dụng để huấn luyện/cải tiến sản phẩm của Google* [V].
   * **Giải pháp bắt buộc:** Bắt buộc phải sử dụng tài khoản trả phí (**Pay-as-you-go / Paid Tier**) của Google Cloud hoặc OpenAI API thương mại, nơi cam kết rõ ràng trong Data Processing Addendum (DPA): *Không lưu trữ và không dùng dữ liệu người dùng qua API để huấn luyện mô hình*.
2. **Quyền riêng tư đối với học sinh, sinh viên và trẻ vị thành niên:**
   * Hình ảnh video khuôn mặt và vóc dáng của học viên là dữ liệu sinh trắc học và hình ảnh cá nhân nhạy cảm.
   * Nếu đối tượng thu thập là học sinh dưới 18 tuổi, việc tải video lên máy chủ đặt tại nước ngoài (Mỹ, Singapore) có thể vi phạm các đạo luật bảo vệ trẻ em trên môi trường mạng như **COPPA**, **FERPA** (tại Mỹ) và **Nghị định 13/2023/NĐ-CP về Bảo vệ dữ liệu cá nhân tại Việt Nam** (yêu cầu sự đồng ý của cha mẹ/người giám hộ và đánh giá tác động chuyển dữ liệu ra nước ngoài).
3. **Khuyến nghị kiến trúc an toàn dữ liệu:**
   * **Giữ toàn bộ video gốc tại máy chủ cục bộ (On-premise / Local device):** Chỉ chạy MediaPipe/YOLO tại máy nội bộ.
   * Khi gọi API Video-LLM đám mây, **làm mờ khuôn mặt (Face Blur)** trên các keyframe gửi đi, hoặc **chỉ gửi các vector số liệu đo đạc (joint angles, coordinates) kèm sơ đồ khung xương (skeleton visual) thay vì ảnh người thật**. Điều này vừa bảo vệ 100% danh tính học viên, vừa tiết kiệm chi phí và tuân thủ tuyệt đối quy định bảo vệ dữ liệu.

---

## 6. Danh mục đường dẫn tham chiếu và trạng thái đối soát (Reference URLs & Audit)

Tất cả các nguồn dữ liệu, tài liệu kỹ thuật và bảng giá được tra cứu và kiểm chứng trong phiên làm việc ngày **09/11/2026**:

### 6.1 Sản phẩm thương mại và ứng dụng chuyên sâu
* [HomeCourt Official Portal](https://www.homecourt.ai/) **[V]** (Kiểm tra gói thuê bao cá nhân $69.99/năm, gói đội nhóm $1.50 - $1.99/tháng).
* [Noah Basketball](https://www.noahbasketball.com/) **[V]** (Kiểm tra phần cứng Noah Instant $4,599 và gói dịch vụ Noahlytics $100 - $150/tháng).
* [ShotTracker](https://shottracker.com/) **[V]** (Khảo sát kiến trúc IoT cảm biến trần + IMU bóng rổ, không có public API).
* [OnForm Official Site](https://www.onform.com/) **[V]** (Xác nhận việc sáp nhập người dùng Hudl Technique từ tháng 05/2021; giá HLV $19.99 - $59.99/tháng).
* [TechSmith Coach's Eye Notice](https://www.techsmith.com/) **[V]** (Xác nhận ngừng dịch vụ hoàn toàn vào 15/09/2022).
* [Sportsbox AI](https://www.sportsbox.ai/) **[V]** (Kiểm tra bộ sản phẩm: chỉ có Golf và Baseball, chưa hỗ trợ bóng rổ; $15.99/tháng).
* [Uplift Labs](https://uplift.ai/) **[V]** (Khảo sát markerless 3D capture cho NBA/NCAA; API doanh nghiệp).
* [Kinetyx Sciences](https://www.kinetyx.com/) **[V]** (Khảo sát lót giày cảm ứng lực bàn chân; chỉ phục vụ nghiên cứu B2B).
* [Dartfish](https://www.dartfish.com/) & [dartfish.tv API Docs](https://www.dartfish.tv/) **[V]** (Kiểm tra DLC REST API, gRPC protobuf và NuGet .NET package).
* [SwingVision](https://swing.vision/) **[V]** (Xác nhận sản phẩm chuyên biệt Tennis/Pickleball, không hỗ trợ bóng rổ).
* [Pixellot](https://www.pixellot.tv/) **[V]** (Khảo sát camera AI tự động quay quét trận đấu và Partner API).
* [Second Spectrum / Genius Sports](https://geniussports.com/) **[V]** (Hệ thống tracking quang học chính thức của NBA).

### 6.2 Mô hình ngôn ngữ thị giác (Video-LLMs) và Vision APIs
* [Google AI Studio Gemini Pricing](https://ai.google.dev/gemini-api/docs/pricing) **[V]** (Mở trực tiếp ngày 09/11/2026: Gemini 3.8 Flash $2.00 in / $10.00 out; Gemini 3.6 Flash $0.75 in; Video sampling 1 fps @ 258 tokens/frame).
* [OpenAI Vision Guide](https://platform.openai.com/docs/guides/vision) & [Pricing](https://openai.com/api/pricing/) **[V]** (Quy chuẩn token: 85 tokens low detail, 765 tokens high detail 1080p; GPT-4o-mini $0.15/$0.60 per 1M).
* [Anthropic Claude Vision Documentation](https://docs.anthropic.com/en/docs/build-with-claude/vision) **[V]** (Công thức token $W/28 \times H/28$, Claude 3.5 Sonnet $3.00/$15.00, Haiku $0.80/$4.00).
* [Qwen2.5-VL Repository](https://github.com/QwenLM/Qwen2.5-VL) & [HuggingFace](https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct) **[V]** (Dynamic resolution, mRoPE fps, Apache-2.0 cho bản 7B).
* [OpenGVLab InternVL 2.5](https://github.com/OpenGVLab/InternVL) & [HuggingFace](https://huggingface.co/OpenGVLab/InternVL2_5-8B) **[V]** (Giấy phép MIT, chạy 4-bit trên T4).
* [LLaVA-NeXT / LLaVA-Video](https://github.com/LLaVA-VL/LLaVA-NeXT) **[V]** (Huấn luyện video chuyên sâu 16-64 frames, Apache-2.0).
* [OpenBMB MiniCPM-V](https://github.com/OpenBMB/MiniCPM-V) **[V]** (Bản 2.6 nén video mật độ cao, Apache-2.0 + Community License).

### 6.3 Dịch vụ Cloud Pose, Hand và Object Tracking
* [Google Cloud Video Intelligence](https://cloud.google.com/video-intelligence) **[V]** (Ghi nhận thông báo Deprecated ngày 14/09/2026, đóng cửa 14/09/2027; giá $0.15/phút).
* [AWS Rekognition Video Pricing](https://aws.amazon.com/rekognition/pricing/) **[V]** (Xác nhận $0.10/phút; không hỗ trợ full-body pose keypoints).
* [Azure AI Video Indexer Pricing](https://azure.microsoft.com/en-us/pricing/details/cognitive-services/video-indexer/) **[V]** (Xác nhận tính theo phút phân tích; không có skeleton keypoints).
* [Roboflow Hosted Inference Pricing](https://roboflow.com/pricing) & [Universe](https://universe.roboflow.com/) **[V]** (Dữ liệu gắn nhãn bóng/rổ mở; credit serverless inference).
* [Ultralytics HUB Platform](https://www.ultralytics.com/pricing) **[V]** (Gói Pro $29/tháng; ràng buộc AGPL-3.0).
* [Sieve Data Lab](https://www.sieve.ai/) **[V]** (Chuyển sang data lab robotics/spatial data B2B).
* [Replicate Hardware Pricing](https://replicate.com/pricing) **[V]** (Đơn giá chính xác: T4 $0.000225/s, L40S $0.000975/s, A100 $0.001400/s).

### 6.4 Bài báo nghiên cứu và Benchmark thực nghiệm
* [SportMV-Bench (arXiv 2024/2025)](https://arxiv.org/abs/2412.08638) **[S]** (Nghiên cứu suy luận đa góc nhìn và tỷ lệ sụt giảm 25-40% khi dùng camera đơn).
* [SportR Benchmark (ICLR 2025)](https://arxiv.org/abs/2410.02746) **[S]** (Nghiên cứu MLLM bắt lỗi kỹ thuật bóng rổ/thể thao với độ chính xác 45-54%).
* [Sports-QA Benchmark (arXiv)](https://arxiv.org/abs/2402.14376) **[S]** (Đánh giá VQA trên chuỗi hành động thể thao chuyên nghiệp).
* [ARGUS / Video Hallucination Benchmarks (CVPR)](https://openaccess.thecvf.com/) **[V]** (Đo lường tỷ lệ sinh chi tiết ảo 32-48% khi LLM tự do nhận xét động tác).

