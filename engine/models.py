from __future__ import annotations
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

class VisualSpec(BaseModel):
    mode: Literal["ai", "asset", "procedural"] = "procedural"
    brief: str
    prompt: str | None = None
    asset_ids: list[str] = Field(default_factory=list)
    media_path: str | None = None

class CameraSpec(BaseModel):
    movement: Literal["static", "slow_push_in", "slow_pull_out", "slow_pan"] = "static"

class Scene(BaseModel):
    scene_id: str
    duration_frames: int = Field(gt=0)
    narration: str = ""
    visual: VisualSpec
    camera: CameraSpec = Field(default_factory=CameraSpec)
    on_screen_text: list[str] = Field(default_factory=list)
    transition_out: Literal["cut", "fade"] = "cut"
    audio_cues: list[dict] = Field(default_factory=list)

class AudioSpec(BaseModel):
    narration_path: str | None = None
    music_path: str | None = None
    voice: str = "id-ID-ArdiNeural"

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
        if not self.scenes:
            raise ValueError("Project must contain at least one scene")
        ids = [scene.scene_id for scene in self.scenes]
        if len(ids) != len(set(ids)):
            raise ValueError("Scene IDs must be unique")
        if self.approval.script != "approved":
            raise ValueError("Script must be approved before production")
        return self
    @property
    def total_frames(self) -> int:
        return sum(scene.duration_frames for scene in self.scenes)
