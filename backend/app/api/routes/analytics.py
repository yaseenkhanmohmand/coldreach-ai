import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.campaign import Campaign
from app.models.user import User
from app.schemas.analytics import (
    CampaignStats,
    StepStats,
    LeadTimeline,
    DashboardStats,
)
from app.services.analytics_service import analytics_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get aggregate dashboard statistics for the current user."""
    return analytics_service.get_dashboard_stats(db, current_user.id)


@router.get("/campaigns/{campaign_id}", response_model=CampaignStats)
def get_campaign_stats(
    campaign_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get aggregate statistics for a specific campaign."""
    campaign = (
        db.query(Campaign)
        .filter(Campaign.id == campaign_id, Campaign.user_id == current_user.id)
        .first()
    )
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found"
        )

    return analytics_service.get_campaign_stats(db, campaign_id, current_user.id)


@router.get("/campaigns/{campaign_id}/steps", response_model=List[StepStats])
def get_step_stats(
    campaign_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get per-step A/B test statistics for a campaign."""
    campaign = (
        db.query(Campaign)
        .filter(Campaign.id == campaign_id, Campaign.user_id == current_user.id)
        .first()
    )
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found"
        )

    return analytics_service.get_step_stats(db, campaign_id, current_user.id)


@router.get("/leads/{lead_id}/timeline", response_model=LeadTimeline)
def get_lead_timeline(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get the full email event timeline for a specific lead."""
    timeline = analytics_service.get_lead_timeline(db, lead_id, current_user.id)
    if not timeline:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found"
        )
    return timeline
