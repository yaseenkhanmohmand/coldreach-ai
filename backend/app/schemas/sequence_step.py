from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class SequenceStepCreate(BaseModel):
    step_number: int = Field(..., ge=1)
    delay_days: int = Field(default=0, ge=0)
    subject_template_a: str = Field(..., max_length=500)
    body_template_a: str
    subject_template_b: Optional[str] = Field(None, max_length=500)
    body_template_b: Optional[str] = None


class SequenceStepUpdate(BaseModel):
    step_number: Optional[int] = Field(None, ge=1)
    delay_days: Optional[int] = Field(None, ge=0)
    subject_template_a: Optional[str] = Field(None, max_length=500)
    body_template_a: Optional[str] = None
    subject_template_b: Optional[str] = Field(None, max_length=500)
    body_template_b: Optional[str] = None


class SequenceStepResponse(BaseModel):
    id: UUID
    campaign_id: UUID
    step_number: int
    delay_days: int
    subject_template_a: str
    body_template_a: str
    subject_template_b: Optional[str] = None
    body_template_b: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}
