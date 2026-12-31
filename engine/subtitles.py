from __future__ import annotations
from pathlib import Path
from .models import Project

def _timestamp(seconds: float) -> str:
    ms = round(seconds * 1000)
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    secs, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{ms:03}"

def create_scene_subtitles(project: Project, destination: Path) -> Path:
    """Create a reviewable scene-level SRT draft; precise word timing needs forced alignment."""
    rows = []
    cursor = 0.0
    for index, scene in enumerate(project.scenes, start=1):
        end = cursor + scene.duration_frames / project.output.fps
        text = scene.narration.strip()
        if text:
            rows.extend([str(index), f"{_timestamp(cursor)} --> {_timestamp(end)}", text, ""])
        cursor = end
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(rows), encoding="utf-8")
    return destination
