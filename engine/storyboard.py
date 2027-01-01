from __future__ import annotations
from .models import Project, Scene
from .script import ScriptDraft

def compile_storyboard(script: ScriptDraft, project_id: str, fps: int = 30) -> Project:
    if script.approval_status != "approved":
        raise ValueError("Script must be approved before storyboard compilation")
    total_frames = script.target_duration_seconds * fps
    weights = [max(1, len(section.narration.split())) for section in script.sections]
    total_weight = sum(weights)
    durations = [max(1, round(total_frames * weight / total_weight)) for weight in weights]
    durations[-1] += total_frames - sum(durations)
    scenes = []
    for index, (section, frames) in enumerate(zip(script.sections, durations), start=1):
        scenes.append(Scene(
            scene_id=f"scene-{index:02d}",
            duration_frames=frames,
            narration=section.narration,
            visual={"mode": "ai", "brief": section.visual_direction or section.section, "prompt": section.visual_direction or section.section},
            camera={"movement": "slow_push_in" if index == 1 else "static"},
            on_screen_text=[section.section.upper()],
            transition_out="fade" if index == len(script.sections) else "cut"
        ))
    return Project(
        project_id=project_id,
        title=script.title,
        language=script.language,
        output={"width":1080,"height":1920,"fps":fps,"duration_target_seconds":script.target_duration_seconds},
        scenes=scenes,
        approval={"script":"approved","final":"pending"}
    )