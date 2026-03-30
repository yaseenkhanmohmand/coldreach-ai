from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID

from pydantic import BaseModel, Field


class CampaignCreate(BaseModel):
    name: str = Field(..., max_length=255)
    sender_account_type: str = Field(default="gmail", description="gmail or outlook")
    schedule_settings: Optional[Dict[str, Any]] = None


class CampaignUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=255)
    sender_account_type: Optional[str] = None
    schedule_settings: Optional[Dict[str, Any]] = None


class CampaignResponse(BaseModel):
    id: UUID
    user_id: UUID
    name: str
    status: str
    sender_account_type: str
    schedule_settings: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CampaignListResponse(BaseModel):
    items: List[CampaignResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
