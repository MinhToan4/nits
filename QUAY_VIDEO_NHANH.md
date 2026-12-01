# Quay video thử nghiệm đầu tiên (bản 1 trang)

Bản đầy đủ (7 động tác, 132 clip/người, mẫu đồng ý tham gia) nằm ở `docs/06_recording_protocol.md`. **Bản này là đợt quay thử nhỏ** để chạy thử cả hệ thống với dữ liệu thật và biết chỗ nào còn yếu, trước khi đầu tư quay lớn.

## Mục tiêu và giới hạn trung thực
- Đủ để: kiểm tra hệ thống chạy từ video đến kết luận, thấy lỗi nào bắt được/không bắt được, và **có thêm khung bóng để huấn luyện lại**.
- **Chưa đủ để báo "độ chính xác X%"**: cần khoảng vài trăm clip có nhãn của huấn luyện viên. Đợt này cho ta ước lượng thô.

## Ai và quay bao nhiêu
- **2–3 người** (khác thể hình, có người thuận tay trái nếu được). Mỗi người quay đủ ba động tác dưới đây.
- Mỗi động tác: **6 clip đúng + 6 clip sai cố ý** (mỗi kiểu lỗi 2 clip). Tổng khoảng **36 clip/người**, **100–110 clip** cho 3 người, mất khoảng 1,5 giờ.

## Ba động tác và các lỗi cần diễn
| Động tác | 6 clip ĐÚNG | 6 clip SAI (mỗi lỗi 2 clip) |
|---|---|---|
| **Ném 1 tay tại chỗ (E2)** | Ném đúng kỹ thuật, khuỷu dưới bóng, chân cùng bên tay ném đứng trước | (1) **Khuỷu tay mở ra ngoài** (2) **Khuỷu tay thấp**, bóng đưa ngang ngực (3) **Chân sai**: chân đối bên tay ném đứng trước |
| **Trượt ngang phòng thủ (G3)** | Hạ thấp, trượt không nhấp nhô, tay giơ cao + tay dang ngang | (1) **Đứng quá cao**, gối gần thẳng (2) **Bắt chéo chân** khi trượt (3) **Nhấp nhô** lên xuống mỗi bước |
| **Dẫn bóng tại chỗ (D1)** | Gối khuỵu, mắt nhìn phía trước, bóng bên cạnh người | (1) **Cúi nhìn bóng** (2) **Đứng thẳng**, gối không khuỵu (3) **Bóng ở trước mặt**, giữa hai chân |

Các lỗi trên chọn vì **khung xương nhìn thấy được** (không cần xét ngón tay). Làm sai **rõ ràng**, không tinh vi, cho đợt đầu.

## Cách đặt máy quay (quan trọng nhất)
1. **Điện thoại đặt cố định** trên chân máy hoặc dựa chắc vào vật, **không cầm tay**, không zoom.
2. **Nằm ngang**, độ cao **ngang ngực** (khoảng 1,2 m), cách người **4–5 mét**.
3. Quay **góc nghiêng 90 độ** (nhìn ngang vào người). Nếu có máy thứ hai: một máy **chính diện** (đối diện người).
4. **Thấy toàn thân từ đầu đến chân và quả bóng** trong suốt clip, chừa chỗ hai bên.
5. Chỉnh **60 khung hình/giây** nếu có (không có thì 30 cũng được), độ phân giải 1080p.
6. **Chỉ một người trong khung**, nền đơn giản, ánh sáng tốt, **không ngược sáng**. Mặc áo màu **khác** màu bóng cam.
7. Mỗi clip dài **5–8 giây**: đứng yên 1 giây, thực hiện **một lần** động tác (trượt và dẫn bóng thì 4–5 nhịp), đứng yên 1 giây.

## Đặt tên file (để công cụ nhận ra)
`<mã người>_<động tác>_<đúng|sai>_<lỗi>_<số>.mp4`, ví dụ `P01_E2_sai_khuutaymo_02.mp4`, `P01_G3_dung_01.mp4`.
Mã người P01, P02, P03. Lỗi: `khuutaymo`, `khuutaythap`, `chansai`, `dungcao`, `chancheo`, `nhapnho`, `cuinhin`, `dungthang`, `bongtruoc`.

## Sau khi quay xong
1. Bỏ tất cả file vào `D:\NITS\data\own_clips\` và báo tôi.
2. Tôi chạy tự động: khung xương → bóng → bộ chấm cho từng clip, rồi lập bảng "kết luận của máy so với nhãn khi quay" để xem lỗi nào bắt được.
3. **Nhờ một huấn luyện viên hoặc giảng viên bóng rổ xem lại** khoảng 20–30 clip (đặc biệt các clip làm sai nhẹ), xác nhận nhãn ĐÚNG/SAI. Công cụ gán nhãn nằm ở `tools\label_clips.py`.
4. Nếu có thể, gán thêm **bóng** trên khoảng 100 khung hình từ clip mới bằng công cụ trình duyệt đã dùng (tôi sẽ dựng lại cho bộ clip này).

## Lưu ý
- **Người tham gia là trẻ em hay người ngoài thì cần được đồng ý** (mẫu ở `docs/06_recording_protocol.md` mục 4). Với người trong nhóm của bạn tự nguyện thì cũng nên có xác nhận đơn giản.
- Mục tiêu là **lỗi diễn có chủ đích rõ ràng**. Lỗi tự nhiên của người mới tập có giá trị hơn nhưng khó gán nhãn hơn, để đợt sau.
