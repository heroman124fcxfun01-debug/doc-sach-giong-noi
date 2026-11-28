#!/data/data/com.termux/files/usr/bin/bash
# Cài VieNeu-TTS v3 Turbo trong Termux (chạy một lần, cần mạng).
# Cách dùng:  bash setup.sh
set -e

echo "== Cập nhật Termux =="
pkg update -y
pkg upgrade -y

echo "== Cài công cụ cần thiết =="
pkg install -y python clang rust binutils cmake ninja make pkg-config \
  libsndfile libsoxr libffi openssl git

# Gói tính toán có sẵn cho Termux (nhanh hơn nhiều so với tự biên dịch)
pkg install -y python-numpy || true
pkg install -y python-scipy || true
pkg install -y python-onnxruntime || true

echo "== Cài thư viện Python =="
python -m venv --system-site-packages "$HOME/vieneu-env"
. "$HOME/vieneu-env/bin/activate"
pip install --upgrade pip wheel setuptools maturin
pip install vieneu fastapi uvicorn

echo "== Chép máy chủ =="
mkdir -p "$HOME/vieneu-server"
cp "$(dirname "$0")/../server/vieneu_server.py" "$HOME/vieneu-server/" 2>/dev/null || \
  echo "Hãy chép server/vieneu_server.py vào $HOME/vieneu-server/"

cat > "$HOME/vieneu-start.sh" <<'EOF'
#!/data/data/com.termux/files/usr/bin/bash
# Khởi động máy chủ giọng nói. Giữ Termux mở khi đang đọc sách.
termux-wake-lock 2>/dev/null || true
. "$HOME/vieneu-env/bin/activate"
cd "$HOME/vieneu-server"
exec python vieneu_server.py
EOF
chmod +x "$HOME/vieneu-start.sh"

echo
echo "Xong. Chạy máy chủ bằng:  ~/vieneu-start.sh"
echo "Lần chạy đầu sẽ tải model (~0,5 GB), các lần sau chạy offline."
