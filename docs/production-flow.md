# Alur Produksi

## Tahapan end-to-end

| # | Stage | Input | Output | Gate |
|---:|---|---|---|---|
| 1 | Ide generator | Pilar/topik | Daftar ide | Pilih topik |
| 2 | Topic selection | Daftar ide | Topic brief | Persetujuan topik |
| 3 | Research | Topic brief | Klaim dan sumber | Verifikasi fakta |
| 4 | Script generator | Riset tervalidasi | Naskah + referensi | Review naskah |
| 5 | Storyboard | Naskah approved | Scene plan | Validasi struktur |
| 6 | Visual production | Scene plan | Visual dan aset | Lisensi/visual QC |
| 7 | Voice & audio | Naskah approved | Narasi, musik, SFX | Audio QC |
| 8 | Timeline composition | Scene + media | Timeline | Validasi timing |
| 9 | Rendering | Timeline | MP4 draft | Render selesai |
| 10 | Quality control | MP4 + spesifikasi | QC report | Lulus otomatis |
| 11 | Final review | MP4 + QC report | Keputusan final | Approval manusia |
| 12 | Export | Video approved | Final deliverable | Arsip |

## Detail stage

### Riset
Setiap klaim penting dicatat dengan sumber, URL, tanggal akses, dan catatan verifikasi. Jika sumber saling bertentangan atau bukti tidak cukup, klaim ditandai untuk diperiksa atau dihapus. AI tidak boleh mengarang kutipan maupun sumber.

### Naskah
Naskah memiliki hook, isi, dan penutup. Durasi target 45 detik harus diperiksa terhadap estimasi kecepatan narasi. Angka durasi akhir ditetapkan setelah voice generation dan penyesuaian storyboard, bukan hanya berdasarkan jumlah kata.

### Storyboard
Setiap scene memuat ID, urutan, durasi/frame, kalimat narasi, tujuan visual, tipe sumber visual, prompt bila memakai AI, referensi aset, gerakan kamera, teks layar, transisi, dan audio cue.

### Produksi visual hybrid
- AI: visual khusus yang tidak tersedia di library.
- Asset Library: footage, foto, tekstur, musik, SFX, font, dan overlay yang lisensinya tercatat.
- Procedural: peta, diagram, angka, grafik, label, dan tipografi animasi.

Komposisi AI/library/procedural fleksibel per scene. Angka persentase bukan batas keras.

### Audio
Narasi Indonesia dihasilkan melalui adapter TTS. Musik dan SFX hanya digunakan jika hak pakai jelas. Mixing menjaga suara narator tetap terbaca. Subtitle diturunkan dari naskah final dan diselaraskan dengan audio.

### Render dan QC
Render draft dilakukan pada preset output. QC otomatis mengecek spesifikasi teknis, stream audio/video, durasi, subtitle, dan file yang hilang. Pemeriksaan visual manual tetap wajib untuk artefak AI, salah eja, kontinuitas, dan kualitas cerita.

## Kebijakan approval

- Naskah harus disetujui sebelum produksi visual final.
- Video harus melewati QC dan review manusia sebelum dianggap final.
- Workflow tidak mengunggah konten ke platform sosial secara otomatis.
- Perubahan naskah setelah approval membatalkan cache stage turunan yang terdampak.
