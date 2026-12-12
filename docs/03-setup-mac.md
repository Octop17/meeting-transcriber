# 03 · Setup Mac (Apple Silicon)

Panduan ini untuk Mac development (MacBook / Mac mini M2). Semua perintah dijalankan di aplikasi **Terminal**.

> Tanda `$` di awal baris tidak perlu diketik.

## Langkah 1. Cek apa yang sudah terpasang

```bash
$ brew --version     # Homebrew
$ python3 --version  # Python
$ git --version      # Git
$ ffmpeg -version    # ffmpeg
```

Kalau muncul `command not found`, berarti belum terpasang. Lanjut ke langkah berikutnya.

## Langkah 2. Install Homebrew (pengelola aplikasi untuk Mac)

Ikuti perintah resmi di <https://brew.sh>:

```bash
$ /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Di akhir instalasi, Homebrew menampilkan 2–3 perintah **"Next steps"** untuk menambahkan `brew` ke PATH. **Jalankan perintah tersebut**, lalu tutup dan buka lagi Terminal.

## Langkah 3. Install Python, Git, ffmpeg

```bash
$ brew install python@3.11 git ffmpeg
```

| Tool | Fungsi |
|---|---|
| Python 3.11 | Bahasa pemrograman aplikasi (versi stabil untuk library AI) |
| Git | Mencatat riwayat perubahan kode |
| ffmpeg | Membaca/mengonversi berbagai format audio |

## Langkah 4. Masuk ke folder proyek & aktifkan Git

```bash
$ cd ~/Documents/meeting-transcriber
$ git init
$ git add .
$ git commit -m "Dokumen panduan awal"
```

## Langkah 5. Buat virtual environment

Virtual environment (`.venv`) adalah "kotak terpisah" untuk library proyek ini, supaya tidak bercampur dengan Python sistem.

```bash
$ python3.11 -m venv .venv
$ source .venv/bin/activate
```

Kalau berhasil, di awal baris Terminal muncul `(.venv)`. Setiap kali membuka Terminal baru untuk proyek ini, jalankan lagi `source .venv/bin/activate`.

## Langkah 6. Install library

```bash
(.venv) $ pip install --upgrade pip
(.venv) $ pip install whisperx python-dotenv huggingface_hub
```

`whisperx` otomatis memasang faster-whisper dan pyannote-audio. Prosesnya bisa memakan waktu beberapa menit.

## Langkah 7. Siapkan token

Ikuti [02-token-hugging-face.md](02-token-hugging-face.md), lalu:

```bash
(.venv) $ cp .env.example .env
(.venv) $ open -e .env     # isi HF_TOKEN, lalu simpan
```

## Langkah 8. Unduh model diarization ke folder lokal

```bash
(.venv) $ python - <<'EOF'
import os
from dotenv import load_dotenv
from huggingface_hub import snapshot_download

load_dotenv()
snapshot_download(
    repo_id="pyannote/speaker-diarization-community-1",
    token=os.environ["HF_TOKEN"],
    local_dir="models/pyannote-community-1",
)
print("Selesai: models/pyannote-community-1")
EOF
```

Model Whisper akan terunduh otomatis saat pipeline pertama kali dijalankan (tahap v0).

## Langkah 9. Cek akhir

```bash
(.venv) $ python -c "import whisperx, pyannote.audio; print('OK')"
(.venv) $ ls models/
```

Kalau muncul `OK` dan folder `pyannote-community-1`, setup selesai. Tahap berikutnya: tes pipeline dengan satu file rekaman.

## Troubleshooting singkat

| Masalah | Solusi |
|---|---|
| `brew: command not found` setelah install | Jalankan perintah "Next steps" dari installer Homebrew, lalu buka ulang Terminal |
| `(.venv)` tidak muncul | Pastikan berada di folder proyek, lalu `source .venv/bin/activate` |
| Error 401/403 saat unduh pyannote | Token salah, atau belum klik setuju di halaman model |
| `pip install` gagal di salah satu paket | Pastikan memakai Python 3.11 (`python --version` di dalam `.venv`) |
