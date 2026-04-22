from __future__ import annotations

import os
import tempfile
from pathlib import Path

SUPPORTED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac", ".mp4", ".webm"}


def is_supported_audio_file(file_name: str) -> bool:
    return Path(file_name).suffix.lower() in SUPPORTED_EXTENSIONS


def normalize_to_wav(input_path: str) -> str:
    """
    Convert any supported audio format into 16kHz mono WAV for consistent transcription.
    """
    fd, out_path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    _ffmpeg_convert(input_path, out_path)
    return out_path


def _ffmpeg_convert(src: str, dst: str) -> None:
    """Run FFmpeg to convert/normalize audio to 16kHz mono PCM WAV."""
    import subprocess

    cmd = [
        "ffmpeg", "-y",
        "-i", src,
        "-ar", "16000",
        "-ac", "1",
        "-f", "wav",
        dst,
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg conversion failed: {result.stderr.decode(errors='replace')}")


def _get_duration_seconds(wav_path: str) -> float:
    """Use FFprobe to get duration of a WAV file in seconds."""
    import subprocess
    import json as _json

    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        wav_path,
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        return 0.0
    data = _json.loads(result.stdout.decode())
    return float(data.get("format", {}).get("duration", 0.0))


def chunk_audio(wav_path: str, max_chunk_minutes: int = 15) -> list[str]:
    """
    Split long WAV files into chunks to avoid memory spikes and improve reliability.
    """
    import subprocess

    duration = _get_duration_seconds(wav_path)
    chunk_secs = max_chunk_minutes * 60

    if duration <= chunk_secs:
        return [wav_path]

    chunk_paths: list[str] = []
    start = 0.0
    while start < duration:
        fd, chunk_path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(start),
            "-t", str(chunk_secs),
            "-i", wav_path,
            "-ar", "16000",
            "-ac", "1",
            chunk_path,
        ]
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        chunk_paths.append(chunk_path)
        start += chunk_secs

    return chunk_paths
