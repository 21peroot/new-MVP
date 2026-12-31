from __future__ import annotations
from pathlib import Path
from .models import Project
from .storage import ensure_project_dirs, write_json
from .subtitles import create_scene_subtitles

def prepare_project(project: Project, storage: Path) -> dict:
    """Prepare deterministic storyboard and subtitle artifacts for a reviewed project."""
    base = ensure_project_dirs(storage, project.project_id)
    storyboard = project.model_dump(mode="json")
    storyboard["total_frames"] = project.total_frames
    storyboard["duration_seconds"] = project.total_frames / project.output.fps
    storyboard_path = base / "storyboards" / "storyboard.v1.json"
    write_json(storyboard_path, storyboard)
    subtitle_path = create_scene_subtitles(project, base / "subtitles" / "draft.srt")
    return {"storyboard": str(storyboard_path), "subtitles": str(subtitle_path)}
