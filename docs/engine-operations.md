# Operasional Engine

## Lingkungan

Persyaratan: Python 3.11+, Node.js 20+, npm, FFmpeg, dan ffprobe.

```bash
python -m pip install -e ".[dev,cloud]"
npm install
video-engine validate examples/sample-project.json
video-engine prepare examples/sample-project.json
```

## Ide, riset, dan naskah

Semua text generation memakai Google AI Studio melalui `GEMINI_API_KEY` dan `GEMINI_TEXT_MODEL`.

1. `video-engine ideas --pillar "sains dan alam semesta" --count 10` menghasilkan kandidat ide; pemilihan topik tetap manual.
2. `video-engine research "topik"` menghasilkan research packet. URL dan dukungan klaim dari AI adalah draft, bukan bukti terverifikasi.
3. Buka setiap sumber asli. Verifikasi satu klaim perintah: `video-engine verify-research research.json CLAIM_ID --reviewer-note "Catatan pemeriksaan"`.
4. `video-engine generate-script research.json` membuat naskah pending.
5. `video-engine approve-script script.json --research-file research.json` hanya berhasil setelah semua klaim riset ditandai verified dan referensi klaim valid.

## Storyboard, visual, dan asset library

`video-engine compile-storyboard script.json --project-id ID --output project.json` mengalokasikan frame berdasarkan bobot kata dan menjaga total frame tepat. Scene baru menggunakan `visual.mode=ai` secara default.

Saat render:
- `ai`: gunakan Cloudflare Workers AI lalu AI Horde; hasil disimpan dan dipakai ulang lewat manifest/cache stage. Jika provider gagal, scene fallback ke procedural motion graphics.
- `asset`: wajib menyertakan `asset_ids` yang telah disetujui di `storage/asset-library.sqlite3`.
- `procedural`: tidak memerlukan provider eksternal.

Path media dalam project harus relatif terhadap folder Remotion `public/`. File gambar dipakai sebagai still visual, sedangkan `.mp4`, `.mov`, dan `.webm` diputar sebagai footage video tanpa audio asli agar tidak menimpa narasi. Kling/Runway/HeyGen tidak dipanggil otomatis; hasil CLI provider dapat direferensikan sebagai `visual.media_path`. Runway image-to-video memerlukan image URL publik. Daftarkan aset melalui `video-engine catalog-register ID PATH KIND LICENSE`, kemudian setujui melalui `video-engine catalog-approve ID --reviewer-note "Lisensi diperiksa"`. Aset UNVERIFIED, belum disetujui, hilang, atau berubah setelah checksum dicatat diblokir.

## Audio dan render

Gemini 3.8 Flash TTS memakai REST Interactions API di `v1beta`. Jalankan `video-engine synthesize project.json --output public/audio/narration.wav` untuk membuat narasi dan mengisi `audio.narration_path` pada project JSON.

Perintah produksi `video-engine render project.json --storage storage` juga otomatis membuat narasi jika belum tersedia. Narasi wajib. Jika Gemini key/audio tidak tersedia, render gagal; engine tidak lagi menyisipkan trek AAC kosong. Musik opsional di `audio.music_path`; SFX per scene memakai `audio_cues` dengan path relatif `public/`, `start_frame`, `duration_frames`, dan `volume`.

Render dijalankan Remotion, kemudian FFmpeg menormalkan mix ke loudness target dan menghasilkan AAC. QC memeriksa file, video/audio stream, resolusi, FPS, H.264, durasi, AAC, durasi audio, dan level suara. Audio senyap/terlalu pelan ditolak.

Subtitle SRT dan caption video masih scene-level. Sinkronisasi kata-per-kata membutuhkan forced alignment dan review manual.

## Job state dan retry

SQLite mencatat stage `visuals`, `audio`, `timeline`, `render`, dan `qc`. Stage runner memeriksa checksum input dan menggunakan kembali output `file://` yang masih ada ketika checksum tidak berubah. Jika stage gagal, status dicatat dan pemanggilan ulang dapat mengulang stage gagal serta stage turunannya yang checksum-nya berubah. File output yang sudah dihapus akan dibuat ulang.

## Cloud workflow dan storage

Workflow `Cloud Render` dijalankan manual di GitHub Actions. Gemini key wajib untuk proyek tanpa narration file. Workflow menyimpan artifact sementara 7 hari. Jika secrets S3-compatible telah diatur (`S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, opsional `S3_ENDPOINT_URL`), MP4, QC, dan SRT juga disimpan di bucket. Tidak ada bucket yang dibuat otomatis.

CI menjalankan unit test, typecheck, dan render smoke test. Smoke test memakai tone sintetis khusus CI agar tidak memakai kuota TTS. Jangan gunakan `--test-tone-audio` untuk video produksi.

## Provider berbayar

Kling, Runway, dan HeyGen hanya dapat dipanggil lewat perintah eksplisit dan membutuhkan `ENABLE_PAID_GENERATION=true`, flag provider masing-masing, key, dan `PAID_GENERATION_MAX_USD` positif. Nilai maksimum tersebut adalah approval gate operator, bukan hard cap billing. Pantau penggunaan melalui dashboard provider.

## Batasan yang diketahui

- Provider API live belum diuji dengan akun/key pengguna; pengujian lokal memakai mock/unit test.
- Model, saldo, permission, dan kuota akun provider dapat berbeda.
- Riset AI tidak menggantikan pemeriksaan sumber primer.
- Subtitle belum word-level.
- Object storage memerlukan bucket/credential yang disiapkan operator.
- QC otomatis tidak menggantikan review visual/editorial.
- Durasi render cloud belum dibenchmark pada akun/runner pengguna.


### Persistensi S3-compatible

Cloud Render mengunggah MP4, laporan QC, dan subtitle hanya jika `S3_BUCKET`, `S3_ACCESS_KEY_ID`, serta `S3_SECRET_ACCESS_KEY` tersedia. `S3_ENDPOINT_URL` digunakan untuk endpoint S3-compatible seperti Cloudflare R2; `S3_REGION` dapat diatur sebagai GitHub variable (default `auto`). Tanpa kredensial lengkap, hasil tetap disimpan sebagai GitHub Actions artifact.