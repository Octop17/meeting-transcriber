# 02 · Token Hugging Face (untuk pemula)

## 1. Apa itu Hugging Face?

Hugging Face adalah seperti **"Play Store/GitHub khusus model AI"**. Model yang kita butuhkan disimpan di sana:

| Model | Fungsi | Perlu login? |
|---|---|---|
| Whisper (mis. `large-v3`, `medium`) | Mengubah suara jadi teks | Tidak |
| `pyannote/speaker-diarization-community-1` | Memisahkan siapa bicara kapan | **Ya**: login + setujui syarat penggunaan |

## 2. Apa itu token?

Token adalah **kunci khusus untuk aplikasi**, berupa teks panjang seperti `hf_AbCd123...`.

| Dunia nyata | Hugging Face |
|---|---|
| Kartu anggota perpustakaan | Akun Hugging Face |
| Tanda tangan formulir peminjaman | Klik setuju di halaman model pyannote |
| Kartu akses yang dititipkan ke kurir | **Token**, supaya script Python boleh mengunduh model atas namamu |

Token tipe **Read** hanya bisa mengunduh. Token ini tidak bisa mengubah atau menghapus apa pun di akunmu.

## 3. Token hanya dipakai SEKALI

```
[Pertama kali]  script + token → unduh model → simpan di folder models/
[Seterusnya]    model dibaca dari folder lokal → tanpa internet, tanpa token
```

Audio rapat **tidak pernah dikirim** ke Hugging Face. Diarization berjalan di laptop.

## 4. Langkah membuat token (±5 menit)

1. Daftar akun gratis di <https://huggingface.co>.
2. Buka halaman model <https://huggingface.co/pyannote/speaker-diarization-community-1>, isi formulir singkat, lalu klik setuju.
3. Masuk ke **Settings → Access Tokens → Create new token**.
   - Token type: **Read**
   - Nama: misalnya `meeting-transcriber-dev`
4. Salin tokennya (hanya ditampilkan sekali).

## 5. Menyimpan token dengan aman

1. Di folder proyek, salin file template:
   ```bash
   cp .env.example .env
   ```
2. Buka `.env`, lalu isi:
   ```
   HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxx
   ```
3. File `.env` sudah tercantum di `.gitignore`, jadi **tidak akan ikut ter-commit** ke GitHub.

**Jangan pernah:**
- menulis token langsung di dalam kode Python,
- mengirim token lewat chat/email,
- commit file `.env`.

Kalau token bocor, hapus token itu di **Settings → Access Tokens**, lalu buat yang baru.

## 6. Strategi untuk laptop kantor

| Langkah | Di mana | Token? |
|---|---|---|
| Unduh semua model | Mac (development) | Ya, sekali |
| Bundel model ke paket aplikasi | Mac / Windows build | Tidak |
| Menjalankan aplikasi | Laptop kantor | **Tidak**, tanpa akun dan tanpa koneksi luar |

Poin untuk pengajuan ke IT: *"Aplikasi berjalan 100% lokal dan tidak mengirim data keluar."*
