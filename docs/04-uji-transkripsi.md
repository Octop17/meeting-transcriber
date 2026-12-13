# 04 · Uji Transkripsi

Dokumen ini mencatat cara menguji hasil transkripsi dan hasil setiap uji.

## 1. Cara menjalankan uji

Jalankan semua perintah di folder proyek, dengan `.venv` aktif.

### Langkah 1. Transkripsi

```bash
(.venv) $ python -m app.pipeline transcribe recordings/sample1.m4a --model small
```

Hasil: `outputs/sample1.json`. Nama file hasil sama dengan nama file audio.

> Untuk membandingkan beberapa model, pakai folder output yang berbeda. Kalau tidak, hasil lama tertimpa.
>
> ```bash
> (.venv) $ python -m app.pipeline transcribe recordings/sample1.m4a --model medium --output-dir outputs/medium
> ```

### Langkah 2. Lihat teks per kata dengan timestamp

```bash
(.venv) $ python3 -c "import json;d=json.load(open('outputs/sample1.json'));[print(f\"{w['start']:6.2f}–{w['end']:6.2f}  {w.get('score',0):.2f}  {w['word']}\") for s in d['segments'] for w in s['words']]"
```

Kolom: detik mulai – detik selesai, skor alignment (0–1), kata.

### Langkah 3. Dengarkan audio pada detik tertentu

```bash
(.venv) $ ffplay -nodisp -autoexit -ss 4.5 -t 3 recordings/sample1.m4a
```

| Opsi | Arti |
|---|---|
| `-ss 4.5` | Mulai di detik 4,5 |
| `-t 3` | Putar selama 3 detik |

Tambahkan ±1 detik sebelum dan sesudah kata supaya konteksnya terdengar. Tekan `Ctrl+C` untuk berhenti.

### Langkah 4. Bandingkan dengan ucapan asli

Tulis kalimat yang benar-benar diucapkan, lalu hitung **WER** (*Word Error Rate*):

```
WER = (kata diganti + kata hilang + kata tambahan) / jumlah kata yang diucapkan
```

Semakin kecil semakin baik.

## 2. Hasil uji

### Uji 1 · `sample1.m4a` · model `small` · 13 Desember 2026

| Parameter | Nilai |
|---|---|
| Perangkat | Mac (CPU), `compute_type=int8` |
| Durasi ucapan | ±23 detik, 1 pembicara |
| Model | Whisper `small` + alignment `cahya/wav2vec2-large-xlsr-indonesian` |

**Ucapan asli**

> 1,2,3 tes ngambil suara dan ada yang twerking 1,2,3 hei antek antek asing. ok tes dalam bahasa indonesia untuk transcript suara sekarang pukul 20:53 minggu 13 desember 2026

**Hasil transkripsi**

> 1, 2, 3 tes ngambil suara dan ada yang twerking 1, 2, 3 hei hei yang tekan tekasing ok tes dalam bahasa Indonesia untuk transcript suara sekarang pukul 20, 50, 3 minggu 13 desember 2020

**Ringkasan**

| Ukuran | Nilai |
|---|---|
| Jumlah kata diucapkan | 32 |
| Jumlah kesalahan | 8 |
| **WER** | **25,0%** |
| WER tanpa kesalahan format angka | 15,6% (5 kesalahan) |
| Skor alignment rata-rata | 0,747 |

**Rincian**

| Ucapan | Transkrip | Jenis | Dampak |
|---|---|---|---|
| twerking | twerking | ✅ Benar | — |
| transcript | transcript | ✅ Benar (kata Inggris) | — |
| minggu 13 desember | minggu 13 desember | ✅ Benar | — |
| hei **antek antek asing** | hei **hei yang tekan tekasing** | Salah dengar (4 kesalahan) | **Tinggi**: makna hilang |
| pukul **20:53** | pukul **20, 50, 3** | Format angka (3 kesalahan) | Sedang: jam tidak jelas |
| **2026** | **2020** | Salah dengar | **Tinggi**: tahun salah |

**Temuan struktur JSON dan timestamp**

| Temuan | Contoh | Dampak |
|---|---|---|
| Struktur JSON benar | 1 segmen, 35 kata, semua kata punya `start`/`end` | — |
| Urutan kata benar | Tidak ada kata yang tumpang-tindih | — |
| Kata terlalu panjang (>1 detik) | `tes` 1,80 dtk, `tekasing` 2,48 dtk, `ok` 1,22 dtk | Jeda ikut masuk ke kata. Saat merge speaker, kata bisa melewati batas pergantian pembicara. |
| Angka terlalu pendek (<0,07 detik) | `1,` `20,` `50,` `3` `13` | Model alignment tidak mengenal digit. Timestamp angka hanya perkiraan. |
| Skor rendah (<0,5) | `desember` 0,146, `minggu` 0,375, `transcript` 0,476 | Timestamp kata ini kurang tepat. |
| Hanya 1 segmen untuk 22,5 detik | Seluruh teks | Teks tanpa titik tidak dipecah menjadi kalimat. Terlalu panjang untuk 1 baris subtitle `.srt`. |

**Kesimpulan**

- Campur kode Indonesia–Inggris tertangani dengan baik.
- Ucapan cepat dengan kata berulang ("antek antek asing") menjadi kesalahan terbesar.
- Angka adalah sumber kesalahan utama: jam ditulis terpisah, dan tahun salah (kemungkinan bias model ke "2020").
- Model `small` cukup untuk uji, tetapi belum cukup untuk rapat sungguhan.

## 3. Rekomendasi

| # | Rekomendasi | Tahap |
|---|---|---|
| 1 | Merge speaker memakai **overlap terbesar** atau **titik tengah** kata, bukan hanya `start` | Pipeline bagian 2 (diarization) |
| 2 | Pecah segmen panjang pada jeda >0,8 detik atau setiap ±7 detik | Export (`.srt`) |
| 3 | Pakai model `medium` (default di `.env`) untuk rapat sungguhan | Sekarang |
| 4 | Glosarium sebagai *initial prompt*, plus koreksi format angka/jam setelah transkripsi | v3 |

## 4. Uji berikutnya

| Uji | Isi | Status |
|---|---|---|
| Uji 2 | `sample1.m4a` dengan model `medium`, bandingkan dengan Uji 1 | Belum |
| Uji 3 | Rekaman dengan 2 pembicara atau lebih (untuk diarization) | Belum |
| Uji 4 | Rekaman dengan istilah kerja (SFAL, SFBD, POL, POD, nama kapal) | Belum |
