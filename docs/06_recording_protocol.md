# Bộ tự quay và gán nhãn bóng rổ MVP

Mục tiêu: bổ sung dữ liệu đúng/sai có kiểm soát cho G3/I1, E2, E3, D1,
C1, E4 theo [taxonomy](01_taxonomy_dong_tac.md). Kịch bản diễn là chỉ dẫn
thu dữ liệu, không phải nhãn thật. HLV chỉ gán lỗi thực sự nhìn thấy trong
video; không suy đoán nguyên nhân như “chưa hiểu nguyên lý”. G3 và I1 là
hai action_code riêng. Mọi mã và cách lưu nằm trong [schema](06_label_schema.md).

## 1. Người tham gia và thiết bị

Mục tiêu đợt đầu 30 người trưởng thành, mỗi người thực hiện đủ các action,
cả đúng và từng lỗi. Tuyển cân đối giới tự khai, chiều cao, vóc dáng, màu da,
trình độ mới/trung bình/có kinh nghiệm; mục tiêu 10 người mỗi trình độ,
ít nhất 6 người thuận tay trái nếu tuyển được. Ghi tay thuận, trình độ và
nhóm nhân khẩu học tự nguyện vào sổ quản lý hạn chế truy cập; CSV chỉ có
subject_id. Không dùng một người chỉ quay sai hoặc một nhóm chỉ quay đúng.
Nếu không đủ đa dạng, báo phân bố thực tế, không suy diễn tính đại diện.

| Hạng mục | Thiết lập bắt buộc cho mọi bảng ở phần 2 |
|---|---|
| Máy quay | Điện thoại 1080p, **60 fps**, chân máy cố định; giữ FPS gốc khi xuất file, không nội suy hoặc xuất slow motion thành 30 fps. Kiểm tra FPS thực trong công cụ; nếu máy quay VFR, chuyển sang CFR và lưu bản gốc cùng ghi chú chuyển đổi |
| Góc | Mỗi điều kiện quay **side: ngang thuần 90°** và **front: chính diện thuần 0°** so với hướng ngực ở TTCB; không dùng góc 45°. Với trượt ngang, ngực giữ hướng trước; với lên rổ, xác định theo hướng tiếp cận, đặt máy ngoài đường chạy |
| Vị trí | Ống kính ngang hông–ngực, máy cân bằng, không lia/zoom; khoảng cách người–máy 4–6 m cho tại chỗ, 6–8 m cho G3/E4 hoặc điều chỉnh xa hơn để bao trọn đường chạy. Đánh dấu chân máy, TTCB và giới hạn di chuyển trên sàn |
| Khung hình | Ngang màn hình; toàn thân từ đầu tới giày, cả tay giơ cao và bóng; chừa khoảng trống ≥10% quanh biên. Với E3/E4 phải thấy chân lúc lấy đà, giậm và tiếp đất, bóng tại lúc rời tay; với C1 thấy hướng chuyền |
| Phông/nền | Phông đơn sắc hoặc tường trơn, ít người, không gương; sàn phẳng khô; quần áo tương phản nền, thấy khớp, giày và bóng; không để màu áo dự báo nhãn |
| Ánh sáng | Đều từ phía máy hoặc hai bên, không ngược sáng, không bóng tối che tay/chân; tránh đèn nhấp nháy. Khóa nét/phơi sáng khi có thể; quay thử vẩy tay và dẫn bóng để kiểm tra nhòe |
| Hai góc | Ưu tiên hai điện thoại quay đồng thời, vỗ tay đầu lượt để đồng bộ; nếu chỉ có một máy, quay lại cùng điều kiện ở góc còn lại. Ghi rõ hai lượt không đồng thời, không giả định đồng bộ frame |
| Thời lượng | 5–10 giây/file: 1–2 giây TTCB, một lần chuyền/ném/lên rổ, rồi giữ kết thúc/tiếp đất 1–2 giây. D1 dẫn 4–6 nhịp; G3 đi 2–3 bước mỗi chiều và đổi hướng; I1 giữ 3–4 giây |

HLV hướng dẫn và quan sát tất cả lượt diễn. Khởi động, diễn ở tốc độ vừa,
nhảy thấp, không đối kháng, không dùng tải; mô phỏng mất thăng bằng bằng
dao động nhỏ có kiểm soát, không ngã. Không cố gây bong gân, tiếp đất cứng
hoặc va chạm để làm lỗi rõ hơn. Dừng khi đau, mệt hoặc không muốn tiếp tục.
Mỗi lượt chỉ nhắm một lỗi; lỗi đồng xuất hiện vẫn phải gán đầy đủ.
Trộn thứ tự đúng/sai và nghỉ giữa các cụm; chia 2–3 buổi nếu cần.

## 2. Danh sách phải quay

**Số lượng ở mỗi dòng = 4 file/người: 2 take × 2 góc side/front.**
Mỗi file có một đoạn mục tiêu. Với lỗi có nhiều biến thể, các dòng riêng
giúp giữ đủ mẫu; mã lỗi vẫn theo taxonomy. Tất cả dòng dùng camera phần 1.
“Đúng” là correct, mã lỗi rỗng; tên điều kiện trong filename chỉ phục vụ quản lý.

### G3 – Trượt ngang phòng thủ (24 file/người)

| Mã/điều kiện | Cách thực hiện để quay | Dạng đúng để đối chiếu/sửa | File |
|---|---|---|---|
| Đúng | Trượt hai chiều theo tín hiệu, chân gần hướng đi bước trước, chân kia kéo theo | Hai chân song song, trọng tâm thấp ổn định, không chéo chân/nhấp nhô, tay bên hướng đi hạ thấp | 4 |
| G3a – chậm/mất thăng bằng | Bước kéo chậm, thu chân quá gần để thân lắc nhẹ, không ngã | Giữ nền chân đủ rộng và thân ổn định khi kéo chân | 4 |
| G3a – nhấp nhô | Đứng cao lên giữa hai bước rồi hạ lại, biên độ nhỏ | Hông giữ độ cao gần ổn định qua các bước | 4 |
| G3a – chéo chân | Trượt chậm, chủ động bước chéo một lần, dừng kiểm soát | Chân sau kéo theo, không vượt chéo chân dẫn | 4 |
| G3b | Khi có tín hiệu đổi chiều, cố ý dừng một nhịp rồi mới đổi | Đổi chiều kịp tín hiệu, chân gần hướng mới dẫn trước | 4 |
| G3c | Bước sang một bên nhưng đưa tay lệch nhịp/giữ tay phía đi ở trên | Tay và chân phối hợp, tay phía đi hạ thấp | 4 |

Nhấp nhô/chéo chân là proxy quan sát được của G3a, không phải mã mới.
Tín hiệu đổi hướng phải được ghi trong hình hoặc âm thanh; không suy ra
“đổi hướng chậm” từ một clip không có thời điểm tín hiệu.

### I1 – Tư thế phòng thủ (20 file/người)

| Mã/điều kiện | Cách thực hiện để quay | Dạng đúng để đối chiếu/sửa | File |
|---|---|---|---|
| Đúng – cao | Giữ tư thế cao theo yêu cầu HLV | Chân trước–sau rộng vai, gối hơi khuỵu, cân bằng | 4 |
| Đúng – trung bình | Giữ tư thế trung bình | Chân rộng hơn vai, gối khuỵu, trọng tâm ở trong nền chân | 4 |
| Đúng – thấp | Giữ tư thế thấp | Khuỵu nhiều hơn, hai tay dang ngang chếch xuống, thân ổn định | 4 |
| I1 – đứng cao | HLV yêu cầu trung bình/thấp nhưng người diễn duỗi gối, nâng trọng tâm | Hạ về đúng tư thế được yêu cầu | 4 |
| I1 – mất thăng bằng | Chân quá hẹp, chuyển trọng tâm lệch nhẹ rồi trở lại | Nền chân đủ rộng, giữ trọng tâm giữa chân | 4 |

Ghi tư thế được yêu cầu trong notes và slate đầu clip. Tư thế cao hợp lệ
không được gán sai chỉ vì đứng cao. I1 không có mã hậu tố trong taxonomy;
dùng I1 cho lỗi, ghi biến thể vào notes.

### E2 – Ném tại chỗ một tay trên cao (28 file/người)

| Mã/điều kiện | Cách thực hiện để quay | Dạng đúng để đối chiếu/sửa | File |
|---|---|---|---|
| Đúng | Ném cự ly gần, giữ follow-through | Chân cùng bên tay ném ở trước, bóng cạnh trán ~5 cm, khuỷu hướng rổ; chân→thân→tay, gập cổ tay/miết ngón | 4 |
| E2a – chân | Đưa chân đối bên tay ném lên trước | Chân cùng bên tay ném ở trước | 4 |
| E2a – cầm bóng | Đặt bóng sâu trong lòng bàn tay, vẫn giữ bóng chắc | Đỡ và điều khiển bóng bằng bàn tay/ngón theo HLV | 4 |
| E2a – đặt bóng | Set bóng quá thấp hoặc lệch xa bên đầu | Bóng ở bên trán, khuỷu hướng rổ, tay kia đỡ | 4 |
| E2b | Hạ khuỷu, duỗi cẳng tay sớm tạo đường ra bóng thấp | Nâng khuỷu và ra bóng lên cao đúng nhịp | 4 |
| E2c | Kết thúc tay thẳng cổ tay, không vẩy/miết ngón | Gập cổ tay, bóng rời trỏ–giữa; giữ kết thúc | 4 |
| E2d | Giữ chân/thân gần bất động, ném chủ yếu bằng tay | Duỗi chân rồi thân rồi tay liền mạch | 4 |

### E3 – Nhảy ném một tay (20 file/người)

| Mã/điều kiện | Cách thực hiện để quay | Dạng đúng để đối chiếu/sửa | File |
|---|---|---|---|
| Đúng | Nhảy thấp, thẳng đứng, ra bóng ở đỉnh | Đạp hai chân, bóng từ thắt lưng lên đầu, tay đỡ rời khi tay ném duỗi; tiếp đất cân bằng | 4 |
| E3a – muộn | Giữ bóng qua đỉnh nhảy rồi mới thả khi bắt đầu hạ xuống | Thả bóng gần đỉnh nhảy | 4 |
| E3a – cầm không chắc | Chỉnh lại bóng một lần khi đưa lên, chỉ nhảy rất thấp | Giữ chắc bóng trong quá trình đưa lên, tay phụ đỡ | 4 |
| E3b | Nhảy rồi mới đưa bóng lên, cố ý tách rời nhịp chân và tay | Phối hợp nâng bóng–đạp chân–duỗi tay liên tục | 4 |
| E3c | Nhảy thấp có trôi về trước trong vùng đã đánh dấu an toàn | Nhảy thẳng lên, ít trôi ngang, tiếp đất ổn định | 4 |

Không lấy bóng thiếu lực làm bằng chứng duy nhất cho E3b. Quan sát toàn
chuỗi phối hợp. Biến thể ném sớm trước đỉnh được ghi notes khi quay bổ sung;
không tự tạo mã E3d cho phần mô tả không đánh mã trong taxonomy.

### D1 – Dẫn bóng (24 file/người)

| Mã/điều kiện | Cách thực hiện để quay | Dạng đúng để đối chiếu/sửa | File |
|---|---|---|---|
| Đúng | Một take tại chỗ, một take tiến chậm, 4–6 nhịp mỗi take | Gối khuỵu, mắt quan sát, tay xòe/cổ tay thả lỏng, bóng ngang thắt lưng ở trước-bên chân cùng tay, tay kia che | 4 |
| D1a | Cố ý giữ cổ tay cứng, đập bóng bằng lòng tay ở tốc độ chậm | Cổ tay linh hoạt, tiếp xúc/đẩy bóng có kiểm soát | 4 |
| D1b | Cho một nhịp bật lệch để mất kiểm soát, không chạy đuổi nguy hiểm | Giữ quỹ đạo bóng trong vùng tay kiểm soát | 4 |
| D1c | Cúi đầu nhìn bóng suốt vài nhịp | Ngẩng đầu quan sát phía trước | 4 |
| D1d | Dẫn bóng ngay trước mặt/giữa hai chân, không đổi tay | Bóng trước-bên cạnh chân cùng tay dẫn | 4 |
| D1e | Để tay không dẫn buông sát thân | Tay tự do tạo tư thế bảo vệ bóng | 4 |

Với các dòng lỗi cũng quay một take tại chỗ và một take tiến chậm mỗi góc;
đánh dấu vùng di chuyển để không ra khỏi khung.

### C1 – Chuyền hai tay trước ngực (16 file/người)

| Mã/điều kiện | Cách thực hiện để quay | Dạng đúng để đối chiếu/sửa | File |
|---|---|---|---|
| Đúng | Chuyền cho người hỗ trợ ở cự ly gần, ngoài vùng tay/chân mục tiêu | Chân trước–sau, gối khuỵu, bóng trước bụng trên; chân sau đạp, thân→tay, cổ tay đẩy; hai lưng bàn tay hướng vào nhau lúc kết thúc | 4 |
| C1a – cổ tay | Đẩy bằng cánh tay, giữ cổ tay cứng | Duỗi tay rồi đẩy/gập cổ tay đúng kết thúc | 4 |
| C1a – cầm sai | Ôm bóng bằng lòng tay, vị trí tay lệch có kiểm soát | Cầm chắc hai bên bóng, ngón tay mở theo HLV | 4 |
| C1b | Duỗi tay trước, chân/thân mới chuyển động sau | Lực nối tiếp chân→thân→vai→khuỷu→cổ tay | 4 |

### E4 – Di động hai bước ném một tay trên cao (20 file/người)

| Mã/điều kiện | Cách thực hiện để quay | Dạng đúng để đối chiếu/sửa | File |
|---|---|---|---|
| Đúng | Dẫn vào chậm, bắt/giữ bóng, hai bước rồi bật thấp lên rổ | Bước 1 dài-thấp, bước 2 ngắn, giậm chân đối bên tay ném, nâng đùi, bóng từ thắt lưng lên vai, ra ở đỉnh, hai chân tiếp đất cùng lúc | 4 |
| E4a | Sau khi đã giữ bóng rõ ràng, thêm một bước trước giậm ở tốc độ đi bộ | HLV kiểm tra mốc giữ bóng và chuỗi hai bước, chân giậm đúng bên | 4 |
| E4b | Tăng nhịp tay vội, thả bóng sau đỉnh ở cú bật thấp có trôi nhẹ | Bước và bật có kiểm soát, đưa bóng và thả gần đỉnh | 4 |
| E4c | Đưa bóng lên thiếu tay đỡ, chỉ thực hiện chậm và thấp | Tay kia hỗ trợ giữ chắc bóng khi đưa lên | 4 |
| E4d | Tách nhịp bước–nâng đùi–nâng bóng, không cố nhảy cao | Chuỗi toàn thân liên tục từ bước đến giậm và ra bóng | 4 |

E4a cần thấy cả bóng và bàn chân từ trước lúc giữ bóng đến giậm; nếu bị
che hoặc mất frame thì uncertain. Không gán chạy bước chỉ từ số chân chạm
đất khi chưa biết mốc giữ bóng. Với người thuận trái, đảo tay/chân tương ứng.

Tổng tối thiểu **152 file/người**, 30 người = **4.560 file**, gồm 36 file đúng
và 116 file lỗi/người. Đây là mục tiêu thu, không phải số nhãn hợp lệ cam kết.
Quay lại các file thiếu sáng, cắt chân, sai góc, không thực hiện được điều kiện.
Quay thử 2 người trước để HLV rà độ rõ của từng lỗi; không tăng mức nguy hiểm
để đạt chỉ tiêu. Có thể quay thêm lỗi phối hợp tự nhiên sau bộ lỗi đơn.

## 3. Tên file và kiểm kê

Lưu tại `data/raw/<subject_id>/`. Ví dụ:
`S001_E2_side_20261109_E2b_T01.mp4` và
`S001_E2_front_20261109_correct_T02.mp4`.
Sáu trường: subject, action, view, ngày YYYYMMDD, điều kiện, take.
Điều kiện không chứa dấu gạch dưới; dùng `E2a-grip`, `I1-high-correct`,
`G3a-bob` cho biến thể. Take tăng liên tục trong cùng subject/action/view/ngày/
điều kiện, không ghi đè. clip_id là toàn bộ tên không đuôi file.
Tên thật chỉ nằm trong hồ sơ đồng ý riêng; cùng người dùng một subject_id
qua mọi ngày, góc, tay thuận và lần quay. Không tái dùng mã người đã rút.

Người quay kiểm kê từng dòng bảng, số take, góc, FPS, tay thuận, tư thế I1,
sự cố và clip quay lại. Giữ file gốc, không cắt để che lỗi phụ. CSV ghi mốc
đoạn mục tiêu; một segment nên bao trọn chuẩn bị–thực hiện–kết thúc.
Để chấm mù, điều phối viên có thể cung cấp bản xem đổi tên bằng mã ngẫu nhiên
và giữ bảng ánh xạ; không cho HLV xem cột điều kiện dự kiến khi chấm.
Nếu dùng tên gốc trong công cụ, điều kiện vẫn chỉ là gợi ý thu và cần ghi
hạn chế thiên lệch này trong báo cáo.

## 4. Mẫu đồng ý tham gia (điền và ký trước khi quay)

**PHIẾU ĐỒNG Ý QUAY VÀ SỬ DỤNG DỮ LIỆU BÓNG RỔ**

Tên dự án/đơn vị: ____________________. Người phụ trách: ____________________.
Liên hệ để hỏi/rút dữ liệu: ____________________.
Họ tên người tham gia: ____________________. Mã ẩn danh: ____________________.
Ngày quay dự kiến: ____________________. Thời hạn lưu dữ liệu đến: ____________________.

Tôi xác nhận đã đủ 18 tuổi và đã được giải thích mục tiêu xây dựng, đánh giá
hệ thống nhận xét kỹ thuật bóng rổ. Tôi đồng ý được quay hình toàn thân,
khuôn mặt và bóng; có thể thu âm tín hiệu hướng dẫn. Tôi hiểu có các lượt
đúng và các lượt mô phỏng lỗi nhẹ dưới hướng dẫn HLV. Tôi tự nguyện tham gia,
có thể bỏ bất cứ động tác nào hoặc dừng ngay mà không bị bất lợi. Tôi sẽ
báo nếu đau, khó chịu hoặc mệt; nhóm quay sẽ dừng theo yêu cầu của tôi.

Video, điểm khớp trích xuất và nhãn được dùng cho nghiên cứu, huấn luyện và
đánh giá hệ thống trong phạm vi dự án. Video có thể nhận diện tôi; mã ẩn
danh không bảo đảm ẩn danh hình ảnh. Chỉ nhóm dự án và HLV được phân quyền
truy cập; hồ sơ có tên/liên hệ được lưu tách biệt và không đưa vào tập nhãn.
Nhóm dự án không công bố video nhận diện được hoặc chuyển cho bên ngoài
nếu chưa có đồng ý riêng. Dữ liệu được xóa hoặc rà soát gia hạn khi hết thời
hạn ghi trên phiếu; không lưu vô thời hạn mặc định.

Tôi có thể yêu cầu rút dữ liệu qua liên hệ ở trên bằng mã người tham gia.
Nhóm sẽ xác nhận, ngừng dùng và xóa video/nhãn/đặc trưng còn kiểm soát được
trong 30 ngày, đồng thời loại khỏi các bản chia tập tiếp theo. Tôi hiểu
không thể tự động hoàn tác ảnh hưởng đã nằm trong mô hình đã huấn luyện;
nhóm sẽ giải thích phạm vi xử lý khi nhận yêu cầu. Phiếu này không cho phép
công bố công khai video của tôi; công bố cần một phiếu lựa chọn riêng.

Tôi đã được đọc/giải thích nội dung, có cơ hội đặt câu hỏi và nhận bản sao.
Chữ ký người tham gia: ____________________ Ngày: ____________________.
Chữ ký người giải thích/đại diện nhóm: ____________________ Ngày: ____________________.

Chỉ nhận người trưởng thành trong đợt MVP này. Không quay khi các mục đích,
liên hệ hoặc thời hạn lưu còn để trống. Cất phiếu ký và bảng ánh xạ mã trong
kho có phân quyền riêng; không commit vào repo hoặc để trong thư mục raw.

## 5. Gán nhãn, chia tập và chấm kép

1. HLV thống nhất tiêu chí từ taxonomy và quay thử; cùng rà 20–30 clip pilot,
   đặc biệt các lỗi có chữ “nhịp”, “muộn”, “không chắc”. Khóa phiên bản schema
   trước đợt chấm chính. Pilot hiệu chuẩn không đưa vào phép đo đồng thuận.
2. HLV01 chấm tất cả clip, chọn mốc đầu/cuối và lưu theo schema. Đặt confidence
   thấp nếu biên giới lỗi mơ hồ; thiếu bằng chứng dùng uncertain. Điều phối
   viên cung cấp cùng segment boundaries cho HLV02 để so sánh cùng đơn vị.
3. Chọn trước **20% clip**, `ceil(0,2 × N)` theo seed 42, phân tầng theo người,
   action, góc và điều kiện thu (đúng/từng lỗi), lấy mẫu tỷ lệ và bảo đảm có
   cả hai góc/các action nếu kích thước cho phép. Với 4.560 file là 912 file.
   Giữ danh sách clip_id cố định trong sổ QA. Hai góc cùng lượt có tương quan:
   báo cả số người và số lượt độc lập trong kết quả. Nếu một clip có nhiều
   segment thì HLV02 chấm tất cả segment của clip đã chọn.
4. HLV02 chấm độc lập, không thấy nhãn/confidence/notes của HLV01 hoặc kịch
   bản lỗi. Dùng CSV riêng rồi ghép cùng header; khác coach_id nên không bị
   coi là trùng nhãn. Khi gộp, giữ nguyên cùng clip_id/start_s/end_s.
5. Trước phân xử, tính **Cohen κ** cho verdict ba lớp trên tất cả cặp; thêm
   κ nhị phân có/không cho từng error_code trong action tương ứng, chỉ dùng
   cặp hai coach đều không uncertain. Báo số cặp bị loại. Không coi toàn bộ
   chuỗi nhiều lỗi là một lớp và không cộng mọi action vào một κ nhị phân.
   Với ma trận đếm nᵢⱼ, N cặp: pₒ = Σnᵢᵢ/N, pₑ = Σ(nᵢ·/N)(n·ᵢ/N),
   κ = (pₒ − pₑ)/(1 − pₑ). Nếu N=0 hoặc pₑ=1, báo “không xác định”,
   không ghi κ=1. Báo kèm tỷ lệ đồng thuận thô, ma trận nhầm lẫn, số mẫu,
   tỷ lệ từng lỗi và kết quả theo action/view. Lỗi hiếm có thể làm κ thấp
   dù đồng thuận thô cao; không giấu trường hợp không xác định.
6. Mục tiêu nội bộ κ verdict ≥0,80; với từng lỗi ≥0,70 khi có đủ mẫu dương
   và âm. Đây là ngưỡng vận hành của dự án. Nếu thấp, rà định nghĩa và clip
   bất đồng, hiệu chuẩn lại, rồi chấm độc lập một mẫu mới để kiểm tra;
   không dùng nhãn sau thống nhất để báo κ độc lập.
7. HLV thứ ba hoặc hai HLV phân xử sau khi đã tính κ. Lưu bản phân xử với
   coach_id `ADJ01`, giữ hai nhãn gốc để kiểm toán. Khi train/evaluate dùng
   bản phân xử nếu có, còn lại dùng HLV01; không biến ba dòng coach thành
   ba mẫu huấn luyện. Clip unresolved/uncertain không dùng làm nhãn cứng.
8. Chia **theo người** 70/15/15, seed 42: 30 người → 21 train, 5 val, 4 test
   theo quy tắc làm tròn phần dư của công cụ. Phân tầng xấp xỉ theo action,
   verdict và lỗi; mọi góc, buổi quay, take, segment, coach của một người
   phải ở cùng tập. Khóa tập test trước huấn luyện; không dùng test để sửa
   rule/ngưỡng. Cân bằng đa dạng khi tuyển người và kiểm tra lại phân bố
   sau chia; công cụ không có cột nhân khẩu học nên không tự cân bằng chúng.
9. Chạy validator trước chia và sau chia theo lệnh trong schema. Khi thêm
   người/dữ liệu, tạo phiên bản CSV/split mới có ghi seed, ngày và checksum;
   không âm thầm chia lại benchmark cũ. Split thiếu lớp phải được báo và
   giải quyết bằng thu thêm người, không bằng đưa clip cùng người sang tập khác.
