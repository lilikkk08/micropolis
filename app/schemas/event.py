from datetime import date
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, Field

class ClaimRequest(BaseModel):
    policy_id: UUID
    event: Literal["drop", "liquid", "theft", "loss", "wear", "defect", "other"]
    date: date
    damage: int = Field(strict=True, ge=0, le=1_000_000_000)

class FeedbackRequest(BaseModel):
    event_id: UUID
    understood: bool
    score: int = Field(strict=True, ge=1, le=5)
    feedback: str = Field(default="", max_length=500)
