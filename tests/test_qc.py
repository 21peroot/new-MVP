from pathlib import Path
from engine import qc


def test_qc_rejects_missing_audio_stream(tmp_path: Path, monkeypatch):
    video = tmp_path / "video.mp4"
    video.write_bytes(b"video")
    monkeypatch.setattr(qc, "probe_video", lambda _: {
        "streams": [{"codec_type": "video", "codec_name": "h264", "width": 1080,
                    "height": 1920, "avg_frame_rate": "30/1"}],
        "format": {"duration": "45"},
    })
    report = qc.run_qc(video, 1080, 1920, 30, 45)
    assert report["passed"] is False
    assert report["checks"]["audio_stream"] is False


def test_qc_rejects_silent_audio(tmp_path: Path, monkeypatch):
    video = tmp_path / "video.mp4"
    video.write_bytes(b"video")
    monkeypatch.setattr(qc, "probe_video", lambda _: {
        "streams": [
            {"codec_type": "video", "codec_name": "h264", "width": 1080,
             "height": 1920, "avg_frame_rate": "30/1"},
            {"codec_type": "audio", "codec_name": "aac", "duration": "45"},
        ],
        "format": {"duration": "45"},
    })
    monkeypatch.setattr(qc, "_audio_levels", lambda _: {"mean_volume_db": -80.0, "max_volume_db": -70.0})
    report = qc.run_qc(video, 1080, 1920, 30, 45)
    assert report["passed"] is False
    assert report["checks"]["audio_not_silent"] is False


def test_qc_rejects_nonstandard_audio_sample_rate(tmp_path: Path, monkeypatch):
    video = tmp_path / "video.mp4"
    video.write_bytes(b"video")
    monkeypatch.setattr(qc, "probe_video", lambda _: {
        "streams": [
            {"codec_type": "video", "codec_name": "h264", "width": 1080,
             "height": 1920, "avg_frame_rate": "30/1"},
            {"codec_type": "audio", "codec_name": "aac", "duration": "45",
             "sample_rate": "96000", "channels": 2},
        ],
        "format": {"duration": "45"},
    })
    monkeypatch.setattr(qc, "_audio_levels", lambda _: {
        "mean_volume_db": -18.0, "max_volume_db": -3.0, "analysis_returncode": 0
    })
    report = qc.run_qc(video, 1080, 1920, 30, 45)
    assert report["checks"]["audio_sample_rate_48khz"] is False
    assert report["checks"]["audio_stereo"] is True
    assert report["passed"] is False
