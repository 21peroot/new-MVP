# Cloud Video Production Engine

Mesin produksi video pendek cloud untuk satu pengguna. Pipeline menghubungkan ide, research draft, script approval, storyboard, visual hybrid, Gemini TTS, timeline Remotion, FFmpeg, QC, dan ekspor. Tidak ada auto-publish.

## Target output

- Vertikal 9:16, 1080 × 1920, 30 FPS, preset 45 detik.
- MP4 H.264 + AAC, narasi Indonesia wajib, musik/SFX opsional.
- Subtitle SRT berbasis kelompok tujuh kata yang selaras dengan pergantian caption di video; timing masih estimasi per scene.
- Human approval untuk klaim riset, naskah, dan video final.

## Stack dan prasyarat

- Python 3.11+, Pydantic, Typer, SQLite.
- Node.js 20+, Remotion 4, React, TypeScript.
- FFmpeg + ffprobe.
- Google AI Studio Gemini API untuk text generation dan Gemini 3.8 Flash TTS.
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

- `GEMINI_API_KEY`
- Opsional: `GEMINI_TTS_MODEL` (default `gemini-3.8-flash-tts`), `GEMINI_TEXT_MODEL` (default `gemini-3.8-flash`), `GEMINI_TTS_STYLE`.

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
6. `video-engine compile-storyboard script.json --project-id video-001 --output video-001.json` membuat scene plan 45 detik.
7. Scene dengan `visual.mode=ai` otomatis mencoba Cloudflare lalu AI Horde saat render; jika keduanya gagal, scene turun ke motion graphics prosedural. Scene `asset` harus menunjuk `asset_id` yang sudah disetujui di katalog lisensi.
8. `video-engine render video-001.json --storage storage` otomatis membuat narasi Gemini jika `audio.narration_path` belum diisi. Jika API key/audio tidak tersedia, render gagal—tidak membuat video produksi senyap.
9. Engine merender dengan Remotion, menormalkan mix audio dengan FFmpeg, membuat SRT, lalu menjalankan QC video dan audio.
10. Review MP4 dan laporan QC secara manual sebelum dianggap final atau dipublikasikan.

## Render cloud melalui GitHub Actions

Jalankan workflow **Cloud Render** secara manual dari tab Actions dan pilih file project JSON. Workflow otomatis membuat TTS Gemini, visual AI untuk scene yang memerlukannya, merender, dan memeriksa audio/video. `GEMINI_API_KEY` wajib untuk proyek produksi yang belum memiliki narration file. Output tersedia sebagai artifact selama 7 hari. Jika S3-compatible secrets sudah disiapkan, output MP4, QC, dan SRT juga diunggah ke bucket.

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
Untuk `visual.composition="layered"` (default), engine membangun layer dari intent scene terstruktur: subjek, lingkungan, aksi, mood, waktu, cuaca, elemen pendukung, dan batasan visual. Jumlah layer dapat berubah sesuai kebutuhan scene; tidak ada daftar genre atau urutan enam adegan yang wajib. Remotion menerapkan gerak tiap layer dan kamera. Efek atmosfer juga membaca brief/mood/cuaca scene: hujan dan kilat tidak ditambahkan ke scene yang tidak membutuhkan badai. Untuk kisah Nabi Nuh, prompt aset menjaga penggambaran Nabi hanya dari belakang atau siluet anonim dan tidak menampilkan wajah, termasuk bayangan/refleksi. Aset disimpan dengan cache berbasis hash prompt dan ukuran raster. Gambar sumber dibuat vertikal 9:16 pada 576 × 1024 piksel secara default; `IMAGE_GENERATION_WIDTH` dan `IMAGE_GENERATION_HEIGHT` dapat diubah selama tetap kelipatan 64 dan rasio 9:16. `composition="single"` menonaktifkan pembuatan layer tambahan. `CLOUDFLARE_ENABLE_BACKGROUND_REMOVAL=true` mengaktifkan Bria RMBG 3.0 untuk membuat cutout transparan pada subjek dan elemen pendukung; fitur ini nonaktif secara default karena tarif Cloudflare yang tercantum adalah USD 0,018 per cutout. Untuk enam scene dengan satu subjek dan dua elemen pendukung per scene, estimasi layanan cutout sekitar USD 0,324; cache menghindari pemrosesan ulang. Tanpa cutout, subjek memakai komposit screen dengan latar hitam sebagai fallback. `MAX_LAYERED_AI_ASSETS` membatasi jumlah aset baru per render (default 42); aset yang sudah tersimpan di cache tidak dihitung ulang. Generator tidak membuat video AI dan tidak memanggil Kling/Runway/HeyGen.

Registrasi dan review aset:

```bash
video-engine catalog-register asset-001 ./footage.mp4 video CC-BY-4.0 --source-url https://example.org/asset
video-engine catalog-approve asset-001 --reviewer-note "Lisensi dan atribusi diperiksa"
```

Aset berlisensi `UNVERIFIED`, belum direview, hilang, atau berubah setelah checksum dicatat tidak dapat digunakan.

## Audio

Gemini 3.8 Flash TTS memakai Gemini Developer API `generateContent` dengan `generationConfig.responseModalities=["AUDIO"]`, `speechConfig.voiceConfig.voice`, dan `contents[].parts[].speechMetadata.style` untuk arahan gaya. Teks narasi dikirim verbatim agar instruksi gaya tidak ikut dibacakan. Bahasa Indonesia dideteksi otomatis dari teks narasi; model dapat diubah melalui `GEMINI_TTS_MODEL`. Output WAV/PCM divalidasi sebelum dimasukkan ke timeline. Musik opsional menggunakan `audio.music_path` relatif terhadap `public/` dan dicampur lebih rendah dari narasi. QC menolak stream audio hilang, terlalu pendek, atau hampir senyap.

Subtitle SRT dan caption di video memakai kelompok tujuh kata dengan pembagian durasi merata di dalam scene, sehingga pergantian caption SRT konsisten dengan renderer. Ini belum merupakan forced alignment fonem/kata terhadap audio; review manusia tetap diperlukan untuk ketepatan timing, jeda, dan pemenggalan kalimat.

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