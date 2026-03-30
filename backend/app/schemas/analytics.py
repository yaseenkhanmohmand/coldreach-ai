from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID

from pydantic import BaseModel


class CampaignStats(BaseModel):
    campaign_id: UUID
    campaign_name: str
    total_sent: int = 0
    total_opened: int = 0
    total_clicked: int = 0
    total_replied: int = 0
    total_bounced: int = 0
    open_rate: float = 0.0
    click_rate: float = 0.0
    reply_rate: float = 0.0
    bounce_rate: float = 0.0


class VariantStats(BaseModel):
    variant: str
    sent: int = 0
    opened: int = 0
    clicked: int = 0
    replied: int = 0
    bounced: int = 0
    open_rate: float = 0.0
    click_rate: float = 0.0
    reply_rate: float = 0.0


class StepStats(BaseModel):
    step_id: UUID
    step_number: int
    delay_days: int
    variant_a: VariantStats
    variant_b: Optional[VariantStats] = None


class TimelineEvent(BaseModel):
    event_id: UUID
    event_type: str
    variant: str
    campaign_name: str
    step_number: int
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime


class LeadTimeline(BaseModel):
    lead_id: UUID
    lead_email: str
    events: List[TimelineEvent]


class DashboardStats(BaseModel):
    total_leads: int = 0
    total_campaigns: int = 0
    active_campaigns: int = 0
    total_emails_sent: int = 0
    overall_open_rate: float = 0.0
    overall_click_rate: float = 0.0
    overall_reply_rate: float = 0.0
    overall_bounce_rate: float = 0.0
    recent_campaigns: List[CampaignStats] = []
