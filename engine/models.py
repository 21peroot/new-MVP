from __future__ import annotations
import re
from typing import Literal
from pydantic import BaseModel, Field, model_validator

class OutputSpec(BaseModel):
    width: int = 1080
    height: int = 1920
    fps: int = 30
    duration_target_seconds: int = 45
    @model_validator(mode="after")
    def validate_output(self):
        if self.width <= 0 or self.height <= 0 or self.fps <= 0:
            raise ValueError("Output dimensions and FPS must be positive")
        if self.width / self.height != 9 / 16:
            raise ValueError("MVP output must use a 9:16 aspect ratio")
        return self

class VisualLayerSpec(BaseModel):
    media_path: str
    role: str = "foreground"
    x: float = Field(default=0, ge=-100, le=100)
    y: float = Field(default=0, ge=-100, le=100)
    width: float = Field(default=100, gt=0, le=300)
    height: float = Field(default=100, gt=0, le=300)
    opacity: float = Field(default=1, ge=0, le=1)
    z_index: int = Field(default=1, ge=0, le=100)
    movement: Literal["static", "drift", "rise", "sway", "slow_push_in", "cloud_drift", "lightning"] = "static"
    blend_mode: Literal["normal", "screen", "multiply", "overlay", "lighten"] = "screen"

class VisualSpec(BaseModel):
    mode: Literal["ai", "asset", "procedural"] = "procedural"
    brief: str
    prompt: str | None = None
    asset_ids: list[str] = Field(default_factory=list)
    media_path: str | None = None

    layers: list[VisualLayerSpec] = Field(default_factory=list)
    composition: Literal["single", "layered"] = "layered"
    subject: str | None = None
    environment: str | None = None
    action: str | None = None
    mood: str | None = None
    time_of_day: str | None = None
    weather: str | None = None
    supporting_elements: list[str] = Field(default_factory=list)
    visual_constraints: list[str] = Field(default_factory=list)

class CameraSpec(BaseModel):
    movement: Literal["static", "slow_push_in", "slow_pull_out", "slow_pan"] = "static"

class AudioCue(BaseModel):
    media_path: str
    start_frame: int = Field(default=0, ge=0)
    duration_frames: int | None = Field(default=None, gt=0)
    volume: float = Field(default=0.8, ge=0.0, le=1.0)

class NarrationCue(BaseModel):
    start_frame: int = Field(ge=0)
    end_frame: int = Field(gt=0)
    text: str

class Scene(BaseModel):
    scene_id: str
    duration_frames: int = Field(gt=0)
    narration: str = ""
    narration_cues: list[NarrationCue] = Field(default_factory=list)
    visual: VisualSpec
    camera: CameraSpec = Field(default_factory=CameraSpec)
    on_screen_text: list[str] = Field(default_factory=list)
    transition_out: Literal["cut", "fade"] = "cut"
    audio_cues: list[AudioCue] = Field(default_factory=list)

class AudioSpec(BaseModel):
    narration_path: str | None = None
    music_path: str | None = None
    voice: str = "Kore"

class ApprovalSpec(BaseModel):
    script: Literal["pending", "approved", "rejected"] = "pending"
    final: Literal["pending", "approved", "rejected"] = "pending"

class Project(BaseModel):
    schema_version: str = "1.0"
    project_id: str
    title: str
    language: str = "id-ID"
    output: OutputSpec = Field(default_factory=OutputSpec)
    scenes: list[Scene]
    audio: AudioSpec = Field(default_factory=AudioSpec)
    approval: ApprovalSpec = Field(default_factory=ApprovalSpec)
    @model_validator(mode="after")
    def validate_project(self):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", self.project_id) or self.project_id in {".", ".."}:
            raise ValueError("project_id must be a safe filesystem identifier")
        if not self.scenes:
            raise ValueError("Project must contain at least one scene")
        ids = [scene.scene_id for scene in self.scenes]
        if any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", value) or value in {".", ".."} for value in ids):
            raise ValueError("scene_id values must be safe identifiers")
        if len(ids) != len(set(ids)):
            raise ValueError("Scene IDs must be unique")
        if self.approval.script != "approved":
            raise ValueError("Script must be approved before production")
        return self
    def fit_timeline_to_audio(self, audio_seconds: float) -> None:
        """Resize scene frames to the narration duration without changing audio speed."""
        if audio_seconds <= 0:
            raise ValueError("Narration duration must be positive")
        target_frames = max(1, round(audio_seconds * self.output.fps))
        overlaps = sum(1 for scene in self.scenes[:-1] if scene.transition_out == "fade")
        target_scene_frames = target_frames + overlaps * 24
        original_total = sum(scene.duration_frames for scene in self.scenes)
        exact = [scene.duration_frames * target_scene_frames / original_total for scene in self.scenes]
        allocated = [max(1, int(value)) for value in exact]
        difference = target_scene_frames - sum(allocated)
        if difference > 0:
            order = sorted(range(len(exact)), key=lambda index: exact[index] - int(exact[index]), reverse=True)
            for index in range(difference):
                allocated[order[index % len(order)]] += 1
        elif difference < 0:
            order = sorted(range(len(exact)), key=lambda index: exact[index] - int(exact[index]))
            remaining = -difference
            while remaining:
                changed = False
                for index in order:
                    if allocated[index] > 1:
                        allocated[index] -= 1
                        remaining -= 1
                        changed = True
                        if remaining == 0:
                            break
                if not changed:
                    raise ValueError("Narration is too short to fit the minimum scene durations")
        for scene, frames in zip(self.scenes, allocated):
            scene.duration_frames = frames

    @property
    def total_frames(self) -> int:
        return sum(scene.duration_frames for scene in self.scenes)

    @property
    def timeline_frames(self) -> int:
        """Effective timeline length after 24-frame overlaps on fade transitions."""
        overlaps = sum(1 for scene in self.scenes[:-1] if scene.transition_out == "fade")
        return self.total_frames - overlaps * 24