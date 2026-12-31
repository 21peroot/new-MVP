# Rencana Implementasi MVP

## Prinsip

Bangun vertical slice yang bisa diuji lebih dahulu: satu input storyboard sederhana menjadi satu video hasil render, kemudian tambahkan otomatisasi produksi secara bertahap. Jangan membangun dashboard/API/storage kompleks sebelum jalur render terbukti.

## Fase 0 — Fondasi repository
- Tetapkan struktur source dan dokumentasi.
- Tetapkan kontrak data serta aturan konfigurasi.
- Tambahkan aturan secret, ignore file media, dan dependency lock.
- Tetapkan strategi test dan lint.

**Selesai jika:** struktur dan kontrak disepakati serta repository dapat menjalankan pemeriksaan dasar.

## Fase 1 — Render proof of concept
- Buat komposisi Remotion statis dengan beberapa scene.
- Buat contoh narasi/audio dan subtitle lokal yang hak penggunaannya jelas.
- Render MP4 1080×1920 pada 30 FPS.
- Jalankan FFmpeg untuk pemeriksaan metadata dan audio.
- Ukur durasi render dan penggunaan storage pada runner aktual.

**Selesai jika:** satu video uji lolos QC teknis. Hasil benchmark menjadi dasar estimasi performa; belum ada janji detik per produksi.

## Fase 2 — Storyboard compiler dan timeline
- Implementasikan schema dan validasi storyboard.
- Konversi scene ke komposisi timeline.
- Validasi total frame, subtitle, dan audio cue.
- Tambahkan test untuk timing dan transisi.

**Selesai jika:** storyboard valid menghasilkan timeline deterministik.

## Fase 3 — Orchestrator
- Implementasikan stage runner, state, log, dan dependency.
- Tambahkan retry dan checksum cache.
- Mulai dengan satu job aktif.
- Simpan metadata job di SQLite.

**Selesai jika:** stage gagal dapat diulang dan stage yang tidak berubah tidak diproses ulang.

## Fase 4 — Hybrid visual dan Asset Library
- Definisikan adapter provider AI.
- Implementasikan katalog aset dan metadata lisensi.
- Tambahkan pencarian aset sederhana.
- Tambahkan motion graphics prosedural.
- Blokir aset dengan lisensi belum diverifikasi.

**Selesai jika:** scene dapat menggunakan visual AI, aset library, atau elemen prosedural dengan provenance tercatat.

## Fase 5 — Audio, subtitle, dan QC
- Definisikan adapter TTS Indonesia.
- Tambahkan audio processing dan subtitle timing.
- Tambahkan pemeriksaan file, codec, dimensi, FPS, durasi, stream audio, dan subtitle.
- Buat laporan QC.

**Selesai jika:** hasil render disertai laporan QC yang dapat ditelusuri.

## Fase 6 — Cloud workflow
- Tambahkan GitHub Actions workflow manual.
- Atur permission minimum dan secrets.
- Jalankan render dan QC di runner cloud.
- Simpan output ke artifact sementara atau object storage eksternal.
- Verifikasi kuota dan batas ukuran sesuai akun.

**Selesai jika:** workflow manual menghasilkan dan menyediakan video serta laporan QC.

## Fase 7 — Dashboard minimal (opsional setelah pipeline stabil)
- Tampilkan daftar project/job dan status stage.
- Izinkan input brief dan pemilihan storyboard.
- Tampilkan hasil QC dan tautan output.
- Approval final tetap eksplisit.

## Prioritas risiko

1. **Waktu render/kuota Actions:** ukur pada fase 1 sebelum memilih skala.
2. **Storage:** jangan menyimpan media besar di Git; tetapkan storage eksternal sebelum produksi rutin.
3. **Lisensi:** metadata wajib dan aset tidak terverifikasi diblokir.
4. **Kualitas fakta:** sumber dan review klaim wajib.
5. **Kualitas visual/audio:** QC otomatis ditambah review manusia.

## Definisi MVP selesai

MVP dianggap selesai ketika satu pengguna dapat memasukkan brief, meninjau naskah, menyetujui storyboard, menghasilkan video 45 detik vertikal melalui cloud workflow, memperoleh laporan QC, dan menyetujui hasil final secara manual.
