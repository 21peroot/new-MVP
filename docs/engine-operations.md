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

## Riset dan naskah
Riset disimpan sebagai packet berisi klaim dan sumber. Setiap klaim harus diperiksa manusia dan berstatus `verified` sebelum dapat digunakan untuk naskah publikasi. Naskah wajib memuat hook, body, closing, dan referensi claim ID. Adapter `ScriptProvider` disediakan sebagai kontrak integrasi; belum ada vendor LLM yang diaktifkan.

## Storyboard
`compile_storyboard` mengalokasikan durasi scene berdasarkan bobot panjang narasi dan menjaga total frame tetap tepat. Naskah harus berstatus approved. Visual direction menjadi brief awal scene dan dapat diedit sebelum render.

## TTS
`video-engine synthesize examples/sample-project.json --output public/audio/narration.mp3` menghasilkan satu track narasi dari seluruh teks scene. Isi `audio.narration_path` dengan path relatif ke folder `public/`. Edge TTS memerlukan jaringan dan tunduk pada ketentuan penyedia.

## Asset Library
Daftarkan aset: `video-engine catalog-register ID PATH KIND LICENSE`. Aset baru selalu berstatus NEEDS_REVIEW. Persetujuan eksplisit: `video-engine catalog-approve ID --reviewer-note "Lisensi diperiksa"`. Aset UNVERIFIED tidak dapat disetujui; file yang berubah setelah didaftarkan harus didaftarkan ulang.

## Media dan cloud
Path audio dan visual menunjuk file di folder Remotion `public/`. Media tidak boleh disimpan di Git. Workflow Cloud Render dapat dijalankan manual dari tab Actions; output disimpan sebagai artifact sementara selama 7 hari. Runner bukan penyimpanan permanen.

## Batas implementasi
- Adapter kontrak riset/naskah dan visual tersedia; provider LLM/image belum diaktifkan.
- Asset catalog lokal tersedia; object storage belum diintegrasikan.
- Subtitle masih draft per scene, bukan word-level.
- Tidak ada auto-publish.
- Waktu render belum dijanjikan sebelum benchmark.
- QC teknis tidak menggantikan review visual manusia.
