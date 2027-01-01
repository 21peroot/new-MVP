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
    """Create chunked SRT captions aligned to the renderer's seven-word scene captions.

    Timing is scene-progress based, not forced word alignment. The output therefore
    matches the visible caption changes while remaining an approximation of speech timing.
    """
    rows: list[str] = []
    cursor = 0.0
    cue_number = 1
    for scene_index, scene in enumerate(project.scenes):
        duration = scene.duration_frames / project.output.fps
        if scene.narration_cues:
            cues = [
                (cursor + cue.start_frame / project.output.fps,
                 cursor + cue.end_frame / project.output.fps, cue.text)
                for cue in scene.narration_cues
            ]
        else:
            words = scene.narration.strip().split()
            chunks = [" ".join(words[index:index + 7]) for index in range(0, len(words), 7)]
            chunk_duration = duration / len(chunks) if chunks else 0
            cues = [
                (cursor + index * chunk_duration,
                 cursor + (index + 1) * chunk_duration, chunk)
                for index, chunk in enumerate(chunks)
            ]
        for start, end, chunk in cues:
            rows.extend([
                str(cue_number),
                f"{_timestamp(start)} --> {_timestamp(end)}",
                chunk,
                "",
            ])
            cue_number += 1
        overlap = 24 / project.output.fps if scene_index < len(project.scenes) - 1 and scene.transition_out == "fade" else 0
        cursor += duration - overlap
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(rows), encoding="utf-8")
    return destination
