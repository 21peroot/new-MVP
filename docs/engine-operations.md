# Operasional Engine

## Lingkungan
Persyaratan: Python 3.11+, Node.js 20+, npm, FFmpeg, dan ffprobe.

```bash
python -m pip install -e ".[dev,tts,cloud]"
npm install
video-engine validate examples/sample-project.json
video-engine prepare examples/sample-project.json
video-engine render examples/sample-project.json
```

## Ide dan topik
`video-engine ideas --pillar "sains dan alam semesta" --count 10` menghasilkan daftar ide. Pemilihan topik tetap manual sebelum riset dimulai.

## Konfigurasi AI
Set environment `AI_BASE_URL`, `AI_API_KEY`, `AI_TEXT_MODEL`, dan `AI_IMAGE_MODEL`. Adapter memakai pola endpoint OpenAI-compatible untuk Chat Completions dan Images. Nama model dan dukungan endpoint bergantung pada provider. Secret hanya boleh dimasukkan melalui environment atau secret manager.

## Riset dan naskah
1. `video-engine research "topik"` membuat research packet; semua klaim berstatus needs_review.
2. Periksa setiap sumber manual, lalu tandai klaim: `video-engine verify-research research.json CLAIM_ID --reviewer-note "Catatan pemeriksaan"`.
3. `video-engine generate-script research.json` membuat naskah draft.
4. `video-engine approve-script script.json --research-file research.json` hanya berhasil jika semua klaim dalam packet sudah diverifikasi dan ID klaim valid.

## Storyboard dan visual
`video-engine compile-storyboard script.json --project-id ID --output project.json` mengalokasikan durasi scene berdasarkan bobot narasi dan menjaga total frame tepat. Naskah harus berstatus approved. Renderer mendukung visual prosedural atau media di folder Remotion `public/`, gerakan push/pull/pan, overlay teks, caption scene-level, serta fade/cut.

`video-engine generate-visual "prompt" --output public/ai/scene.png` menggunakan provider image yang dikonfigurasi. Path pada JSON scene harus relatif terhadap `public/`.

## TTS
`video-engine synthesize project.json --output public/audio/narration.mp3` menghasilkan satu track narasi dari teks seluruh scene. Isi `audio.narration_path` dengan path relatif ke folder `public/`. Edge TTS memerlukan jaringan dan tunduk pada ketentuan penyedia.

## Asset Library
Daftarkan aset: `video-engine catalog-register ID PATH KIND LICENSE`. Aset baru selalu berstatus NEEDS_REVIEW. Persetujuan eksplisit: `video-engine catalog-approve ID --reviewer-note "Lisensi diperiksa"`. Aset UNVERIFIED tidak dapat disetujui; file yang berubah setelah didaftarkan harus didaftarkan ulang.

## Pipeline dan storage
Pipeline runner mendukung dependency, status stage, retry setelah gagal, dan reuse output jika checksum input sama. State job disimpan di SQLite. Adapter filesystem lokal tersedia. Adapter S3-compatible tersedia sebagai optional extra: `pip install -e ".[cloud]"`. Isi `S3_ENDPOINT_URL`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, dan `S3_REGION` pada environment/secret manager. Gunakan `video-engine storage upload` dan `video-engine storage download` untuk transfer object. Belum ada bucket yang dibuat.

## Cloud render
Workflow `Cloud Render` dapat dijalankan manual dari tab Actions. Workflow memasang FFmpeg dan browser Remotion, merender project, menjalankan QC, lalu mengunggah output sebagai artifact sementara selama 7 hari.

## Batas implementasi
- Provider AI menggunakan endpoint OpenAI-compatible; kecocokan fitur bergantung pada vendor/model.
- Object storage memerlukan bucket dan credential yang disiapkan operator.
- Subtitle masih scene-level, bukan word-level alignment.
- Tidak ada auto-publish.
- Waktu render belum dijanjikan sebelum benchmark.
- QC teknis tidak menggantikan review visual manusia.
