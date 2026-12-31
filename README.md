# Cloud Video Production Engine

Fondasi dan implementasi MVP mesin produksi video pendek berbasis cloud dengan pipeline modular dan visual hybrid AI + Asset Library.

## Sasaran MVP

Satu pengguna dapat menyiapkan project, memvalidasi naskah yang telah disetujui, mengompilasi storyboard, menyiapkan subtitle, menghasilkan narasi melalui adapter TTS opsional, merender video vertikal, lalu menjalankan QC teknis. Persetujuan final tetap dilakukan manusia.

## Standar output

- Vertikal 9:16, 1080 × 1920, 30 FPS.
- Target awal 45 detik (1.350 frame).
- MP4 H.264 + AAC.
- Narasi dan subtitle bahasa Indonesia.
- Tidak ada auto-publish.

## Stack

- Remotion + React + TypeScript untuk komposisi.
- Python + Pydantic + Typer untuk engine dan CLI.
- FFmpeg/ffprobe untuk finalisasi dan QC.
- SQLite untuk state job dan katalog aset awal.
- GitHub Actions untuk CI dan cloud render manual.

## Mulai cepat

Persyaratan: Python 3.11+, Node.js 20+, npm, FFmpeg, dan ffprobe.

```bash
python -m pip install -e ".[dev,tts]"
npm install
video-engine validate examples/sample-project.json
video-engine prepare examples/sample-project.json
video-engine render examples/sample-project.json
```

TTS opsional:

```bash
video-engine synthesize examples/sample-project.json --output public/audio/narration.mp3
```

Setelah itu isi `audio.narration_path` di project JSON dengan path relatif terhadap folder `public/`, misalnya `audio/narration.mp3`.

## CLI

- `validate`: validasi schema dan approval gate.
- `prepare`: hasilkan storyboard terstruktur dan draft subtitle scene-level.
- `synthesize`: TTS opsional melalui Edge TTS adapter.
- `render`: render Remotion, pastikan audio AAC tersedia, lalu QC.
- `qc`: periksa file video yang sudah ada.
- `catalog-register`: daftarkan metadata aset.

## Struktur penting

- `engine/`: model, orchestrator, state, asset catalog, provider adapters, subtitle, QC, CLI.
- `src/remotion/`: komposisi video.
- `examples/`: project contoh 45 detik.
- `.github/workflows/`: CI dan render manual.
- `docs/`: spesifikasi, arsitektur, pipeline, kontrak data, dan panduan operasi.

## Catatan batas implementasi

Fondasi engine dan jalur render telah disiapkan, tetapi belum diuji end-to-end pada runner GitHub Actions. Provider gambar AI eksternal belum dihubungkan ke vendor tertentu; visual AI memerlukan adapter, credential, dan pemeriksaan biaya/ketentuan. Asset Library saat ini menyediakan katalog dan pengaman lisensi dasar, bukan layanan object storage. Subtitle masih draft per scene, bukan word-level. Render cloud mengunggah artifact sementara, bukan penyimpanan permanen.

## Dokumen

- [Spesifikasi teknis](docs/technical-specification.md)
- [Arsitektur](docs/architecture.md)
- [Alur produksi](docs/production-flow.md)
- [Kontrak data](docs/data-contracts.md)
- [Rencana implementasi](docs/implementation-plan.md)
- [Operasional engine](docs/engine-operations.md)
