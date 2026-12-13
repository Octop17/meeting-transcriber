"""Tests for app.pipeline (part 1: transcription)."""

from __future__ import annotations

import json
import math
import struct
import wave
from pathlib import Path

import pytest

from app import pipeline

SAMPLE_RATE = 16000


def make_wav(path: Path, seconds: float = 2.0, frequency: float = 440.0) -> Path:
    """Write a short mono 16 kHz WAV file: a sine tone with silence after it."""
    tone_frames = int(SAMPLE_RATE * seconds / 2)
    silence_frames = int(SAMPLE_RATE * seconds) - tone_frames
    samples = [
        int(0.3 * 32767 * math.sin(2 * math.pi * frequency * i / SAMPLE_RATE))
        for i in range(tone_frames)
    ] + [0] * silence_frames
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SAMPLE_RATE)
        f.writeframes(struct.pack(f"<{len(samples)}h", *samples))
    return path


@pytest.fixture
def no_dotenv(monkeypatch):
    """Do not read the real .env file, and clear the related variables."""
    monkeypatch.setattr(pipeline, "load_dotenv", lambda *args, **kwargs: False)
    for name in ("WHISPER_MODEL", "LANGUAGE", "COMPUTE_TYPE"):
        monkeypatch.delenv(name, raising=False)


# --- Settings ---------------------------------------------------------------


def test_settings_use_fallback_values(no_dotenv):
    assert pipeline.resolve_settings() == {
        "model_name": "medium",
        "language": "id",
        "compute_type": "int8",
    }


def test_settings_read_environment(no_dotenv, monkeypatch):
    monkeypatch.setenv("WHISPER_MODEL", "small")
    monkeypatch.setenv("LANGUAGE", "en")
    monkeypatch.setenv("COMPUTE_TYPE", "float32")
    assert pipeline.resolve_settings() == {
        "model_name": "small",
        "language": "en",
        "compute_type": "float32",
    }


def test_settings_arguments_override_environment(no_dotenv, monkeypatch):
    monkeypatch.setenv("WHISPER_MODEL", "small")
    settings = pipeline.resolve_settings(model_name="tiny")
    assert settings["model_name"] == "tiny"


def test_settings_empty_environment_value_uses_fallback(no_dotenv, monkeypatch):
    monkeypatch.setenv("WHISPER_MODEL", "")
    assert pipeline.resolve_settings()["model_name"] == "medium"


# --- Input and output -------------------------------------------------------


def test_transcribe_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        pipeline.transcribe(tmp_path / "missing.wav")


def test_cli_writes_json(tmp_path, monkeypatch):
    audio = make_wav(tmp_path / "rapat.wav")
    fake_result = {
        "audio_path": str(audio),
        "model_name": "tiny",
        "language": "id",
        "compute_type": "int8",
        "segments": [
            {
                "start": 0.0,
                "end": 1.0,
                "text": "selamat pagi",
                "words": [
                    {"word": "selamat", "start": 0.0, "end": 0.5, "score": 0.9},
                    {"word": "pagi", "start": 0.5, "end": 1.0, "score": 0.9},
                ],
            }
        ],
    }
    monkeypatch.setattr(pipeline, "transcribe", lambda *args, **kwargs: fake_result)

    out_dir = tmp_path / "outputs"
    exit_code = pipeline.main(["transcribe", str(audio), "--output-dir", str(out_dir)])

    assert exit_code == 0
    written = json.loads((out_dir / "rapat.json").read_text(encoding="utf-8"))
    assert written == fake_result


def test_cli_missing_file_returns_error(tmp_path, capsys):
    exit_code = pipeline.main(["transcribe", str(tmp_path / "missing.wav")])
    assert exit_code == 1
    assert "not found" in capsys.readouterr().err


# --- Integration: real WhisperX with the "tiny" model -----------------------


@pytest.fixture(scope="module")
def tiny_model_available():
    """Download the "tiny" Whisper model, or skip if that is not possible."""
    pytest.importorskip("whisperx", reason="whisperx is not installed")
    from faster_whisper.utils import download_model

    try:
        download_model("tiny", cache_dir=str(pipeline.WHISPER_MODELS_DIR))
    except Exception as error:  # noqa: BLE001 - any download failure means skip
        pytest.skip(
            "Cannot download the Whisper 'tiny' model from Hugging Face "
            f"(no network or host blocked): {type(error).__name__}: {error}"
        )


def test_transcribe_tiny_model(tiny_model_available, tmp_path):
    """Run the real pipeline on a short generated tone.

    A tone has no speech, so the result usually has zero segments. Then the
    alignment model does not load. If the model gives false text, the
    alignment model loads; if it cannot download, the test skips.
    The test checks the result structure.
    """
    audio = make_wav(tmp_path / "tone.wav")

    try:
        result = pipeline.transcribe(
            audio, model_name="tiny", language="id", compute_type="int8"
        )
    except pipeline.ModelLoadError as error:
        pytest.skip(f"A model cannot download or load: {error}")

    assert result["model_name"] == "tiny"
    assert result["language"] == "id"
    assert result["compute_type"] == "int8"
    assert isinstance(result["segments"], list)
    for segment in result["segments"]:
        assert segment["start"] <= segment["end"]
        assert isinstance(segment["text"], str)
        for word in segment["words"]:
            assert "word" in word
            if "start" in word and "end" in word:
                assert word["start"] <= word["end"]

    output_path = pipeline.write_json(result, tmp_path / "outputs")
    assert json.loads(output_path.read_text(encoding="utf-8"))["model_name"] == "tiny"
