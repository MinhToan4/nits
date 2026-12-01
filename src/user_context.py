"""Ba-bốn câu hỏi đơn giản cho người dùng -> ngữ cảnh đã xác nhận cho bộ quy tắc (không cần gán nhãn).

Các kiểm tra bóng/sự kiện chỉ chạy khi người dùng (không phải điểm tin cậy của mô hình) xác nhận:
camera đặt thẳng, chỉ một người cùng quả bóng trong khung, tay ném, và (tùy chọn) góc quay ngang từ bên.
Thuần tính toán, vào/ra JSON; dùng lại được trong ứng dụng di động."""
QUESTIONS = [
    dict(id="tay_nem", text="Bạn ném/dẫn bằng tay nào?", choices=["phai", "trai"], optional=False),
    dict(id="camera_thang", text="Điện thoại có đặt thẳng, không nghiêng không?", choices=[True, False], optional=False),
    dict(id="mot_nguoi", text="Trong khung chỉ có một người làm động tác và bóng của người đó?", choices=[True, False], optional=False),
    dict(id="goc_ben", text="Quay ngang từ bên: người hướng về phía nào của màn hình? (bỏ qua nếu quay chính diện)",
         choices=["trai", "phai", None], optional=True),
]


def build_context(tay_nem=None, camera_thang=None, mot_nguoi=None, goc_ben=None):
    """Trả (shooting_hand, ball_context). Chỉ đặt True khi người dùng khẳng định rõ."""
    hand = {"trai": "left", "phai": "right", "left": "left", "right": "right"}.get(tay_nem)
    ctx = {}
    if camera_thang is True:
        ctx["camera_upright"] = True
    if mot_nguoi is True:
        ctx["subject_ball_verified"] = True
    if goc_ben in ("trai", "phai", "left", "right"):
        ctx["view"] = "profile"
        ctx["forward_sign"] = -1 if goc_ben in ("trai", "left") else 1
    return hand, ctx
