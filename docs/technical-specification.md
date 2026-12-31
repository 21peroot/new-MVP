# Spesifikasi Teknis MVP

## 1. Sasaran dan batasan

Membangun mesin produksi video pendek berbasis cloud untuk satu pengguna. Fokus MVP adalah satu jalur produksi yang dapat menghasilkan satu video vertikal 45 detik, dari naskah yang disetujui sampai berkas final dan laporan QC.

Di luar lingkup MVP: multi-tenant, billing pelanggan, layanan untuk klien, aplikasi mobile, auto-publishing, render GPU khusus, dan orkestrasi terdistribusi.

## 2. Kriteria output

| Parameter | Nilai |
|---|---|
| Orientasi | Vertikal 9:16 |
| Resolusi | 1080 × 1920 |
| Frame rate | 30 FPS |
| Durasi sasaran | 45 detik |
| Jumlah frame | 1.350 |
| Format | MP4 |
| Video codec | H.264 |
| Audio codec | AAC |
| Bahasa narasi/subtitle | Indonesia |

Durasi dapat bervariasi jika proyek secara eksplisit memilih format lain. MVP mengutamakan preset 45 detik.

## 3. Stack yang direncanakan

- Runtime aplikasi: Node.js LTS dan Python versi stabil yang kompatibel dengan dependensi.
- Video composition: Remotion (React + TypeScript).
- Media processing: FFmpeg.
- API/orchestrator: Python + FastAPI bila API diperlukan; untuk fase pertama, CLI/job runner lebih sederhana.
- Metadata lokal MVP: SQLite.
- Validasi skema: JSON Schema atau Pydantic.
- CI dan cloud worker awal: GitHub Actions, dipicu manual.
- Penyimpanan media: direktori kerja sementara runner untuk job; penyimpanan objek eksternal diperlukan untuk persistensi jangka panjang.

Versi dependency dipatok melalui lockfile saat implementasi. Tidak boleh mengandalkan tag versi mengambang pada pipeline produksi.

## 4. Komponen utama

### 4.1 Orchestrator
Mengelola project, job, stage, dependency, status, retry, dan log. Satu job render aktif pada MVP.

### 4.2 Research dan script
Menyimpan klaim, sumber, tanggal akses, ringkasan bukti, naskah, dan status pemeriksaan. Klaim faktual tidak boleh dianggap tervalidasi hanya karena dibuat AI.

### 4.3 Storyboard compiler
Mengubah naskah yang disetujui menjadi daftar scene dengan durasi/frame, narasi, visual brief, aset, gerakan kamera, teks layar, transisi, dan audio cue.

### 4.4 Visual engine
Memilih antara visual AI, aset berlisensi, dan motion graphics prosedural. Provider AI dibuat melalui adapter agar vendor dapat diganti tanpa mengubah pipeline inti.

### 4.5 Asset Library
Menyimpan katalog metadata dan referensi lokasi file. Metadata minimum: ID, jenis, sumber, pemilik/pembuat bila diketahui, URL sumber, lisensi, batas penggunaan, tanggal diperoleh, checksum, dan status review.

### 4.6 Audio engine
Mengelola TTS bahasa Indonesia, musik, SFX, normalisasi, durasi, dan sinkronisasi. Provider TTS harus dapat diganti melalui adapter.

### 4.7 Timeline dan renderer
Menyusun semua track ke komposisi Remotion, lalu memproses output dengan FFmpeg. Renderer wajib menerima spesifikasi eksplisit dan menghasilkan log serta metadata output.

### 4.8 Quality Control
Memeriksa keberadaan file, codec, resolusi, FPS, durasi, audio, subtitle, aset hilang, dan indikasi frame hitam. Laporan QC tidak menggantikan review visual manusia.

## 5. Status dan retry

Status stage: PENDING, RUNNING, COMPLETED, FAILED, NEEDS_REVIEW, APPROVED, dan SKIPPED.

Setiap stage mencatat input version/checksum, output reference, waktu mulai/selesai, log, dan error terstruktur. Retry hanya mengulang stage gagal beserta dependensi turunannya yang memang terdampak. Cache hanya boleh digunakan jika checksum input, versi konfigurasi, dan versi tool cocok.

## 6. Keamanan

- Tidak menyimpan API key, token, atau credential dalam Git.
- Sediakan .env.example hanya berisi nama variabel dan nilai contoh nonrahasia.
- Gunakan GitHub Actions Secrets untuk credential workflow.
- Validasi file input dan batasi ukuran/tipe yang diterima.
- Jangan mengeksekusi perintah shell dari input naskah atau metadata yang tidak dipercaya.
- Batasi permission token workflow ke minimum yang dibutuhkan.
- Log tidak boleh mencetak secret.

## 7. Penyimpanan

Git hanya menyimpan source code, konfigurasi nonrahasia, dan dokumentasi. Media mentah, audio, hasil render, cache, dan backup disimpan di storage terpisah. Struktur logis yang disarankan:

`projects/<project_id>/{research,scripts,storyboards,assets,audio,renders,subtitles,reports}`

`asset_library/`, `cache/`, `temp/`, `backups/`

Lokasi fisik dan provider storage diputuskan sebelum persistensi cloud diimplementasikan.

## 8. Kriteria penerimaan MVP

1. Dapat memvalidasi input proyek dan naskah.
2. Dapat menghasilkan storyboard terstruktur.
3. Dapat menyelesaikan satu job render 1080×1920, 30 FPS.
4. Output MP4 dapat diputar dan sesuai parameter teknis.
5. Subtitle dan audio berada pada timeline yang benar.
6. QC menghasilkan laporan pass/fail yang dapat ditelusuri.
7. Stage gagal dapat diulang tanpa mengulang pekerjaan yang tidak berubah.
8. Tidak ada secret atau media besar yang masuk ke Git.
9. Publikasi tetap manual setelah review manusia.

Waktu render belum dijanjikan. Target performa ditetapkan setelah benchmark pada runner cloud yang benar-benar digunakan.
