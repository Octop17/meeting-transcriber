# CLAUDE.md

Project rules for Claude Code in this repository.

## Working rules

- If something is not clear, ask questions first. Do not assume.
- Do not start a server or open a browser unless the user asks.
- Edit files only with the Edit or Write tool.

## Language

- User-facing docs (`README.md`, `docs/`, UI text) are in Bahasa Indonesia.
- Code, comments, and commit messages are in English.
- Use ASD-STE100 Simplified Technical English in technical explanations.

## Git

- Never commit `.env`, `models/`, `recordings/`, or `outputs/`.

## Target platforms

- macOS (development, Apple Silicon).
- Windows 26H2 (office laptop, end use).
- CPU only. No GPU. Use `int8` compute type for Whisper.
- `PyAudioWPatch` (loopback recording) is Windows only. On macOS, the recorder records the microphone only.

## References

- Architecture and folder structure: `docs/01-konsep-arsitektur.md`
- Hugging Face token: `docs/02-token-hugging-face.md`
- Mac setup: `docs/03-setup-mac.md`
