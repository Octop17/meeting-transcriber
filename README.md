# Meeting Transcriber

Aplikasi perekam suara + transkrip **Bahasa Indonesia** yang memisahkan teks **per pembicara**, berjalan **100% lokal** di laptop melalui browser (`http://localhost`).

> Status: **v0**. Pipeline transkripsi (bagian 1) sudah bisa dipakai lewat CLI. Diarization dan web UI belum ada.

## Fitur yang direncanakan

| Fitur | Keterangan |
|---|---|
| Upload audio | Drag-and-drop file rekaman (.wav, .mp3, .m4a, dll.) |
| Rekam meeting online | Rekam 2 track: **mikrofon** (suara saya) + **loopback** (suara peserta Teams/Zoom/Meet) |
| Transkripsi Bahasa Indonesia | Whisper (faster-whisper / WhisperX), dengan glosarium istilah kerja |
| Pemisahan pembicara | pyannote (diarization), label "Saya", "Speaker 1", "Speaker 2", ... yang bisa diganti nama |
| Export | .docx, .txt, .srt, .xlsx |
| Privasi | Audio tidak pernah dikirim ke internet |

## Perangkat

| Peran | Perangkat |
|---|---|
| Development | Mac (Apple Silicon: MacBook / Mac mini M2) |
| Pemakaian akhir | Laptop kantor **Windows 26H2** (instalasi melalui izin IT) |

## Dokumen panduan

1. [Konsep & arsitektur](docs/01-konsep-arsitektur.md): cara kerja aplikasi dan struktur folder
2. [Token Hugging Face](docs/02-token-hugging-face.md): penjelasan untuk pemula dan cara membuatnya
3. [Setup Mac](docs/03-setup-mac.md): install tools, virtual environment, dan unduh model
4. [Uji transkripsi](docs/04-uji-transkripsi.md): cara menguji hasil transkripsi dan catatan hasil uji

## Mulai cepat (setelah setup selesai)

```bash
cd ~/Documents/meeting-transcriber
source .venv/bin/activate
python -m app.pipeline transcribe recordings/contoh.m4a   # hasil: outputs/contoh.json
```
