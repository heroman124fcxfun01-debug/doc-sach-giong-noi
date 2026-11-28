"""Máy chủ VieNeu-TTS v3 Turbo chạy offline ngay trên điện thoại (Termux) hoặc máy tính.

Ứng dụng đọc sách gọi vào máy chủ này qua http://127.0.0.1:8000.

    GET    /health                       -> {"ok": true}
    GET    /voices                       -> [{"id": "...", "label": "..."}]  (giọng có sẵn + giọng đã nhân bản)
    POST   /voices/clone?name=Ten        body = file âm thanh mẫu 3-8 giây (wav)  -> lưu giọng mới
    POST   /tts  {"text": "...", "voice": "<tên giọng hoặc null>"}  -> audio/wav

Lần chạy đầu thư viện tải model từ Hugging Face (cần mạng một lần, khoảng 0,5 GB).
Sau đó chạy hoàn toàn offline. Biến môi trường:
    VIENEU_PRECISION=int8   (chỉ nên dùng nếu CPU hỗ trợ VNNI; điện thoại thường dùng mặc định)
    PORT=8000
"""
import os
import re
import tempfile
import threading

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from starlette.background import BackgroundTask
from vieneu import Vieneu

precision = os.environ.get("VIENEU_PRECISION")
tts = Vieneu(precision=precision) if precision else Vieneu()

lock = threading.Lock()  # model chỉ xử lý một yêu cầu mỗi lần

app = FastAPI(title="VieNeu TTS v3 Turbo")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)


class TTSRequest(BaseModel):
    text: str
    voice: str | None = None


def run_infer(text, voice):
    if not voice:
        return tts.infer(text=text)
    try:
        return tts.infer(text=text, voice=voice)
    except Exception as first:
        getter = getattr(tts, "get_preset_voice", None)
        if getter is None:
            raise first
        return tts.infer(text=text, voice=getter(voice))


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/voices")
def voices():
    return [{"id": vid, "label": label} for label, vid in tts.list_preset_voices()]


@app.post("/voices/clone")
async def clone(request: Request, name: str):
    name = re.sub(r"\s+", " ", name).strip()
    if not name or len(name) > 40:
        raise HTTPException(400, "Tên giọng không hợp lệ (1-40 ký tự)")
    data = await request.body()
    if len(data) < 2000:
        raise HTTPException(400, "File âm thanh mẫu quá ngắn hoặc trống")
    fd, path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    try:
        with open(path, "wb") as f:
            f.write(data)
        with lock:
            tts.add_voice(name, path)
    except Exception as exc:
        raise HTTPException(500, f"Không nhân bản được giọng: {exc}")
    finally:
        os.remove(path)
    return {"ok": True, "name": name}


@app.post("/tts")
def synth(req: TTSRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(400, "Văn bản trống")
    if len(text) > 600:
        raise HTTPException(400, "Đoạn quá dài, hãy gửi từng câu")
    fd, path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    try:
        with lock:
            audio = run_infer(text, req.voice)
            tts.save(audio, path)
    except Exception as exc:
        os.remove(path)
        raise HTTPException(500, f"Lỗi tạo giọng: {exc}")
    return FileResponse(
        path, media_type="audio/wav", background=BackgroundTask(os.remove, path)
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("PORT", "8000")))
