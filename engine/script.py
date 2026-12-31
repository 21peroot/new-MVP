from __future__ import annotations
from typing import Protocol, Literal
from pydantic import BaseModel, Field
from .research import ResearchPacket, validate_publication_research

class ScriptSection(BaseModel):
    section: Literal["hook", "body", "closing"]
    narration: str = Field(min_length=1)
    claim_ids: list[str] = Field(default_factory=list)
    visual_direction: str = ""

class ScriptDraft(BaseModel):
    schema_version: str = "1.0"
    title: str
    language: str = "id-ID"
    target_duration_seconds: int = 45
    sections: list[ScriptSection] = Field(min_length=3)
    approval_status: Literal["pending", "approved", "rejected"] = "pending"
    @property
    def narration(self) -> str:
        return " ".join(section.narration.strip() for section in self.sections)

class ScriptProvider(Protocol):
    def generate(self, research: ResearchPacket, target_duration_seconds: int) -> ScriptDraft: ...

def validate_script_sources(script: ScriptDraft, research: ResearchPacket) -> None:
    validate_publication_research(research)
    known = {claim.claim_id for claim in research.claims}
    referenced = {claim_id for section in script.sections for claim_id in section.claim_ids}
    missing = referenced - known
    if missing:
        raise ValueError("Script references unknown research claims: " + ", ".join(sorted(missing)))
    if not {"hook", "body", "closing"}.issubset({section.section for section in script.sections}):
        raise ValueError("Script must contain hook, body, and closing sections")
