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
    """Create SRT captions from Edge TTS audio-timed word cues when available."""
    rows: list[str] = []
    cursor = 0.0
    cue_number = 1
    for scene_index, scene in enumerate(project.scenes):
        duration = scene.duration_frames / project.output.fps
        if scene.narration_cues:
            cues = []
            word_cues = scene.narration_cues
            for index in range(0, len(word_cues), 5):
                group = word_cues[index:index + 5]
                chunk = " ".join(cue.highlight or cue.text for cue in group)
                cues.append((
                    cursor + group[0].start_frame / project.output.fps,
                    cursor + group[-1].end_frame / project.output.fps,
                    chunk,
                ))
        else:
            words = scene.narration.strip().split()
            chunks = [" ".join(words[index:index + 5]) for index in range(0, len(words), 5)]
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
        overlap = 36 / project.output.fps if scene_index < len(project.scenes) - 1 and scene.transition_out == "fade" else 0
        cursor += duration - overlap
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(rows), encoding="utf-8")
    return destination
