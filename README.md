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

## Persyaratan

Python 3.11+, Node.js 20+, npm, FFmpeg, dan ffprobe.

## Mulai cepat

```bash
python -m pip install -e ".[dev,tts]"
npm install
video-engine validate examples/sample-project.json
video-engine prepare examples/sample-project.json
video-engine render examples/sample-project.json
```

## Alur AI ke video

1. Atur `AI_BASE_URL`, `AI_API_KEY`, `AI_TEXT_MODEL`, dan `AI_IMAGE_MODEL` dari penyedia OpenAI-compatible.
2. Buat riset: `video-engine research "topik video"`.
3. Buka dan periksa setiap sumber. Tandai klaim satu per satu setelah diverifikasi: `video-engine verify-research storage/research/research.json claim-001 --reviewer-note "Sumber primer diperiksa"`.
4. Buat naskah: `video-engine generate-script storage/research/research.json`.
5. Review naskah, lalu setujui dengan research packet: `video-engine approve-script storage/scripts/script.json --research-file storage/research/research.json`.
6. Compile storyboard: `video-engine compile-storyboard storage/scripts/script.json --project-id video-001 --output storage/video-001.json`.
7. Siapkan visual AI: `video-engine generate-visual "prompt visual" --output public/ai/scene-01.png`, atau masukkan aset berlisensi yang telah disetujui.
8. Tambahkan path media ke scene JSON. Buat narasi opsional: `video-engine synthesize storage/video-001.json`.
9. Jalankan `video-engine prepare storage/video-001.json` lalu `video-engine render storage/video-001.json`.

AI provider hanya aktif jika endpoint, API key, dan model telah dikonfigurasi. Jangan pernah memasukkan secret ke Git. Output AI dan sumber harus diperiksa manusia.

## CLI dan subsistem

- Research packet, sumber, dan verifikasi klaim.
- Script draft dan approval gate.
- Storyboard compiler dengan alokasi frame.
- AI image provider adapter dan visual procedural/asset.
- Asset catalog, checksum, dan approval lisensi.
- Edge TTS adapter opsional.
- Subtitle draft per scene.
- Remotion timeline, camera motion, text overlays, fade/cut.
- Pipeline state, dependency check, checksum reuse, dan retry.
- FFmpeg/ffprobe QC.
- GitHub Actions CI dan cloud render manual.

## Batas implementasi sebelum produksi rutin

- AI provider memakai API OpenAI-compatible; endpoint/model/biaya perlu dipilih dan dikonfigurasi.
- Object storage cloud permanen belum terintegrasi; runner GitHub Actions hanya sementara.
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
