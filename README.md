# Cloud Video Production Engine

Mesin produksi video pendek berbasis cloud untuk satu pengguna, dengan alur modular dan visual hybrid AI + Asset Library.

## Target output MVP

- Vertikal 9:16, 1080 × 1920, 30 FPS.
- Durasi target 45 detik (1.350 frame).
- MP4 H.264 + AAC.
- Narasi dan subtitle bahasa Indonesia.
- Tidak ada auto-publish; persetujuan final tetap manual.

## Stack

- Remotion + React + TypeScript untuk komposisi dan motion.
- Python + Pydantic + Typer untuk engine dan CLI.
- FFmpeg/ffprobe untuk finalisasi dan QC.
- SQLite untuk state job dan katalog aset awal.
- GitHub Actions untuk CI dan cloud render manual.
- Adapter storage filesystem lokal dan S3-compatible.

## Persyaratan

Python 3.11+, Node.js 20+, npm, FFmpeg, dan ffprobe.

## Mulai cepat

```bash
python -m pip install -e ".[dev,cloud]"
npm install
video-engine validate examples/sample-project.json
video-engine prepare examples/sample-project.json
video-engine render examples/sample-project.json
```

## Alur produksi AI ke video

1. Atur `AI_BASE_URL`, `AI_API_KEY`, `AI_TEXT_MODEL`, dan `AI_IMAGE_MODEL` bila memakai model teks OpenAI-compatible. Visual otomatis mencoba Cloudflare Workers AI lalu AI Horde; jika keduanya gagal, gunakan asset library/procedural.
2. Buat ide: `video-engine ideas --pillar "sains dan alam semesta" --count 10`.
3. Pilih topik secara manual, lalu buat riset: `video-engine research "topik terpilih"`.
4. Buka dan periksa setiap sumber. Tandai klaim satu per satu: `video-engine verify-research storage/research/research.json claim-001 --reviewer-note "Sumber primer diperiksa"`.
5. Buat naskah: `video-engine generate-script storage/research/research.json`.
6. Review naskah, lalu setujui dengan research packet: `video-engine approve-script storage/scripts/script.json --research-file storage/research/research.json`.
7. Compile storyboard: `video-engine compile-storyboard storage/scripts/script.json --project-id video-001 --output storage/video-001.json`.
8. Siapkan visual AI: `video-engine generate-visual "prompt visual" --output public/ai/scene-01.png`, atau gunakan aset yang lisensinya telah disetujui.
9. Tambahkan path media ke scene JSON. Buat narasi dengan Gemini TTS: isi `GEMINI_API_KEY` dari Google AI Studio, lalu jalankan `video-engine synthesize storage/video-001.json --output public/audio/narration.wav`.
10. Jalankan `video-engine prepare storage/video-001.json`, lalu `video-engine render storage/video-001.json`.

## Provider visual, video, dan TTS

- Image: Cloudflare Workers AI FLUX.1 Schnell, lalu AI Horde sebagai fallback gratis. Jika gagal, pipeline harus memakai aset berlisensi yang telah disetujui atau motion graphics prosedural.
- TTS: Gemini native audio melalui `generateContent`, default model `gemini-3.8-flash-tts`, menghasilkan WAV PCM 24 kHz. Atur `GEMINI_API_KEY` dan opsional `GEMINI_TTS_MODEL` / `GEMINI_TTS_STYLE`.
- Video sinematik berbayar: Kling atau Runway melalui `video-engine generate-video`.
- Presenter/avatar: HeyGen melalui `video-engine generate-presenter`.
- Kling, Runway, dan HeyGen tidak dipanggil otomatis. Wajib set `ENABLE_PAID_GENERATION=true`, flag provider masing-masing (`ENABLE_KLING`, `ENABLE_RUNWAY`, `ENABLE_HEYGEN`) dan `PAID_GENERATION_MAX_USD` lebih dari nol. Variabel budget ini adalah persetujuan operator, bukan hard cap billing otomatis; periksa dan batasi pemakaian melalui dashboard masing-masing provider.
- Di GitHub Actions, input `synthesize_narration` secara default false untuk mencegah penggunaan kuota tanpa sengaja. Aktifkan hanya saat ingin membuat narasi Gemini.
- Simpan semua credential sebagai GitHub Actions Secrets; jangan commit key.

## Object storage

Install dukungan cloud dengan `pip install -e ".[cloud]"`, lalu isi variabel S3 di environment/secret manager. Upload dan download:

```bash
video-engine storage upload storage/projects/video-001/renders/video-001.mp4 projects/video-001/renders/video-001.mp4
video-engine storage download projects/video-001/renders/video-001.mp4 downloads/video-001.mp4
```

## Subsistem

- Idea generation dan topic selection manual.
- Research packet, sumber, dan verifikasi klaim.
- Script draft dan approval gate.
- Storyboard compiler dengan alokasi frame.
- Free-first image provider routing (Cloudflare Workers AI → AI Horde) dan visual procedural/asset.
- Paid video adapters untuk Kling, Runway, serta presenter HeyGen dengan opt-in eksplisit.
- Asset catalog, checksum, dan approval lisensi.
- Gemini 3.8 Flash TTS melalui Google AI Studio Gemini API (WAV); Edge TTS tetap tersedia sebagai adapter legacy opsional.
- Subtitle draft per scene.
- Remotion timeline, camera motion, text overlays, fade/cut.
- Pipeline state, dependency check, checksum reuse, dan retry.
- FFmpeg/ffprobe QC.
- Filesystem/S3-compatible storage adapters.
- GitHub Actions CI dan cloud render manual.

## Batas implementasi sebelum produksi rutin

- Text idea/research/script generation masih memakai adapter OpenAI-compatible; endpoint/model/biaya perlu dipilih dan dikonfigurasi.
- Adapter video berbayar belum divalidasi lewat panggilan API; model ID, akses akun, saldo, dan parameter provider perlu dikonfirmasi saat pengujian yang diizinkan.
- Object storage harus dikonfigurasi dengan bucket dan credential sendiri; belum ada bucket yang disiapkan.
- Subtitle masih scene-level; sinkronisasi kata memerlukan forced alignment.
- QC teknis belum menggantikan review visual manusia.
- Belum ada auto-publish.
- Waktu render baru dapat dipatok setelah benchmark.

## Dokumen

- [Spesifikasi teknis](docs/technical-specification.md)
- [Arsitektur](docs/architecture.md)
- [Alur produksi](docs/production-flow.md)
- [Kontrak data](docs/data-contracts.md)
- [Rencana implementasi](docs/implementation-plan.md)
- [Operasional engine](docs/engine-operations.md)
