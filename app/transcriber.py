from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass
from typing import Any

import whisper

from app.audio_utils import chunk_audio, normalize_to_wav


@dataclass
class TranscriptionConfig:
    model_name: str = "base"
    max_chunk_minutes: int = 15
    language: str | None = None


_MODEL_CACHE: dict[str, Any] = {}


def _get_model(model_name: str):
    if model_name not in _MODEL_CACHE:
        _MODEL_CACHE[model_name] = whisper.load_model(model_name)
    return _MODEL_CACHE[model_name]


def transcribe_file(input_path: str, config: TranscriptionConfig | None = None) -> dict[str, Any]:
    cfg = config or TranscriptionConfig()
    model = _get_model(cfg.model_name)

    normalized_path = normalize_to_wav(input_path)
    chunk_paths = chunk_audio(normalized_path, max_chunk_minutes=cfg.max_chunk_minutes)

    all_segments: list[dict[str, Any]] = []
    all_text: list[str] = []
    detected_language = "unknown"
    current_offset = 0.0

    try:
        for chunk_path in chunk_paths:
            chunk_result = model.transcribe(
                chunk_path,
                language=cfg.language,
                task="transcribe",
                verbose=False,
                fp16=False,
            )

            detected_language = chunk_result.get("language", detected_language)
            segments = chunk_result.get("segments", [])

            for seg in segments:
                start = float(seg.get("start", 0.0)) + current_offset
                end = float(seg.get("end", 0.0)) + current_offset
                text = str(seg.get("text", "")).strip()

                all_segments.append({"start": round(start, 3), "end": round(end, 3), "text": text})
                if text:
                    all_text.append(text)

            if segments:
                current_offset = all_segments[-1]["end"]

        return {
            "language": detected_language,
            "duration_seconds": round(current_offset, 3),
            "segment_count": len(all_segments),
            "text": " ".join(all_text).strip(),
            "segments": all_segments,
        }
    finally:
        for path in chunk_paths:
            if path != normalized_path and os.path.exists(path):
                os.remove(path)
        if os.path.exists(normalized_path):
            os.remove(normalized_path)


def transcribe_bytes(file_bytes: bytes, file_suffix: str, config: TranscriptionConfig | None = None) -> dict[str, Any]:
    fd, tmp_path = tempfile.mkstemp(suffix=file_suffix)
    os.close(fd)

    try:
        with open(tmp_path, "wb") as f:
            f.write(file_bytes)
        return transcribe_file(tmp_path, config=config)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
