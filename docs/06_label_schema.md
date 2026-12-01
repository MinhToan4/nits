# Schema gán nhãn MVP

CSV UTF-8, có header đúng thứ tự dưới đây. Một dòng là một đoạn hành động
do một coach chấm; nhiều coach được chấm cùng clip và cùng mốc thời gian.
Không đưa tên thật hoặc thông tin liên hệ vào CSV.

| Cột | Quy định |
|---|---|
| clip_id | Tên file không phần mở rộng, duy nhất toàn bộ kho |
| subject_id | Mã ẩn danh S001…; một người giữ một mã qua mọi buổi |
| action_code | G3, I1, E2, E3, D1, C1, E4; không dùng chuỗi G3/I1 |
| view | side = chính ngang 90°, front = chính diện 0° |
| fps | FPS thực đo từ video, số hữu hạn > 0; mục tiêu quay 60 |
| start_s | Giây bắt đầu, tính từ 0, bao gồm frame đầu |
| end_s | Giây kết thúc, không bao gồm frame tại mốc này; lớn hơn start_s |
| verdict | correct, incorrect, uncertain |
| error_codes | Rỗng nếu correct/uncertain; incorrect cần ≥1 mã đúng action, phân cách bằng dấu ; không khoảng trắng |
| coach_id | Mã coach, ví dụ HLV01; ADJ01 cho bản đã phân xử |
| confidence | Số từ 0 đến 1, độ tự tin của người chấm |
| notes | Tùy chọn; ghi che khuất, thiếu bằng chứng, biến thể lỗi, tay thuận; CSV tự quote dấu phẩy/xuống dòng |

`uncertain` dùng khi không thấy rõ tay/bóng/chân hoặc không đủ bằng chứng;
không ép thành correct. Nhãn phản ánh điều quan sát được, không lấy kịch bản
diễn làm đáp án. Bóng vào rổ không đồng nghĩa đúng kỹ thuật. Với nhiều lỗi,
chọn mọi mã quan sát được. Mỗi clip có thể có nhiều đoạn không trùng nhau;
không lưu hai lần cùng clip/start/end/coach. FPS và metadata clip phải nhất quán.

Khối JSON sau là nguồn menu cho công cụ; giữ đồng bộ với docs/01_taxonomy_dong_tac.md.
I1 trong taxonomy chưa có hậu tố lỗi: quy ước dùng chính mã `I1` cho lỗi
“mất thăng bằng/đứng cao”, mô tả biến thể trong notes; không tự tạo I1a/I1b.

```json
{
  "columns": ["clip_id", "subject_id", "action_code", "view", "fps", "start_s", "end_s", "verdict", "error_codes", "coach_id", "confidence", "notes"],
  "required": ["clip_id", "subject_id", "action_code", "view", "fps", "start_s", "end_s", "verdict", "coach_id", "confidence"],
  "views": ["side", "front"],
  "verdicts": ["correct", "incorrect", "uncertain"],
  "actions": {
    "G3": {"G3a": "Chậm, mất thăng bằng", "G3b": "Đổi hướng chậm", "G3c": "Tay chân không nhịp"},
    "I1": {"I1": "Mất thăng bằng hoặc đứng cao so với tư thế yêu cầu"},
    "E2": {"E2a": "Cầm/đặt bóng/TTCB sai", "E2b": "Đường bóng thấp, khuỷu không nâng", "E2c": "Không gập cổ tay, miết ngón", "E2d": "Không phối hợp lực toàn thân"},
    "E3": {"E3a": "Bóng ra muộn, cầm không chắc", "E3b": "Không nhịp, lực yếu", "E3c": "Lao người về trước"},
    "D1": {"D1a": "Cổ tay cứng, tiếp xúc sai", "D1b": "Mất bóng", "D1c": "Nhìn bóng", "D1d": "Bóng trước mặt/giữa người", "D1e": "Không dùng tay kia bảo vệ"},
    "C1": {"C1a": "Không dùng cổ tay/cầm bóng sai", "C1b": "Tay chân thân không nhịp"},
    "E4": {"E4a": "Bước sai, chạy bước", "E4b": "Vội, lao người, bóng muộn", "E4c": "Bắt bóng không chắc, tay kia không đỡ", "E4d": "Không phối hợp toàn thân"}
  }
}
```

Chạy từ thư mục gốc repo:

```powershell
python tools/label_clips.py --clips data/raw --csv data/labels.csv --coach HLV01
python tools/make_split.py data/labels.csv --output data/splits.json --seed 42
python tools/validate_labels.py data/labels.csv --splits data/splits.json
```

Tên file theo protocol cho phép tự lấy subject/action/view. Công cụ đọc video
để lấy FPS; Space phát/dừng, a/d lùi/tiến 1 frame, j/l lùi/tiến 1 giây,
s đặt đầu đoạn, e đặt cuối đoạn (sau frame hiện tại), m mở menu trong terminal
để chọn verdict/mã lỗi/confidence/notes, w lưu CSV, n clip tiếp, q thoát.
Đặt focus về cửa sổ video sau khi nhập terminal. Các phím seek dừng phát.
Khi mở lại, các clip đã được coach hiện tại lưu sẽ bị bỏ qua; dùng
`--include-labelled` nếu cần thêm đoạn vào clip đó. Không lưu nhãn đang sửa
khi thoát. Nếu cần sửa nhãn đã lưu, chỉnh đúng dòng CSV rồi chạy validator.
Menu và trình xác thực chỉ dùng Python stdlib; cửa sổ xem cần opencv-python
với GUI và máy có màn hình (không dùng bản headless).

`splits.json` là object có ba danh sách subject_id: train, val, test.
Tất cả góc quay, buổi quay, đoạn và nhãn coach của một người thuộc một tập.
Tỷ lệ mặc định 70/15/15 theo số người, seed cố định; phân tầng xấp xỉ theo
action/verdict/mã lỗi, đếm mỗi đoạn một lần dù có nhiều coach. Nếu có ADJ01,
dùng nhãn phân xử; nếu chưa có, chọn coach_id nhỏ nhất để tái lập kết quả.
Không bảo đảm đủ mỗi lỗi trong mọi tập khi số người ít; kiểm tra thống kê in
ra và thu bổ sung người cho lỗi hiếm. Không đổi seed dựa trên điểm mô hình.
Validator kiểm tra cấu trúc, miền giá trị, mã đối chiếu taxonomy, metadata,
trùng nhãn và rò rỉ/thiếu/thừa người trong split; không mở video nên không
xác minh end_s nằm trong thời lượng hay nội dung kỹ thuật của clip.
