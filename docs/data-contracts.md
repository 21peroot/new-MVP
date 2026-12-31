# Kontrak Data MVP

Semua dokumen JSON memakai UTF-8. Setiap objek utama memiliki `schema_version`. ID stabil dan timestamp ISO 8601 UTC digunakan untuk pelacakan.

## 1. Project brief

```json
{
  "schema_version": "1.0",
  "project_id": "proj_example",
  "title": "Judul topik",
  "language": "id-ID",
  "target_platforms": ["tiktok", "instagram_reels", "youtube_shorts"],
  "output": {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "duration_target_seconds": 45,
    "video_codec": "h264",
    "audio_codec": "aac"
  },
  "status": "DRAFT"
}
```

## 2. Research claim

```json
{
  "schema_version": "1.0",
  "claim_id": "claim_001",
  "text": "Pernyataan faktual yang akan digunakan",
  "sources": [
    {
      "url": "https://example.org/source",
      "title": "Judul sumber",
      "publisher": "Penerbit",
      "accessed_at": "2027-01-01T00:00:00Z",
      "support_note": "Bagian yang mendukung klaim"
    }
  ],
  "verification_status": "NEEDS_REVIEW"
}
```

URL contoh di atas adalah placeholder, bukan sumber riset nyata.

## 3. Storyboard scene

```json
{
  "schema_version": "1.0",
  "project_id": "proj_example",
  "storyboard_version": 1,
  "scenes": [
    {
      "scene_id": "scene_001",
      "order": 1,
      "duration_frames": 150,
      "narration": "Kalimat narasi scene ini.",
      "visual": {
        "mode": "ai",
        "brief": "Deskripsi visual yang harus dibuat",
        "prompt": "Prompt visual bila diperlukan",
        "asset_ids": []
      },
      "camera": {"movement": "slow_push_in"},
      "on_screen_text": [],
      "transition_out": "cut",
      "audio_cues": []
    }
  ]
}
```

Jumlah `duration_frames` seluruh scene harus sama dengan durasi timeline yang ditetapkan. Untuk 45 detik pada 30 FPS, targetnya 1.350 frame.

## 4. Asset record

```json
{
  "schema_version": "1.0",
  "asset_id": "asset_example",
  "kind": "video",
  "source_url": "https://example.org/asset",
  "creator": "Nama pembuat jika diketahui",
  "license": "UNVERIFIED",
  "usage_notes": "Jangan gunakan sebelum lisensi diverifikasi",
  "checksum_sha256": null,
  "storage_uri": null,
  "review_status": "NEEDS_REVIEW"
}
```

Aset dengan lisensi `UNVERIFIED` tidak boleh dipakai dalam output publikasi.

## 5. Job state

```json
{
  "schema_version": "1.0",
  "job_id": "job_example",
  "project_id": "proj_example",
  "status": "RUNNING",
  "stages": [
    {
      "name": "storyboard",
      "status": "COMPLETED",
      "input_checksum": "sha256:...",
      "output_uri": "storage://projects/proj_example/storyboards/v1.json",
      "started_at": "2027-01-01T00:00:00Z",
      "completed_at": "2027-01-01T00:01:00Z",
      "error": null
    }
  ]
}
```

## 6. Status yang diperbolehkan

Project/job/stage dapat menggunakan: `PENDING`, `RUNNING`, `COMPLETED`, `FAILED`, `NEEDS_REVIEW`, `APPROVED`, `SKIPPED`.

Validasi status dan transisi dilakukan di orchestrator. Jangan menerima status arbitrer dari input eksternal.
