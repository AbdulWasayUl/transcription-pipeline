# Transcription Pipeline

This repository implements **Part 1** of the assignment and includes markdown deliverables for **Part 2**.

## What Is Implemented (Part 1)
1. Accept an audio file (WAV, MP3, M4A, AAC, OGG, FLAC, MP4, WEBM).
2. Transcribe spoken language into text.
3. Return transcription with timestamps per segment.

Implementation is provided as:
- A FastAPI service (`app/main.py`)
- A CLI script (`transcribe_cli.py`)

## Tech Stack
- Python 3.10+
- FastAPI + Uvicorn
- OpenAI Whisper (`openai-whisper`)
- FFmpeg (required by Whisper/Pydub)
- FFmpeg (audio normalization, chunking, and format conversion via subprocess)

## Project Structure
- `app/main.py`: REST API with `/health` and `/transcribe`
- `app/transcriber.py`: transcription pipeline and timestamp aggregation
- `app/audio_utils.py`: format support, normalization, long-file chunking
- `app/schemas.py`: response models
- `transcribe_cli.py`: command-line transcription
- `PART2_ANSWERS.md`: written answers for Part 2 design questions
- `VIDEO_SCRIPT.md`: English narration script for the required video

## Setup
1. Create and activate a virtual environment.
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Install FFmpeg and ensure it is in PATH.

## Run API
```bash
uvicorn app.main:app --reload
```

Open docs at `http://127.0.0.1:8000/docs`.

### API Example
`POST /transcribe` (multipart form-data)
- `file`: audio file
- `model` (optional): whisper model, default `base`
- `language` (optional): force language code like `en`
- `max_chunk_minutes` (optional): default `15`
- File size limit: `100 MB`

Example response:
```json
{
  "language": "en",
  "duration_seconds": 12.44,
  "segment_count": 3,
  "text": "Hello and welcome to this demo.",
  "segments": [
    {"start": 0.0, "end": 3.2, "text": "Hello"},
    {"start": 3.2, "end": 7.6, "text": "and welcome"},
    {"start": 7.6, "end": 12.44, "text": "to this demo."}
  ]
}
```

## Run CLI
```bash
python transcribe_cli.py path/to/audio.mp3 --output transcript.json --model base
```

## Design Decisions
- **Format handling:** all supported formats are converted to a consistent WAV profile (16kHz, mono) before transcription.
- **Timestamping:** Whisper provides segment-level timestamps; segments are merged across chunks with proper time offsets.
- **Long audio:** files are split into fixed-duration chunks and processed sequentially, then recombined.
- **Reliability:** temporary files are cleaned up in `finally` blocks to avoid disk leaks.

## Notes
- For production scale, move transcription to async workers and a queue.
- Consider GPU-backed workers for throughput.
- Add persistent storage and job state tracking (queued/running/completed/failed).
