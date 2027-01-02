# Cloud Video Production Engine

Mesin produksi video pendek cloud untuk satu pengguna. Pipeline menghubungkan naskah dan storyboard, visual sinematik, Edge TTS, timeline Remotion, FFmpeg, QC, dan ekspor. Tidak ada auto-publish.

## Target output

- Vertikal 9:16, 1080 × 1920, 30 FPS; durasi akhir mengikuti audio narasi.
- MP4 H.264 + AAC, narasi Indonesia wajib, musik/SFX opsional.
- Subtitle SRT dan highlight kata yang tersinkron dengan narasi.
- Human approval untuk klaim riset, naskah, dan video final.

## Stack dan prasyarat

- Python 3.11+, Pydantic, Typer, SQLite.
- Node.js 20+, Remotion 4, React, TypeScript.
- FFmpeg + ffprobe.
- Edge TTS untuk narasi tanpa API key, Gemini, atau OpenVoice.
- Cloudflare Workers AI → AI Horde untuk image generation gratis/fallback.
- Kling, Runway, HeyGen hanya jika operator mengaktifkan provider berbayar secara eksplisit.
- Filesystem lokal atau storage S3-compatible (mis. Cloudflare R2) untuk persistensi.

```bash
python -m pip install -e ".[dev,cloud]"
npm install
```

## Konfigurasi

Salin `.env.example` ke environment runner atau masukkan credential di GitHub Actions Secrets. Jangan commit `.env` atau API key.

Wajib untuk produksi dengan narasi otomatis:

- `EDGE_TTS_VOICE` opsional (default `id-ID-GadisNeural`).

Visual gratis:

- `CLOUDFLARE_ACCOUNT_ID` dan `CLOUDFLARE_API_TOKEN`.
- `AI_HORDE_API_KEY` untuk fallback komunitas.

Penyimpanan S3/R2 opsional: `S3_ENDPOINT_URL`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `S3_REGION`.

## Alur produksi

1. `video-engine ideas --pillar "sains dan alam semesta" --count 10` menghasilkan ide; pilih topik secara manual.
2. `video-engine research "topik terpilih"` menghasilkan research draft. Semua sumber dan klaim AI dianggap belum diverifikasi.
3. Buka sumber asli, cek dukungan setiap klaim, lalu tandai satu per satu: `video-engine verify-research research.json claim-001 --reviewer-note "Sumber primer diperiksa"`.
4. `video-engine generate-script research.json` menghasilkan draft naskah.
5. Review naskah, lalu `video-engine approve-script script.json --research-file research.json`.
6. `video-engine compile-storyboard script.json --project-id video-001 --output video-001.json` membuat scene plan narasi dengan minimal 10 adegan produksi.
7. Scene dengan `visual.mode=ai` otomatis mencoba Cloudflare lalu AI Horde saat render; jika keduanya gagal, scene turun ke motion graphics prosedural. Scene `asset` harus menunjuk `asset_id` yang sudah disetujui di katalog lisensi.
8. `video-engine render video-001.json --storage storage` otomatis membuat narasi Edge TTS jika `audio.narration_path` belum diisi. Audio dan metadata batas kata diambil dari Edge TTS.
9. Engine merender dengan Remotion, menormalkan mix audio dengan FFmpeg, membuat SRT, lalu menjalankan QC video dan audio.
10. Review MP4 dan laporan QC secara manual sebelum dianggap final atau dipublikasikan.

## Render cloud melalui GitHub Actions

Jalankan workflow **Cloud Render** dari tab Actions. Workflow otomatis memakai proyek cerita 3 yang sudah ditetapkan di repository, menggunakan Edge TTS, merender dengan Remotion, dan memeriksa audio/video. Tidak perlu memasukkan path JSON dan tidak diperlukan Gemini atau OpenVoice. Output tersedia sebagai artifact selama 7 hari. Jika S3-compatible secrets sudah disiapkan, output MP4, QC, dan SRT juga diunggah ke bucket.

CI memakai `--test-tone-audio` khusus smoke test untuk menguji jalur audio tanpa menghabiskan kuota TTS. Opsi ini hanya untuk CI, bukan produksi.

## Visual dan Asset Library

- `ai`: generasi image gratis Cloudflare → AI Horde; fallback procedural jika provider tidak tersedia.
- `asset`: memakai `asset_ids` yang harus sudah diregistrasi dan disetujui lisensinya.
- `procedural`: motion graphics/diagram/typography tanpa provider eksternal.

### Animasi sinematik

Motion graphics tetap menjadi bahasa visual utama: gambar AI/asset menjadi bahan visual, sedangkan Remotion mengatur komposisi, gerak kamera, parallax sederhana, atmosfer, transisi, dan tipografi.

Satu scene dapat memakai satu visual utama dan beberapa `visual.layers` untuk foreground, karakter, objek, kabut, cahaya, atau tekstur. Setiap layer memiliki posisi/ukuran, opacity, urutan tumpukan, dan gerak independen (`drift`, `rise`, `sway`, `slow_push_in`). Variasi visual ditentukan oleh kebutuhan cerita: tidak semua scene harus memakai karakter atau susunan layer yang sama.

Gerak dibuat deterministik per frame agar hasil konsisten dan hemat komputasi. Kaya visual tidak berarti menambah simulasi berat atau mengubah seluruh adegan menjadi video AI. Klip video AI tetap opsional dan hanya dipakai jika operator secara eksplisit mengaktifkan provider berbayar, khusus untuk gerakan yang tidak dapat dicapai dengan baik melalui Remotion.

Contoh struktur layer di dalam `visual`:
```json
{
  "mode": "ai",
  "brief": "Bahtera melintasi badai",
  "media_path": "ai/storm-ocean-background.webp",
  "layers": [
    { "media_path": "ai/ark-cutout.png", "role": "subject", "x": 4, "y": 34, "width": 92, "height": 48, "z_index": 2, "movement": "drift" },
    { "media_path": "ai/foreground-spray.png", "role": "foreground", "x": 0, "y": 62, "width": 100, "height": 38, "opacity": 0.7, "z_index": 4, "movement": "rise" },
    { "media_path": "ai/storm-haze.png", "role": "atmosphere", "x": 0, "y": 0, "width": 100, "height": 100, "opacity": 0.35, "z_index": 5, "movement": "sway" }
  ]
}
```
Untuk `visual.composition="layered"` (default), engine menyusun prompt aset tambahan berdasarkan konteks scene: misalnya kilat/hujan untuk banjir, bahtera dan spray untuk adegan kapal, siluet berjubah tampak belakang untuk adegan panggilan, figur kecil dan kabut untuk gunung, gelombang untuk klimaks, serta cahaya fajar untuk penutup. Aset disimpan dengan cache berbasis hash prompt, lalu Remotion mengomposisikannya memakai blend mode dan gerakan independen. `composition="single"` menonaktifkan pembuatan layer tambahan. `MAX_LAYERED_AI_ASSETS` membatasi jumlah aset baru per render (default 24); aset yang sudah tersimpan di cache tidak dihitung ulang. Generator tidak membuat video AI dan tidak memanggil Kling/Runway/HeyGen.

Registrasi dan review aset:

```bash
video-engine catalog-register asset-001 ./footage.mp4 video CC-BY-4.0 --source-url https://example.org/asset
video-engine catalog-approve asset-001 --reviewer-note "Lisensi dan atribusi diperiksa"
```

Aset berlisensi `UNVERIFIED`, belum direview, hilang, atau berubah setelah checksum dicatat tidak dapat digunakan.

## Standar produksi cerita

- Setiap cerita produksi wajib memiliki minimal 10 adegan; adegan dan kepadatan visual mengikuti isi serta durasi narasi, bukan template durasi tetap.
- Remotion menjadi mesin animasi dan komposisi utama. Visual harus sinematik, berlapis, dan bergerak; bentuk-bentuk geometris sederhana tidak boleh menjadi pengganti visual cerita.
- Wajah nabi tidak boleh ditampilkan. Watermark Facebook **Bedah Ilmu** wajib ada.
- Judul dan referensi ayat Al-Qur'an hanya tampil pada pembuka, masing-masing satu kali; label insignia dan nomor adegan tidak ditampilkan.
- Edge TTS menyediakan audio dan metadata batas kata. Kata yang sedang diucapkan disorot berdasarkan timestamp WordBoundary; spektrum frekuensi dihitung dari audio narasi asli dan bergerak mengikuti suara.
- Perpindahan adegan memakai cross-dissolve 36 frame; visual dinaikkan dan area subtitle ikut dinaikkan agar tidak menutupi aksi utama.
- Penambahan fitur wajib mempertahankan fitur yang sudah lulus pengujian.

## Audio

Edge TTS menghasilkan WAV dan metadata WordBoundary. Metadata batas kata dipakai untuk menyelaraskan highlight kata yang sedang diucapkan dengan audio. Musik opsional menggunakan `audio.music_path` relatif terhadap `public/` dan dicampur lebih rendah dari narasi. QC menolak stream audio hilang, terlalu pendek, atau hampir senyap.

Subtitle SRT dan highlight di video memakai timestamp WordBoundary dari Edge TTS. Setiap kata disorot mengikuti waktu ucap yang dikirim oleh TTS.

## Provider berbayar

Kling, Runway, dan HeyGen tidak pernah dipanggil otomatis oleh render. Perintah `video-engine generate-video` dan `video-engine generate-presenter` menyimpan output default ke `public/ai/`, sehingga hasilnya dapat direferensikan sebagai `visual.media_path` pada scene. Runway image-to-video membutuhkan URL gambar yang dapat diakses publik. Penggunaan lewat CLI membutuhkan `ENABLE_PAID_GENERATION=true`, flag provider terkait, API key, dan `PAID_GENERATION_MAX_USD` lebih dari nol. Nilai tersebut adalah gerbang persetujuan operator, **bukan hard cap billing otomatis**. Periksa kuota dan biaya langsung pada dashboard provider. Jangan aktifkan sampai penggunaan dan biaya disetujui.

## Penyimpanan dan status

- SQLite mencatat status stage/job dan katalog aset.
- Filesystem lokal tersedia untuk development.
- Adapter S3-compatible tersedia melalui `.[cloud]`; bucket/credential harus disediakan operator.
- Git hanya menyimpan source, konfigurasi nonrahasia, dan dokumentasi. Media, cache, dan hasil render tidak boleh masuk Git.

## Validasi lokal

```bash
python -m pytest -q
python -m ruff check --select E4,E7,E9,F engine tests
npm run typecheck
```

Smoke render lokal dapat memakai tone sintetis:

```bash
video-engine render examples/sample-project.json --storage /tmp/video-engine-storage --test-tone-audio
```

Jangan gunakan opsi tone sintetis untuk produksi. Benchmark durasi render dilakukan pada runner cloud yang sebenarnya. QC otomatis tidak menggantikan pemeriksaan visual dan editorial manusia.