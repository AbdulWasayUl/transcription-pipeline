from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile

from app.audio_utils import is_supported_audio_file
from app.schemas import TranscriptionResponse
from app.transcriber import TranscriptionConfig, transcribe_bytes

app = FastAPI(title="Transcription Pipeline", version="1.0.0")
MAX_UPLOAD_BYTES = 100 * 1024 * 1024


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio(
    file: UploadFile = File(...),
    model: str = "base",
    language: str | None = None,
    max_chunk_minutes: int = 15,
) -> TranscriptionResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing file name")

    suffix = Path(file.filename).suffix.lower()
    if not is_supported_audio_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format '{suffix}'. Supported formats: wav, mp3, m4a, aac, ogg, flac, mp4, webm",
        )

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Empty file")
    if len(file_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="File exceeds 100 MB limit")

    cfg = TranscriptionConfig(model_name=model, language=language, max_chunk_minutes=max_chunk_minutes)

    try:
        result = transcribe_bytes(file_bytes, file_suffix=suffix, config=cfg)
        return TranscriptionResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Transcription failed: {exc}") from exc
