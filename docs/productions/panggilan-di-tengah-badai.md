# Produksi: Panggilan di Tengah Badai

**Sumber utama:** Al-Qur'an, Surah Hud ayat 40–44  
**ID proyek:** `panggilan-di-tengah-badai`  
**Durasi:** 45 detik · **Format:** 1080 × 1920 · 30 FPS · MP4 vertikal  
**Bahasa:** Indonesia  
**Status:** storyboard dan naskah awal disiapkan; video final belum dirender.

## Premis dan pesan

Kisah banjir pada masa Nabi Nuh AS, keberangkatan bahtera, panggilan kepada putranya, penolakan sang putra, gelombang yang memisahkan mereka, dan berlabuhnya bahtera di Gunung Judi. Pesan reflektif: ketaatan dan rahmat Allah, bukan kekuatan tempat berlindung, adalah inti keselamatan.

## Naskah narasi per adegan

1. **Banjir datang (6 detik)**  
   Air bah datang. Hujan turun dengan deras, sementara air memancar dari bumi. Peristiwa besar yang telah diperingatkan Nabi Nuh pun tiba.

2. **Bahtera berlayar (8 detik)**  
   Atas perintah Allah, Nabi Nuh dan orang-orang beriman naik ke bahtera. Dengan nama Allah, bahtera itu mulai berlayar.

3. **Panggilan (9 detik)**  
   Gelombang menjulang seperti gunung. Di tengah keadaan itu, Nabi Nuh memanggil putranya yang berada jauh dari bahtera, mengajaknya untuk ikut berlayar.

4. **Pilihan sang putra (8 detik)**  
   Namun putranya menolak. Ia memilih mencari perlindungan di gunung, karena mengira tempat yang tinggi akan menyelamatkannya dari air bah.

5. **Gelombang memisahkan (8 detik)**  
   Tetapi gelombang besar memisahkan mereka. Putra itu pun termasuk di antara mereka yang tenggelam. Tidak ada perlindungan dari ketetapan Allah, kecuali bagi yang dirahmati-Nya.

6. **Gunung Judi (6 detik)**  
   Kemudian Allah memerintahkan bumi menelan airnya dan langit berhenti mencurahkan hujan. Bahtera pun berlabuh di Gunung Judi. Kisah ini mengingatkan kita untuk taat dan berharap hanya kepada Allah.

## Pedoman visual wajib

- Nabi Nuh AS boleh divisualisasikan sebagai sosok berjubah, dari belakang atau siluet.
- Wajah Nabi Nuh AS tidak boleh terlihat dalam keadaan apa pun: tanpa frontal, close-up, pantulan, bayangan wajah, atau detail fitur wajah.
- Jaga konsistensi jubah dan siluet antarscene. Gunakan komposisi jarak jauh dan back view.
- Putranya juga ditampilkan tanpa detail wajah.
- Jangan menampilkan dialog tertulis seolah-olah kutipan harfiah yang tidak ada di naskah ayat.
- Jangan menambahkan nama untuk putra Nabi Nuh; Surah Hud 40–44 tidak menyebut namanya.
- Hindari visual yang mengeksploitasi penderitaan atau menampilkan adegan tenggelam secara grafis.
- Tidak ada simbol modern, teks buatan AI, atau watermark pada visual.

## Audio

- Narator Indonesia, suara laki-laki dewasa, tenang, berwibawa, emosional tetapi tidak melodramatis.
- Sintesis suara melalui Gemini TTS; audio sintetis berbentuk beep hanya boleh dipakai pada smoke test, tidak untuk hasil produksi.
- Musik latar instrumental sinematik yang lembut dan tidak menutupi artikulasi narator.
- Efek suara atmosfer: hujan, angin, gemuruh, dan ombak; level harus berada di bawah narasi.
- QC harus memastikan file audio berisi ucapan yang dapat didengar, bukan sekadar mendeteksi keberadaan stream audio.

## Catatan akurasi

Naskah ini adalah parafrasa penceritaan, bukan terjemahan harfiah. Urutan peristiwa harus diperiksa terhadap Surah Hud 40–44 sebelum ekspor final. Ayat 40 menyebut perintah menaikkan pasangan dan keluarga (kecuali yang telah ditetapkan terdahulu) serta orang beriman; ayat 41 memuat seruan berlayar dengan nama Allah; ayat 42–43 memuat percakapan Nabi Nuh dan putranya serta gelombang yang memisahkan; ayat 44 memuat surutnya air dan bahtera berlabuh di Judi. Hindari menambahkan detail sebagai fakta wahyu.

## Produksi dan persetujuan

- Project JSON: `examples/panggilan-di-tengah-badai.json`
- Semua scene menggunakan jalur visual AI free-first engine; fallback prosedural tersedia jika provider gagal.
- Narasi Gemini TTS dibuat saat render produksi, tidak saat CI smoke test.
- Penggunaan API image/TTS memakai kuota provider yang dikonfigurasi. Provider video berbayar (Kling, Runway, HeyGen) tidak dipanggil.
- Status persetujuan naskah pada project JSON adalah approved untuk membuka pipeline; persetujuan video final tetap pending dan memerlukan tinjauan manusia.
- Setelah render: periksa visual tiap adegan, kejelasan ucapan, sinkronisasi subtitle, musik/SFX, durasi, rasio, frame rate, dan hasil QC.
