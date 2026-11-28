"""Máy chủ cầu nối: nhận văn bản từ ứng dụng, trả về file WAV do VieNeu-TTS tạo.

Chạy:
    pip install -r requirements.txt
    python vieneu_server.py

Ứng dụng gọi:
    GET  /health            -> {"ok": true}
    GET  /voices            -> danh sách giọng có sẵn
    POST /tts {"text": "...", "voice": "<id hoặc null>"} -> audio/wav

Mặc định tải model về chạy trên máy này. Nếu bạn đã dựng server VieNeu bằng Docker,
đặt biến môi trường để chỉ dùng chế độ remote:
    VIENEU_API_BASE=http://IP:23333/v1  VIENEU_MODEL=pnnbao-ump/VieNeu-TTS
"""
import os
import tempfile
import threading

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from starlette.background import BackgroundTask
from vieneu import Vieneu

api_base = os.environ.get("VIENEU_API_BASE")
if api_base:
    tts = Vieneu(
        mode="remote",
        api_base=api_base,
        model_name=os.environ.get("VIENEU_MODEL", "pnnbao-ump/VieNeu-TTS"),
    )
else:
    tts = Vieneu()

lock = threading.Lock()  # model chỉ xử lý một yêu cầu mỗi lần

app = FastAPI(title="VieNeu TTS bridge")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)


class TTSRequest(BaseModel):
    text: str
    voice: str | None = None


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/voices")
def voices():
    return [{"description": d, "id": i} for d, i in tts.list_preset_voices()]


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
            if req.voice:
                audio = tts.infer(text=text, voice=tts.get_preset_voice(req.voice))
            else:
                audio = tts.infer(text=text)
            tts.save(audio, path)
    except Exception as exc:
        os.remove(path)
        raise HTTPException(500, f"Lỗi tạo giọng: {exc}")
    return FileResponse(
        path, media_type="audio/wav", background=BackgroundTask(os.remove, path)
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
