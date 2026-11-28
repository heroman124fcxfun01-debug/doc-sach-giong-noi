# Đọc Sách Giọng Nói

Ứng dụng Android đọc sách thành giọng nói tiếng Việt, kiểu Lazibook. Có hai nguồn giọng:

1. **Giọng có sẵn trên điện thoại** (Google TTS tiếng Việt). Chạy ngay, không cần mạng.
2. **VieNeu-TTS** của Phạm Nguyễn Ngọc Bảo. Model chạy trên máy tính hoặc máy chủ của bạn, ứng dụng gửi từng câu sang để lấy giọng.

Tính năng: thư viện sách (.txt hoặc dán văn bản), tự chia chương, nhớ vị trí đang đọc, chạm vào câu để đọc từ đó, chỉnh tốc độ, hẹn giờ tắt, đổi cỡ chữ.

## 1. Xuất file APK qua GitHub

1. Tạo repository mới trên GitHub (private hoặc public đều được).
2. Giải nén thư mục này và đẩy toàn bộ lên nhánh `main`:
   ```bash
   git init
   git add .
   git commit -m "Ung dung doc sach"
   git branch -M main
   git remote add origin https://github.com/<ten-ban>/doc-sach-giong-noi.git
   git push -u origin main
   ```
3. Vào tab **Actions** của repository, workflow **Build APK** sẽ tự chạy (khoảng 5 đến 10 phút). Có thể bấm **Run workflow** để chạy lại.
4. Khi xong, mở lượt chạy, kéo xuống mục **Artifacts**, tải `doc-sach-giong-noi-apk` về, giải nén ra `app-debug.apk`.
5. Chép file APK vào điện thoại, cho phép cài từ nguồn không rõ và cài đặt.

Đây là bản debug, đủ để dùng cá nhân. Muốn đưa lên Google Play cần thêm bước ký bản release.

## 2. Dùng giọng VieNeu-TTS

Trên máy tính (cùng mạng Wi-Fi với điện thoại):

```bash
cd server
pip install -r requirements.txt
python vieneu_server.py
```

Máy chủ chạy ở cổng 8000. Trong ứng dụng: mở sách, bấm biểu tượng bánh răng, chọn nguồn **VieNeu-TTS**, nhập địa chỉ dạng `http://192.168.1.10:8000` (IP máy tính của bạn), bấm **Thử kết nối**.

Nếu bạn đã chạy server VieNeu bằng Docker (có GPU), đặt biến môi trường trước khi chạy:

```bash
VIENEU_API_BASE=http://IP-MAY-GPU:23333/v1 python vieneu_server.py
```

Muốn dùng ngoài nhà, đưa máy chủ lên VPS hoặc dùng tunnel (ví dụ Cloudflare Tunnel) rồi nhập địa chỉ https vào ứng dụng.

## 3. Giọng hệ thống tiếng Việt

Nếu ứng dụng báo chưa có giọng tiếng Việt: Cài đặt điện thoại > Chuyển văn bản thành giọng nói > chọn Google > tải dữ liệu giọng Tiếng Việt.

## Giới hạn hiện tại

- Khi tắt màn hình hoặc chuyển sang ứng dụng khác, một số máy sẽ dừng đọc. Muốn đọc nền ổn định cần thêm dịch vụ nền native.
- VieNeu-TTS trên CPU có thể chậm hơn tốc độ đọc. Ứng dụng tải trước 2 câu kế tiếp, nhưng nên dùng GPU hoặc model 0.3B cho mượt.
- Mới hỗ trợ file .txt. EPUB và PDF chưa có.
