from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path


def probe_video(path: Path) -> dict:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe not found; install FFmpeg")
    result = subprocess.run(
        [ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    )
    return json.loads(result.stdout)


def _audio_levels(path: Path) -> dict:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found; install FFmpeg")
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(path), "-vn", "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    )
    output = result.stderr
    mean = re.search(r"mean_volume:\s*(-?inf|-?\d+(?:\.\d+)?)\s*dB", output)
    peak = re.search(r"max_volume:\s*(-?inf|-?\d+(?:\.\d+)?)\s*dB", output)
    return {
        "mean_volume_db": float(mean.group(1)) if mean and mean.group(1) != "-inf" else None,
        "max_volume_db": float(peak.group(1)) if peak and peak.group(1) != "-inf" else None,
        "analysis_returncode": result.returncode,
    }


def run_qc(
    path: Path, width: int, height: int, fps: int, expected_seconds: float,
    *, audio_required: bool = True, min_audio_mean_db: float = -45.0,
) -> dict:
    report = {"file": str(path), "checks": {}, "passed": False, "audio": {}}
    if not path.is_file() or path.stat().st_size == 0:
        report["checks"]["file_exists"] = False
        return report
    report["checks"]["file_exists"] = True
    metadata = probe_video(path)
    video = next((s for s in metadata.get("streams", []) if s.get("codec_type") == "video"), None)
    audio = next((s for s in metadata.get("streams", []) if s.get("codec_type") == "audio"), None)
    report["checks"]["video_stream"] = video is not None
    report["checks"]["audio_stream"] = audio is not None if audio_required else True
    if video:
        report["checks"]["resolution"] = video.get("width") == width and video.get("height") == height
        rate = video.get("avg_frame_rate", "0/1").split("/")
        actual = float(rate[0]) / float(rate[1]) if len(rate) == 2 and float(rate[1]) else 0
        report["checks"]["fps"] = abs(actual - fps) < 0.05
        report["checks"]["h264"] = video.get("codec_name") == "h264"
    duration = float(metadata.get("format", {}).get("duration", 0))
    report["duration_seconds"] = duration
    report["checks"]["duration"] = abs(duration - expected_seconds) <= max(1.0, expected_seconds * .03)
    if audio:
        report["checks"]["aac"] = audio.get("codec_name") == "aac"
        report["audio"]["sample_rate"] = int(audio.get("sample_rate", 0) or 0)
        report["audio"]["channels"] = int(audio.get("channels", 0) or 0)
        report["checks"]["audio_sample_rate_48khz"] = report["audio"]["sample_rate"] == 48000
        report["checks"]["audio_stereo"] = report["audio"]["channels"] == 2
        audio_duration = float(audio.get("duration") or duration)
        report["audio"]["duration_seconds"] = audio_duration
        report["checks"]["audio_duration"] = audio_duration >= expected_seconds * .90
        levels = _audio_levels(path)
        report["audio"].update(levels)
        mean = levels["mean_volume_db"]
        report["checks"]["audio_not_silent"] = mean is not None and mean >= min_audio_mean_db
    else:
        report["checks"]["aac"] = not audio_required
        report["checks"]["audio_duration"] = not audio_required
        report["checks"]["audio_not_silent"] = not audio_required
    report["passed"] = bool(report["checks"]) and all(report["checks"].values())
    return report