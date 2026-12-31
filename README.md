# Cloud Video Production Engine

Fondasi MVP untuk mesin produksi video pendek berbasis cloud dengan alur hybrid AI + Asset Library.

## Tujuan MVP

Menghasilkan video pengetahuan berbahasa Indonesia secara konsisten melalui pipeline yang dapat diulang, diuji, dan diaudit. Sistem dirancang untuk satu pengguna, cloud rendering, dan biaya operasional minimal.

## Standar output awal

- Rasio: vertikal 9:16
- Resolusi: 1080 × 1920
- Frame rate: 30 FPS
- Durasi target MVP: 45 detik (1.350 frame)
- Container: MP4
- Video: H.264
- Audio: AAC
- Subtitle: Bahasa Indonesia
- Publikasi: selalu memerlukan persetujuan manusia

## Arsitektur MVP

- **Orchestrator:** mengatur tahapan produksi, status, retry, dan dependensi.
- **Research & Script:** menyiapkan riset bersumber dan naskah.
- **Storyboard:** mengubah naskah menjadi spesifikasi scene terstruktur.
- **Visual:** menggabungkan visual AI, Asset Library, dan motion graphics prosedural.
- **Audio:** mengelola narasi TTS, musik, dan efek suara.
- **Timeline & Renderer:** menyusun scene dan merender dengan Remotion serta FFmpeg.
- **Quality Control:** memeriksa hasil render sebelum review manusia.
- **Cloud worker:** GitHub Actions untuk eksekusi job manual pada fase awal.

## Status implementasi

Repository ini sedang memasuki tahap fondasi. Dokumen spesifikasi dan kontrak data menjadi acuan sebelum implementasi modul. Workflow render belum diaktifkan dan tidak ada publikasi otomatis.

## Dokumen

- [Spesifikasi teknis](docs/technical-specification.md)
- [Arsitektur](docs/architecture.md)
- [Alur produksi](docs/production-flow.md)
- [Kontrak data](docs/data-contracts.md)
- [Rencana implementasi](docs/implementation-plan.md)

## Prinsip

1. Fakta harus dapat ditelusuri ke sumber.
2. Setiap aset harus memiliki metadata dan status lisensi.
3. Tahap yang gagal dapat diulang tanpa mengulang tahap yang tidak berubah.
4. File media dan hasil render tidak disimpan di Git.
5. Secret dan API key hanya disimpan melalui secret manager.
6. Tidak ada auto-publish tanpa persetujuan manusia.
