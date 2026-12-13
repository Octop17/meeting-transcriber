"""Transcription pipeline.

Planned steps: VAD -> ASR (Whisper) -> alignment -> diarization (pyannote)
-> merge -> glossary correction.

Part 1 (this module now): VAD + ASR + alignment with WhisperX, on CPU.
The result is segments with word-level timestamps.

Merge rule (later part): give each word the speaker label of the
diarization segment that contains the word timestamp.

CLI:
    python -m app.pipeline transcribe <file> [--model tiny] [--output-dir outputs]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = PROJECT_ROOT / "models"
WHISPER_MODELS_DIR = MODELS_DIR / "whisper"
ALIGN_MODELS_DIR = MODELS_DIR / "align"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

DEVICE = "cpu"

# Fallback values when an argument is not given and .env has no value.
FALLBACK_MODEL = "medium"
FALLBACK_LANGUAGE = "id"
FALLBACK_COMPUTE_TYPE = "int8"


class ModelLoadError(RuntimeError):
    """A model cannot load (for example, no network on first download)."""


def resolve_settings(
    model_name: str | None = None,
    language: str | None = None,
    compute_type: str | None = None,
) -> dict[str, str]:
    """Return the model, language, and compute type to use.

    Order of priority: function argument, then .env / environment
    variable, then the fallback value. An empty value counts as not set.
    """
    load_dotenv(PROJECT_ROOT / ".env")
    return {
        "model_name": model_name or os.getenv("WHISPER_MODEL") or FALLBACK_MODEL,
        "language": language or os.getenv("LANGUAGE") or FALLBACK_LANGUAGE,
        "compute_type": compute_type or os.getenv("COMPUTE_TYPE") or FALLBACK_COMPUTE_TYPE,
    }


def transcribe(
    audio_path: str | Path,
    model_name: str | None = None,
    language: str | None = None,
    compute_type: str | None = None,
) -> dict[str, Any]:
    """Transcribe an audio file and return segments with word timestamps.

    Steps:
    1. Load the Whisper model (faster-whisper backend) on CPU.
    2. Transcribe (WhisperX VAD + batched ASR). Result: segment timestamps.
    3. Align with a wav2vec2 model. Result: word timestamps.

    The alignment model loads only when step 2 finds speech.

    Models download to models/whisper/ and models/align/ on first use.

    Returns a dict with the keys: audio_path, model_name, language,
    compute_type, segments. Each segment has start, end, text, and words.
    Each word has word, and usually start, end, and score. WhisperX can
    give a word with no timestamp (for example, a number).

    Raises FileNotFoundError if the audio file does not exist, and
    ModelLoadError if a model cannot download or load.
    """
    audio_path = Path(audio_path)
    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    settings = resolve_settings(model_name, language, compute_type)

    # Import here: whisperx is large and slow to import.
    import whisperx

    audio = whisperx.load_audio(str(audio_path))

    try:
        model = whisperx.load_model(
            settings["model_name"],
            DEVICE,
            compute_type=settings["compute_type"],
            language=settings["language"],
            download_root=str(WHISPER_MODELS_DIR),
        )
    except Exception as error:
        raise ModelLoadError(
            f"Cannot load Whisper model '{settings['model_name']}': {error}"
        ) from error

    result = model.transcribe(audio, language=settings["language"])
    segments = result["segments"]

    if segments:
        try:
            align_model, align_metadata = whisperx.load_align_model(
                language_code=settings["language"],
                device=DEVICE,
                model_dir=str(ALIGN_MODELS_DIR),
            )
        except Exception as error:
            raise ModelLoadError(
                f"Cannot load alignment model for language '{settings['language']}': {error}"
            ) from error
        aligned = whisperx.align(
            segments,
            align_model,
            align_metadata,
            audio,
            DEVICE,
            return_char_alignments=False,
        )
        segments = aligned["segments"]

    return {
        "audio_path": str(audio_path),
        "model_name": settings["model_name"],
        "language": settings["language"],
        "compute_type": settings["compute_type"],
        "segments": [_clean_segment(s) for s in segments],
    }


def _clean_segment(segment: dict[str, Any]) -> dict[str, Any]:
    """Keep only the segment fields that the next steps use."""
    return {
        "start": segment["start"],
        "end": segment["end"],
        "text": segment["text"].strip(),
        "words": list(segment.get("words", [])),
    }


def _json_default(value: Any) -> Any:
    """Convert numpy scalars to plain Python values for JSON."""
    if hasattr(value, "item"):
        return value.item()
    raise TypeError(f"Cannot write {type(value).__name__} to JSON")


def write_json(result: dict[str, Any], output_dir: str | Path = OUTPUTS_DIR) -> Path:
    """Write a transcription result to <output_dir>/<audio stem>.json.

    An existing file with the same name is replaced.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{Path(result['audio_path']).stem}.json"
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=_json_default)
    return output_path


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(prog="python -m app.pipeline")
    commands = parser.add_subparsers(dest="command", required=True)

    cmd = commands.add_parser("transcribe", help="Transcribe an audio file to JSON.")
    cmd.add_argument("file", help="Path to the audio file.")
    cmd.add_argument("--model", help="Whisper model (default: WHISPER_MODEL in .env).")
    cmd.add_argument("--language", help="Language code (default: LANGUAGE in .env).")
    cmd.add_argument("--compute-type", help="Compute type (default: COMPUTE_TYPE in .env).")
    cmd.add_argument(
        "--output-dir",
        default=str(OUTPUTS_DIR),
        help="Folder for the JSON file (default: outputs/).",
    )

    args = parser.parse_args(argv)

    try:
        result = transcribe(
            args.file,
            model_name=args.model,
            language=args.language,
            compute_type=args.compute_type,
        )
    except (FileNotFoundError, ModelLoadError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    output_path = write_json(result, args.output_dir)
    print(f"Segments: {len(result['segments'])}. Output: {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
