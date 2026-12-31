from __future__ import annotations
from pydantic import BaseModel, Field

class TopicIdea(BaseModel):
    title: str
    pillar: str
    hook: str
    angle: str
    researchability: str
    why_it_may_interest_viewers: str

class IdeaBatch(BaseModel):
    schema_version: str = "1.0"
    target_audience: str = "Indonesia"
    ideas: list[TopicIdea] = Field(min_length=1)
