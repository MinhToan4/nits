# Hướng dẫn kết nối Google Colab (đọc file này TRƯỚC khi chạm vào Colab)

> Dành cho người dùng và cho bất kỳ phiên Claude / codex / agy mới nào. Mục tiêu: kết nối Colab **ngay**, không phải hỏi lại, không đăng nhập lại.

## 0. Tóm tắt 30 giây
1. Chạy **một lệnh kiểm tra**:
   ```
   D:\NITS\tools\colabenv\Scripts\python.exe D:\NITS\tools\colab_check.py
   ```
   Nếu cả hai tài khoản báo `KET NOI: OK` thì **đã kết nối**, bỏ qua phần đăng nhập.
2. Mọi lệnh Colab đều gọi qua file bọc `tools\colab.py` (KHÔNG gọi `colab.exe`, bị Windows App Control chặn):
   ```
   D:\NITS\tools\colabenv\Scripts\python.exe D:\NITS\tools\colab.py <lệnh>
   ```
3. Cần "khóa/mật khẩu"? **Không cần nhập gì**: token đăng nhập đã lưu sẵn trên máy (mục 2). Phiên mới chỉ cần gọi đúng cách.

## 1. Vì sao các phiên mới thường báo "không kết nối được"
| Nguyên nhân thường gặp | Cách tránh |
|---|---|
| Gọi `colab` hoặc `colab.exe` | Bị chặn. Luôn dùng `...\colabenv\Scripts\python.exe D:\NITS\tools\colab.py ...` |
| Dùng Python hệ thống, thiếu gói `colab_cli` | Dùng đúng Python trong `D:\NITS\tools\colabenv` |
| Git Bash tự đổi `/content/x` thành `D:/SETUP/Git/content/x` | Đặt `MSYS_NO_PATHCONV=1` trước lệnh |
| In tiếng Việt/ký tự lạ làm CLI lỗi (`UnicodeEncodeError`) | Đặt `PYTHONIOENCODING=utf-8` |
| Lệnh chờ nhập (stdin) làm treo | Thêm `< /dev/null` (bash) hoặc chạy nền |
| Máy Colab miễn phí bị Google thu hồi giữa chừng | Gói chạy + nén + tải về trong **một script** (mục 5), không để hở giữa các bước |
| Xin GPU trả `Service Unavailable` hoặc treo lâu | Hết GPU rảnh phía Google. Thử lại sau 1 phút (các script pipeline đã tự thử lại) |
| Tải file lớn (>50 MB) lên bị đứt | Chia gói ≤ 50 MB, tải từng phần, có thử lại |
| Cài thư viện lỗi âm thầm | Luôn kiểm tra `import ...` sau khi cài (mẫu trong `tools\colab_pipeline_balltrain.sh`) |

## 2. Khóa / token nằm ở đâu (KHÔNG chép nội dung vào file này)
| Tài khoản | File token (có `refresh_token`, tự làm mới) | Trạng thái phiên |
|---|---|---|
| **Chính** (mặc định) | `C:\Users\toanm\.config\colab-cli\token.json` | `...\sessions.json` cùng thư mục |
| **Thứ hai (Ultra)** | `D:\NITS\tools\acct_ultra\.config\colab-cli\token.json` | `...\sessions.json` cùng thư mục |

- (Bản sao khóa để khôi phục nằm ở `COLAB_KHOA_BI_MAT.md`, theo yêu cầu của người dùng.) Hai file này chứa **thông tin đăng nhập vào Google của bạn**. Tôi cố tình **không dán nội dung** vào file md này: bản sao thứ hai chỉ làm tăng nguy cơ lộ (file md dễ bị gửi đi, nén vào gói tải lên, hoặc đưa cho agent khác), mà không giúp kết nối thêm gì, vì CLI đọc thẳng từ hai đường dẫn trên.
- **Đừng** gửi, đăng, nén hay chia sẻ hai file/thư mục đó (các gói tải lên Colab đã loại chúng ra).
- Để dùng tài khoản thứ hai: đặt biến môi trường `COLAB_PROFILE_DIR=D:\NITS\tools\acct_ultra` trước lệnh (file bọc tự chuyển tài khoản).
  - PowerShell: `$env:COLAB_PROFILE_DIR="D:\NITS\tools\acct_ultra"`; quay về tài khoản chính: `Remove-Item Env:COLAB_PROFILE_DIR`
  - Git Bash: `COLAB_PROFILE_DIR='D:\NITS\tools\acct_ultra' <lệnh>`
- Lưu ý: tài khoản **Ultra không được cấp GPU qua CLI** (A100/H100/L4/G4/T4 đều bị từ chối), chỉ tạo được máy CPU. Muốn dùng GPU Ultra thì mở Colab bằng trình duyệt.

## 3. Các lệnh hay dùng (thay `PY` = đường dẫn Python trên, `W` = `D:\NITS\tools\colab.py`)
```
PY W sessions                              # liệt kê phiên đang chạy
PY W new --gpu T4 -s ten_phien             # tạo phiên GPU (bỏ --gpu = máy CPU)
PY W upload -s ten_phien file_local /content/ten_file     # mỗi file ≤ ~50 MB
PY W install -s ten_phien ultralytics rtmlib ...          # cài thư viện (nhớ kiểm tra import sau đó)
PY W exec -s ten_phien -f script.py --timeout 3400        # chạy script Python trên Colab
PY W download -s ten_phien /content/ket_qua.zip file_local
PY W stop -s ten_phien                     # TRẢ MÁY khi xong (tránh tốn hạn mức)
PY W usage                                  # xem đơn vị tính toán
```
Loại GPU hợp lệ: `T4, L4, G4, H100, A100` (tùy gói; gói miễn phí thường chỉ có T4).

## 4. Nếu token hết hạn hoặc `colab_check.py` báo "CHUA DANG NHAP"
Cách đăng nhập không cần dán mã vào cửa sổ terminal (agent nào cũng hoàn tất được):
1. Chạy nền (chọn `default` hoặc `ultra`):
   `D:\NITS\tools\colabenv\Scripts\python.exe D:\NITS\tools\colab_login_bg.py ultra`
2. Mở file `D:\NITS\tools\acct_ultra_login_url.txt` (hoặc `acct_default_login_url.txt`), copy đường link, mở bằng **cửa sổ ẩn danh**, đăng nhập đúng tài khoản, bấm đồng ý.
3. Google hiện **mã xác thực** (bắt đầu bằng `4/`). Lưu mã đó vào file `D:\NITS\tools\acct_ultra_code.txt` (hoặc `acct_default_code.txt`), nội dung chỉ gồm mã. Tiến trình nền đọc mã, ghi token mới và tự xóa file mã.
4. Chạy lại `colab_check.py` để xác nhận.
- Mã chỉ dùng **một lần**, gắn với đúng tiến trình đang chờ; link/mã cũ không dùng lại được. Đừng gửi mã vào kênh công khai.

## 5. Mẫu quy trình chạy đáng tin (đã dùng thành công nhiều lần)
`tools\colab_pipeline_balltrain.sh`, `colab_pipeline_own.sh`, `colab_pipeline_tut.sh`: tự xin GPU (thử lại tối đa 40-60 lần, cách 60 giây), chia gói tải lên, kiểm tra thư viện, chạy, **tải kết quả ngay**, rồi `stop`. Chạy nền bằng `(bash tools/<tên>.sh > tools/<tên>.log 2>&1 &)` và đọc log để xem tiến độ. Script chạy trên Colab nên in kết quả nhỏ ra log (ASCII) phòng khi máy bị thu hồi.

## 6. An toàn
- Không chép token, mã xác thực, hay đường link đăng nhập vào tài liệu, tin nhắn công khai, hay gói tải lên.
- `tools\acct_ultra` và `C:\Users\toanm\.config\colab-cli` là nơi giữ khóa: coi như mật khẩu.
- Luôn `stop` phiên khi xong. Các phiên "[?]" không tên trong danh sách là notebook bạn mở bằng trình duyệt, không phải của agent, đừng tắt.
