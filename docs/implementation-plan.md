# Status Implementasi MVP

## Target sistem

Satu pengguna menjalankan produksi video vertikal 45 detik melalui cloud workflow. Tidak ada auto-publish. Human approval tetap wajib untuk klaim riset, naskah, dan video final.

## Komponen yang tersedia pada source saat ini

- Idea generation, research draft, dan script generation melalui Gemini text API.
- Research packet dengan status verifikasi klaim dan approval gate naskah.
- Storyboard compiler dengan alokasi frame deterministik.
- Visual routing Cloudflare Workers AI → AI Horde, fallback procedural, dan katalog aset berlisensi.
- Gemini 3.8 Flash TTS melalui REST Interactions API.
- Musik global dan SFX per scene.
- Remotion scene composition, camera movement, text overlays, caption scene-level, dan transisi.
- FFmpeg normalization serta QC yang menolak audio hilang/senyap.
- SQLite stage state, checksum cache, dan retry stage gagal.
- Filesystem dan S3-compatible storage adapter.
- GitHub Actions workflow manual untuk render cloud, QC, artifact, dan optional S3 persistence.

## Gerbang penerimaan

1. Unit test Python lulus.
2. TypeScript typecheck lulus.
3. CI smoke render menghasilkan video H.264/AAC dengan tone sintetis dan lolos QC audio.
4. Workflow produksi dengan Gemini key menghasilkan narasi asli, visual sesuai storyboard, dan video yang lolos QC.
5. Provider AI live diverifikasi menggunakan akun pengguna hanya setelah izin eksplisit untuk pemanggilan API.
6. Hasil akhir diperiksa manusia sebelum publikasi.

## Batas yang belum dapat dinyatakan selesai

- API provider live belum diuji dengan secret milik pengguna.
- Typecheck dan full Remotion smoke render perlu dijalankan pada CI setelah source di-push; environment kerja ini tidak berhasil mengunduh dependency npm.
- S3/R2 belum aktif sampai bucket dan credential disediakan.
- Subtitle masih scene-level, bukan word-level.
- Performa dan biaya aktual perlu diukur di runner cloud dan akun provider pengguna.

Dashboard/API multi-user dan auto-publishing tetap di luar lingkup MVP.