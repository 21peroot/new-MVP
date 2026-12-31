from __future__ import annotations
from datetime import datetime
from typing import Literal
from urllib.parse import urlparse
from pydantic import BaseModel, Field, HttpUrl, model_validator

class ResearchSource(BaseModel):
    title: str
    publisher: str
    url: HttpUrl
    accessed_at: datetime
    support_note: str = Field(min_length=8)

class Claim(BaseModel):
    claim_id: str
    text: str = Field(min_length=8)
    sources: list[ResearchSource] = Field(min_length=1)
    verification_status: Literal["needs_review", "verified", "rejected"] = "needs_review"
    reviewer_note: str = ""

class ResearchPacket(BaseModel):
    schema_version: str = "1.0"
    topic: str
    claims: list[Claim] = Field(min_length=1)
    @model_validator(mode="after")
    def unique_claims(self):
        ids = [claim.claim_id for claim in self.claims]
        if len(ids) != len(set(ids)):
            raise ValueError("Research claim IDs must be unique")
        return self

def validate_publication_research(packet: ResearchPacket) -> None:
    unverified = [claim.claim_id for claim in packet.claims if claim.verification_status != "verified"]
    if unverified:
        raise ValueError("Research claims require human verification: " + ", ".join(unverified))
    for claim in packet.claims:
        for source in claim.sources:
            if urlparse(str(source.url)).scheme not in ("http", "https"):
                raise ValueError(f"Unsupported source URL for {claim.claim_id}")
