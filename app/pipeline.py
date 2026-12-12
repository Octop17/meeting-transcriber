"""Transcription pipeline.

Steps: VAD -> ASR (Whisper) -> alignment -> diarization (pyannote)
-> merge -> glossary correction.

Merge rule: give each word the speaker label of the diarization segment
that contains the word timestamp.

Runs on CPU only (compute type int8).
"""
