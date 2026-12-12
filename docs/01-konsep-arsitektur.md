# 01 · Konsep & Arsitektur

## 1. Tujuan

Membuat transkrip rapat dalam Bahasa Indonesia yang:
- dipecah **per pembicara** dengan timestamp,
- bisa dipakai untuk **rekaman offline** (upload file) maupun **meeting online** (rekam langsung dari laptop),
- berjalan **lokal**, tanpa mengirim audio ke server luar.

## 2. Dua cara memasukkan audio

| Mode | Cara | Contoh |
|---|---|---|
| **Upload** | Pilih atau drag file audio di browser | Rekaman HP rapat di kapal/site, voice note |
| **Record** | Tekan ▶ Start / ■ Stop saat meeting online | Teams, Zoom, Google Meet |

## 3. Rekaman 2 track (mode Record)

| Track | Sumber | Isi | Perlu diarization? |
|---|---|---|---|
| **A** | Mikrofon | Suara saya | Tidak, langsung dilabeli **"Saya"** |
| **B** | Loopback speaker (WASAPI) | Semua peserta remote | Ya, dipecah jadi Speaker 1, 2, 3, ... |

Kenapa dipisah? Suara saya tidak akan pernah tertukar dengan peserta lain, dan diarization hanya perlu bekerja pada track B sehingga lebih akurat.

**Wajib pakai headset.** Kalau memakai speaker laptop, mikrofon ikut menangkap suara peserta remote sehingga muncul duplikat di track A.

Rekaman loopback memakai library `PyAudioWPatch`, yang **khusus Windows**. Di Mac, modul recorder sementara hanya merekam mikrofon, dan pengujian loopback dilakukan di laptop Windows.

## 4. Alur pemrosesan (pipeline)

```
Audio
  │
  ├─► VAD ─────────────► buang bagian hening
  ├─► ASR (Whisper) ───► teks + timestamp
  ├─► Alignment ───────► timestamp per kata
  ├─► Diarization ─────► siapa bicara kapan (pyannote)
  ├─► Merge ───────────► setiap kata diberi label speaker
  ├─► Koreksi glosarium ► perbaiki istilah kerja
  └─► Export ──────────► .docx / .txt / .srt / .xlsx
```

**Cara merge:** untuk setiap kata, cek apakah timestamp-nya jatuh di dalam segmen diarization. Kalau ya, kata tersebut diberi label speaker segmen itu.

## 5. Komponen & library

| Lapisan | Library / repo | Catatan |
|---|---|---|
| Web UI + server lokal | FastAPI + HTML sederhana | Dibuka di `http://localhost:8000` |
| Rekam audio (Windows) | `s0d3s/PyAudioWPatch` | Mic + loopback WASAPI |
| Transkripsi | `m-bain/whisperX` (faster-whisper) | Mode CPU `int8` untuk laptop tanpa GPU |
| Diarization | `pyannote/pyannote-audio` | Model `pyannote/speaker-diarization-community-1` |
| Model Bahasa Indonesia (opsional) | `cahya/whisper-small-id`, `cahya/whisper-medium-id` | Perlu dikonversi ke format CTranslate2 agar bisa dipakai faster-whisper |
| Referensi aplikasi sejenis | `rishikanthc/Scriberr` | Untuk dipelajari |

## 6. Struktur folder (rencana)

```
meeting-transcriber/
├── README.md
├── .env.example        # template variabel (HF_TOKEN, dll.)
├── .gitignore
├── requirements.txt    # menyusul
├── app/
│   ├── main.py         # FastAPI: route upload / record / export
│   ├── recorder.py     # rekam mic + loopback (Windows)
│   ├── pipeline.py     # VAD → ASR → diarize → merge
│   ├── export.py       # .docx / .txt / .srt / .xlsx
│   └── glossary.txt    # istilah kerja: SFAL, SFBD, POL, POD, ...
├── web/                # halaman HTML
├── models/             # model lokal (TIDAK di-commit)
├── recordings/         # audio mentah (TIDAK di-commit)
├── outputs/            # hasil transkrip (TIDAK di-commit)
└── docs/               # dokumen panduan ini
```

## 7. Tantangan Bahasa Indonesia

- **Campur kode** Indonesia–Inggris: Whisper multilingual biasanya lebih tahan dibanding model yang murni Indonesia, jadi bandingkan keduanya.
- **Istilah domain** (nama kapal, lokasi, singkatan): pakai *initial prompt* berisi glosarium, lalu koreksi otomatis setelah transkripsi.
- **Audio lapangan bising**: sediakan input jumlah speaker manual, plus fitur merge/rename speaker di UI.

## 8. Roadmap

| Tahap | Isi |
|---|---|
| **v0** | Setup Mac, unduh model, tes pipeline dengan 1 file rekaman |
| **v1 (MVP)** | Web UI localhost: upload → transkrip per speaker → rename → export |
| **v2** | Recorder 2 track di Windows (mic + loopback) |
| **v3** | Glosarium, ringkasan / notulen otomatis |
| **v4** | Paket installer Windows (model dibundel) untuk pengajuan ke IT |

## 9. Etika perekaman

Beri tahu peserta bahwa meeting direkam, dan ikuti kebijakan perusahaan soal perekaman.
