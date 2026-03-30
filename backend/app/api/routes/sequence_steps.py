import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.campaign import Campaign, CampaignStatus
from app.models.sequence_step import SequenceStep
from app.models.user import User
from app.schemas.sequence_step import (
    SequenceStepCreate,
    SequenceStepUpdate,
    SequenceStepResponse,
)
from app.schemas.common import MessageResponse

logger = logging.getLogger(__name__)

router = APIRouter()


def _get_campaign_or_404(
    db: Session, campaign_id: UUID, user_id: UUID
) -> Campaign:
    """Fetch campaign and verify ownership."""
    campaign = (
        db.query(Campaign)
        .filter(Campaign.id == campaign_id, Campaign.user_id == user_id)
        .first()
    )
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found"
        )
    return campaign


@router.get("", response_model=List[SequenceStepResponse])
def list_steps(
    campaign_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all sequence steps for a campaign, ordered by step_number."""
    _get_campaign_or_404(db, campaign_id, current_user.id)

    steps = (
        db.query(SequenceStep)
        .filter(SequenceStep.campaign_id == campaign_id)
        .order_by(SequenceStep.step_number)
        .all()
    )
    return [SequenceStepResponse.model_validate(s) for s in steps]


@router.post("", response_model=SequenceStepResponse, status_code=status.HTTP_201_CREATED)
def create_step(
    campaign_id: UUID,
    step_data: SequenceStepCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new sequence step for a campaign."""
    campaign = _get_campaign_or_404(db, campaign_id, current_user.id)

    if campaign.status not in (CampaignStatus.DRAFT, CampaignStatus.PAUSED):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only add steps to draft or paused campaigns",
        )

    # Check for duplicate step_number
    existing = (
        db.query(SequenceStep)
        .filter(
            SequenceStep.campaign_id == campaign_id,
            SequenceStep.step_number == step_data.step_number,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Step number {step_data.step_number} already exists for this campaign",
        )

    step = SequenceStep(
        campaign_id=campaign_id,
        step_number=step_data.step_number,
        delay_days=step_data.delay_days,
        subject_template_a=step_data.subject_template_a,
        body_template_a=step_data.body_template_a,
        subject_template_b=step_data.subject_template_b,
        body_template_b=step_data.body_template_b,
    )
    db.add(step)
    db.commit()
    db.refresh(step)

    return SequenceStepResponse.model_validate(step)


@router.get("/{step_id}", response_model=SequenceStepResponse)
def get_step(
    campaign_id: UUID,
    step_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific sequence step."""
    _get_campaign_or_404(db, campaign_id, current_user.id)

    step = (
        db.query(SequenceStep)
        .filter(
            SequenceStep.id == step_id,
            SequenceStep.campaign_id == campaign_id,
        )
        .first()
    )
    if not step:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Step not found"
        )
    return SequenceStepResponse.model_validate(step)


@router.put("/{step_id}", response_model=SequenceStepResponse)
def update_step(
    campaign_id: UUID,
    step_id: UUID,
    step_data: SequenceStepUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an existing sequence step."""
    campaign = _get_campaign_or_404(db, campaign_id, current_user.id)

    if campaign.status not in (CampaignStatus.DRAFT, CampaignStatus.PAUSED):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only edit steps on draft or paused campaigns",
        )

    step = (
        db.query(SequenceStep)
        .filter(
            SequenceStep.id == step_id,
            SequenceStep.campaign_id == campaign_id,
        )
        .first()
    )
    if not step:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Step not found"
        )

    update_data = step_data.model_dump(exclude_unset=True)

    # Check for step_number conflict
    if "step_number" in update_data:
        existing = (
            db.query(SequenceStep)
            .filter(
                SequenceStep.campaign_id == campaign_id,
                SequenceStep.step_number == update_data["step_number"],
                SequenceStep.id != step_id,
            )
            .first()
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Step number {update_data['step_number']} already exists",
            )

    for key, value in update_data.items():
        setattr(step, key, value)

    db.commit()
    db.refresh(step)

    return SequenceStepResponse.model_validate(step)


@router.delete("/{step_id}", response_model=MessageResponse)
def delete_step(
    campaign_id: UUID,
    step_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a sequence step."""
    campaign = _get_campaign_or_404(db, campaign_id, current_user.id)

    if campaign.status not in (CampaignStatus.DRAFT, CampaignStatus.PAUSED):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only delete steps from draft or paused campaigns",
        )

    step = (
        db.query(SequenceStep)
        .filter(
            SequenceStep.id == step_id,
            SequenceStep.campaign_id == campaign_id,
        )
        .first()
    )
    if not step:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Step not found"
        )

    db.delete(step)
    db.commit()

    return MessageResponse(message="Step deleted successfully")
