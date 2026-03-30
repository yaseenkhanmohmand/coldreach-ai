import logging
import math
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.lead import Lead, LeadSource, LeadStatus
from app.models.user import User
from app.schemas.lead import (
    LeadCreate,
    LeadUpdate,
    LeadResponse,
    LeadImportResponse,
    LeadListResponse,
)
from app.schemas.common import MessageResponse
from app.services.lead_service import lead_service
from app.services.research_service import research_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("", response_model=LeadListResponse)
def list_leads(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    search: Optional[str] = Query(None, description="Search by email, name, or company"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status"),
    source_filter: Optional[str] = Query(None, alias="source", description="Filter by source"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List leads with pagination and optional filters."""
    query = db.query(Lead).filter(Lead.user_id == current_user.id)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Lead.email.ilike(search_term))
            | (Lead.first_name.ilike(search_term))
            | (Lead.last_name.ilike(search_term))
            | (Lead.company.ilike(search_term))
        )

    if status_filter:
        try:
            lead_status = LeadStatus(status_filter)
            query = query.filter(Lead.status == lead_status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status_filter}. Must be one of: active, unsubscribed, bounced",
            )

    if source_filter:
        try:
            lead_source = LeadSource(source_filter)
            query = query.filter(Lead.source == lead_source)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid source: {source_filter}",
            )

    total = query.count()
    total_pages = math.ceil(total / page_size) if total > 0 else 1

    leads = (
        query.order_by(Lead.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return LeadListResponse(
        items=[LeadResponse.model_validate(lead) for lead in leads],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.post("", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
def create_lead(
    lead_data: LeadCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new lead."""
    existing = (
        db.query(Lead)
        .filter(
            Lead.user_id == current_user.id,
            Lead.email == lead_data.email.lower().strip(),
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A lead with this email already exists",
        )

    source_value = LeadSource.MANUAL
    if lead_data.source:
        try:
            source_value = LeadSource(lead_data.source)
        except ValueError:
            source_value = LeadSource.MANUAL

    lead = Lead(
        user_id=current_user.id,
        email=lead_data.email.lower().strip(),
        first_name=lead_data.first_name,
        last_name=lead_data.last_name,
        company=lead_data.company,
        title=lead_data.title,
        phone=lead_data.phone,
        source=source_value,
        tags=lead_data.tags or [],
        custom_fields=lead_data.custom_fields or {},
        status=LeadStatus.ACTIVE,
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)

    return LeadResponse.model_validate(lead)


@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific lead by ID."""
    lead = (
        db.query(Lead)
        .filter(Lead.id == lead_id, Lead.user_id == current_user.id)
        .first()
    )
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found"
        )
    return LeadResponse.model_validate(lead)


@router.put("/{lead_id}", response_model=LeadResponse)
def update_lead(
    lead_id: UUID,
    lead_data: LeadUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an existing lead."""
    lead = (
        db.query(Lead)
        .filter(Lead.id == lead_id, Lead.user_id == current_user.id)
        .first()
    )
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found"
        )

    update_data = lead_data.model_dump(exclude_unset=True)

    if "status" in update_data and update_data["status"] is not None:
        try:
            update_data["status"] = LeadStatus(update_data["status"])
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {update_data['status']}",
            )

    if "email" in update_data and update_data["email"]:
        update_data["email"] = update_data["email"].lower().strip()

    for key, value in update_data.items():
        setattr(lead, key, value)

    db.commit()
    db.refresh(lead)

    return LeadResponse.model_validate(lead)


@router.delete("/{lead_id}", response_model=MessageResponse)
def delete_lead(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a lead."""
    lead = (
        db.query(Lead)
        .filter(Lead.id == lead_id, Lead.user_id == current_user.id)
        .first()
    )
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found"
        )

    db.delete(lead)
    db.commit()

    return MessageResponse(message="Lead deleted successfully")


@router.post("/import", response_model=LeadImportResponse)
async def import_leads_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Import leads from a CSV file."""
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be a CSV file",
        )

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File is empty",
        )

    # Max 10MB
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File too large. Maximum size is 10MB.",
        )

    leads, parse_errors = lead_service.parse_csv(content, current_user.id)

    if not leads and parse_errors:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"CSV parsing failed: {'; '.join(parse_errors)}",
        )

    result = lead_service.bulk_insert(db, current_user.id, leads)
    result.error_details.extend(parse_errors)

    return result


@router.post("/{lead_id}/enrich", response_model=LeadResponse)
def enrich_lead(
    lead_id: UUID,
    force: bool = Query(False, description="Force refresh even if cached"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Enrich a lead with external data and AI-generated research summary."""
    lead = (
        db.query(Lead)
        .filter(Lead.id == lead_id, Lead.user_id == current_user.id)
        .first()
    )
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found"
        )

    research_service.research_prospect(db, lead, force_refresh=force)
    db.refresh(lead)

    return LeadResponse.model_validate(lead)
