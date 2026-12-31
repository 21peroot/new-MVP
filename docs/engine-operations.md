# Operasional Engine

## Lingkungan
Persyaratan: Python 3.11+, Node.js 20+, npm, FFmpeg, dan ffprobe.

```bash
python -m pip install -e ".[dev,tts]"
npm install
video-engine validate examples/sample-project.json
video-engine prepare examples/sample-project.json
video-engine render examples/sample-project.json
```

## Pipeline
Pipeline runner mendukung urutan stage, dependency, status, retry setelah gagal, dan reuse hasil stage jika checksum input sama. State job disimpan di SQLite. Workflow Actions membatasi satu render aktif melalui concurrency group.

## Riset dan naskah
Riset disimpan sebagai packet berisi klaim dan sumber. Setiap klaim harus diperiksa manusia dan berstatus `verified` sebelum digunakan untuk naskah publikasi. Naskah wajib memuat hook, body, closing, dan referensi claim ID. Adapter `ScriptProvider` disediakan sebagai kontrak integrasi; vendor LLM belum diaktifkan.

## Storyboard dan visual
Storyboard compiler mengalokasikan durasi scene berdasarkan bobot panjang narasi dan menjaga total frame tepat. Naskah harus berstatus approved. Renderer mendukung visual prosedural atau media yang ditempatkan di folder Remotion `public/`, gerakan push/pull/pan, overlay teks, caption scene-level, serta fade/cut. Adapter AI visual tersedia sebagai kontrak, tetapi provider gambar eksternal belum dikonfigurasi.

## TTS
`video-engine synthesize examples/sample-project.json --output public/audio/narration.mp3` menghasilkan satu track narasi dari teks seluruh scene. Isi `audio.narration_path` dengan path relatif ke folder `public/`. Edge TTS memerlukan jaringan dan tunduk pada ketentuan penyedia.

## Asset Library
Daftarkan aset: `video-engine catalog-register ID PATH KIND LICENSE`. Aset baru selalu berstatus NEEDS_REVIEW. Persetujuan eksplisit: `video-engine catalog-approve ID --reviewer-note "Lisensi diperiksa"`. Aset UNVERIFIED tidak dapat disetujui; file yang berubah setelah didaftarkan harus didaftarkan ulang.

## Storage
Adapter filesystem lokal tersedia untuk persistensi pada host. GitHub Actions runner tetap bersifat sementara. Object storage eksternal (S3-compatible) belum dihubungkan dan harus dipilih serta dikonfigurasi sebelum produksi rutin.

## Cloud render
Jalankan workflow `Cloud Render` secara manual dari tab Actions. Output render dan laporan QC diunggah sebagai artifact sementara selama 7 hari. Artifact bukan pengganti object storage permanen.

## Batas implementasi
- Adapter kontrak riset/naskah dan visual tersedia; provider LLM/image belum diaktifkan.
- Object storage eksternal belum diintegrasikan.
- Subtitle masih draft/caption scene-level, bukan word-level alignment.
- Tidak ada auto-publish.
- Waktu render belum dijanjikan sebelum benchmark.
- QC teknis tidak menggantikan review visual manusia.
