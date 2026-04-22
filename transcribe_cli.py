from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.audio_utils import is_supported_audio_file
from app.transcriber import TranscriptionConfig, transcribe_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Transcribe an audio file with timestamps per segment")
    parser.add_argument("input", type=str, help="Path to audio file")
    parser.add_argument("--output", type=str, default="", help="Optional JSON output file path")
    parser.add_argument("--model", type=str, default="base", help="Whisper model name (tiny/base/small/medium/large)")
    parser.add_argument("--language", type=str, default="", help="Optional language code (e.g. en, ur, es)")
    parser.add_argument("--max-chunk-minutes", type=int, default=15, help="Chunk size in minutes for long files")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)

    if not input_path.exists():
        raise SystemExit(f"Input file not found: {input_path}")

    if not is_supported_audio_file(input_path.name):
        raise SystemExit("Unsupported audio format")

    config = TranscriptionConfig(
        model_name=args.model,
        language=args.language or None,
        max_chunk_minutes=args.max_chunk_minutes,
    )
    result = transcribe_file(str(input_path), config=config)

    if args.output:
        out_path = Path(args.output)
        out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"Saved transcription to {out_path}")
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
