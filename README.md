# Đọc Sách Giọng Nói

Ứng dụng Android đọc sách thành giọng nói tiếng Việt. Có hai nguồn giọng:

1. **Giọng có sẵn trên điện thoại** (Google TTS tiếng Việt). Chạy ngay, offline nếu đã tải dữ liệu tiếng Việt.
2. **VieNeu-TTS v3 Turbo** của Phạm Nguyễn Ngọc Bảo, kèm **nhân bản giọng** từ file ghi âm mẫu 3 đến 8 giây. Model chạy ngay trên điện thoại qua Termux (offline sau lần tải model đầu).

Tính năng: thư viện sách (.txt hoặc dán văn bản), tự chia chương, nhớ vị trí đang đọc, chạm vào câu để đọc từ đó, chỉnh tốc độ, hẹn giờ tắt, đổi cỡ chữ.

## 1. Lấy APK

Vào tab **Actions**, mở lượt chạy **Build APK** mới nhất, tải `doc-sach-giong-noi-apk` ở mục **Artifacts**, giải nén ra `app-debug.apk` rồi cài vào điện thoại (cho phép cài từ nguồn không rõ).

## 2. Chạy VieNeu-TTS v3 Turbo offline trên điện thoại (Termux)

1. Cài **Termux** từ F-Droid (bản trên Google Play đã cũ).
2. Trong Termux:
   ```bash
   pkg install -y git
   git clone https://github.com/heroman124fcxfun01-debug/doc-sach-giong-noi
   cd doc-sach-giong-noi/termux
   bash setup.sh
   ```
   Script cài Python, thư viện `vieneu` và máy chủ. Bước này cần mạng và có thể mất lâu vì phải biên dịch một số gói.
3. Khởi động máy chủ:
   ```bash
   ~/vieneu-start.sh
   ```
   Lần chạy đầu sẽ tải model (khoảng 0,5 GB). Từ lần sau chạy offline. Muốn chắc chắn không dùng mạng, chạy `export HF_HUB_OFFLINE=1` trước khi khởi động.
4. Giữ Termux chạy nền, mở ứng dụng Đọc Sách Giọng Nói. Trong một cuốn sách, bấm bánh răng và chọn nguồn **VieNeu-TTS** (địa chỉ mặc định `http://127.0.0.1:8000`), bấm **Thử kết nối** rồi **Tải danh sách giọng**.

### Nhân bản giọng của bạn

Trong phần cài đặt, nhập tên giọng, chọn file ghi âm mẫu (3 đến 8 giây, đọc rõ, ít ồn; m4a, mp3 hay wav đều được), bấm **Nhân bản giọng**. Giọng mới được chọn sẵn để đọc sách.

### Máy chủ trên máy tính

Có thể chạy cùng `server/vieneu_server.py` trên máy tính (`pip install -r server/requirements.txt`), rồi nhập `http://IP-may-tinh:8000` vào ứng dụng. Khi đó cần sửa `uvicorn.run(..., host="127.0.0.1")` thành `0.0.0.0` để điện thoại truy cập được.

## 3. Giọng hệ thống tiếng Việt

Cài đặt điện thoại > Chuyển văn bản thành giọng nói > Google > tải dữ liệu giọng Tiếng Việt.

## Giới hạn hiện tại

- Script Termux chưa được kiểm tra trên điện thoại thật. Một số gói (onnxruntime, sea-g2p) có thể cần xử lý thêm tùy máy.
- Khi tắt màn hình, một số máy sẽ dừng đọc hoặc dừng Termux. Nên bật khóa thức (`termux-wake-lock`, script đã gọi sẵn) và tắt tối ưu pin cho Termux.
- VieNeu-TTS trên CPU điện thoại có thể chậm hơn tốc độ đọc. Ứng dụng tải trước 2 câu kế tiếp.
- Mới hỗ trợ file .txt.
