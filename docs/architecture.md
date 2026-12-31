# Arsitektur Sistem

## 1. Gambaran umum

Sistem menggunakan pipeline modular dengan satu orchestrator. Artefak antar tahap disimpan sebagai file terstruktur dan metadata job dicatat di SQLite pada fase awal.

```mermaid
flowchart TD
  A[Project brief] --> B[Research]
  B --> C[Script]
  C --> D{Human approval}
  D -->|Approved| E[Storyboard compiler]
  E --> F[Visual production]
  E --> G[Voice and audio]
  F --> H[Timeline composer]
  G --> H
  H --> I[Remotion renderer]
  I --> J[FFmpeg processing]
  J --> K[Quality control]
  K --> L{Final human review}
  L -->|Approved| M[Export final]
  L -->|Needs changes| E
```

## 2. Batas tanggung jawab

- **Control plane:** project state, job queue, stage orchestration, configuration, and logs.
- **Production workers:** research processing, asset preparation, audio generation, composition, rendering, and QC.
- **Storage plane:** project artifacts, asset library, temporary files, and final exports.
- **Human approval gates:** approval of script and final video.

Pada MVP, control plane dan worker dapat berjalan dalam satu workflow/job. Pemisahan layanan baru dilakukan jika beban atau kebutuhan operasional membuktikannya.

## 3. Pilihan teknologi

Remotion menangani komposisi scene berbasis React. FFmpeg menangani encoding, audio processing, dan pemeriksaan media. Python dapat menangani orchestrator, riset, metadata, dan QC. Integrasi Node/Python dilakukan melalui file kontrak JSON dan command line yang tervalidasi.

Tidak perlu membangun backend API penuh sebelum jalur render command-line terbukti. FastAPI dapat ditambahkan ketika dashboard membutuhkan endpoint.

## 4. Cloud execution

GitHub Actions digunakan sebagai runner sementara yang menjalankan workflow secara manual pada fase awal. Runner bukan server permanen dan bukan penyimpanan persisten. Job mengambil source, menyiapkan dependency, memproses input, render, QC, lalu mengunggah artifact atau mengirim output ke storage eksternal yang dikonfigurasi.

Batas menit, ukuran artifact, dan kebijakan retensi bergantung pada paket serta kebijakan GitHub yang berlaku. Periksa kuota aktual sebelum menjadikan Actions sebagai jalur produksi rutin. Runner standar tidak diasumsikan memiliki GPU.

## 5. Ketahanan dan idempotensi

Setiap stage harus memiliki input yang eksplisit dan output yang dapat diidentifikasi. Stage yang sama dengan input dan konfigurasi sama dapat menggunakan cache. Kegagalan dicatat sebagai error terstruktur; retry harus aman dan tidak menggandakan output final. Penamaan artefak menggunakan project ID, job ID, stage, dan versi.

## 6. Prinsip desain

- Modular, tetapi tidak memecah MVP menjadi banyak microservice.
- Provider AI/TTS/storage diakses melalui adapter.
- Data kontrak berversi.
- Semua aset memiliki provenance dan metadata lisensi.
- Tidak ada publikasi otomatis.
- Biaya dan waktu render diukur dari benchmark, bukan diasumsikan.
