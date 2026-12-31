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

## TTS
`video-engine synthesize examples/sample-project.json --output public/audio/narration.mp3` menghasilkan satu track narasi dari seluruh teks scene. Setelah itu isi `audio.narration_path` di project JSON dengan path relatif ke folder `public/`, misalnya `audio/narration.mp3`. Edge TTS membutuhkan jaringan dan tunduk pada ketentuan layanan penyedia.

## Project dan timing
Project harus memiliki `approval.script = "approved"`. Setiap scene memiliki ID unik dan durasi frame positif. Target 45 detik pada 30 FPS berarti 1.350 frame. Subtitle otomatis adalah draft per scene; untuk subtitle kata demi kata diperlukan forced alignment.

## Media
Path `audio.narration_path`, `audio.music_path`, dan `visual.media_path` menunjuk file di folder Remotion `public/`. File media tidak boleh disimpan di Git. Untuk workflow cloud, media harus tersedia pada runner melalui storage eksternal atau mekanisme input yang aman.

## Asset Library
Daftarkan aset:
`video-engine catalog-register ID PATH KIND LICENSE`

Lisensi yang belum diketahui harus diberi nilai `UNVERIFIED` dan tidak boleh dipakai untuk publikasi. Review dan persetujuan lisensi harus dilakukan operator. File yang berubah setelah didaftarkan harus didaftarkan ulang.

## Cloud render
Jalankan workflow `Cloud Render` secara manual dari tab Actions. Output render dan laporan QC diunggah sebagai artifact sementara selama 7 hari. Runner GitHub Actions bersifat sementara; artifact bukan object storage permanen.

## Batas implementasi
- Provider gambar AI eksternal belum dikonfigurasi.
- Asset catalog lokal tersedia, object storage belum diintegrasikan.
- Subtitle masih scene-level.
- Tidak ada auto-publish.
- Waktu render belum dijanjikan sebelum benchmark.
- QC teknis tidak menggantikan review visual manusia.
