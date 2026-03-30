import logging
from typing import List, Optional
from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.campaign import Campaign, CampaignStatus
from app.models.email_event import EmailEvent, EmailVariant
from app.models.lead import Lead
from app.models.sequence_step import SequenceStep
from app.schemas.analytics import (
    CampaignStats,
    StepStats,
    VariantStats,
    LeadTimeline,
    TimelineEvent,
    DashboardStats,
)

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for computing campaign and email analytics."""

    def get_campaign_stats(
        self, db: Session, campaign_id: UUID, user_id: UUID
    ) -> CampaignStats:
        """Compute aggregate stats for a campaign."""
        campaign = (
            db.query(Campaign)
            .filter(Campaign.id == campaign_id, Campaign.user_id == user_id)
            .first()
        )
        if not campaign:
            return CampaignStats(
                campaign_id=campaign_id,
                campaign_name="Unknown",
            )

        events = (
            db.query(EmailEvent.event_type, func.count(EmailEvent.id))
            .filter(EmailEvent.campaign_id == campaign_id)
            .group_by(EmailEvent.event_type)
            .all()
        )

        counts = {event_type.value: count for event_type, count in events}

        total_sent = counts.get("sent", 0)
        total_opened = counts.get("opened", 0)
        total_clicked = counts.get("clicked", 0)
        total_replied = counts.get("replied", 0)
        total_bounced = counts.get("bounced", 0)

        return CampaignStats(
            campaign_id=campaign_id,
            campaign_name=campaign.name,
            total_sent=total_sent,
            total_opened=total_opened,
            total_clicked=total_clicked,
            total_replied=total_replied,
            total_bounced=total_bounced,
            open_rate=round(total_opened / total_sent * 100, 2) if total_sent > 0 else 0.0,
            click_rate=round(total_clicked / total_sent * 100, 2) if total_sent > 0 else 0.0,
            reply_rate=round(total_replied / total_sent * 100, 2) if total_sent > 0 else 0.0,
            bounce_rate=round(total_bounced / total_sent * 100, 2) if total_sent > 0 else 0.0,
        )

    def get_step_stats(
        self, db: Session, campaign_id: UUID, user_id: UUID
    ) -> List[StepStats]:
        """Compute per-step A/B stats for a campaign."""
        campaign = (
            db.query(Campaign)
            .filter(Campaign.id == campaign_id, Campaign.user_id == user_id)
            .first()
        )
        if not campaign:
            return []

        steps = (
            db.query(SequenceStep)
            .filter(SequenceStep.campaign_id == campaign_id)
            .order_by(SequenceStep.step_number)
            .all()
        )

        result = []
        for step in steps:
            variant_a_stats = self._compute_variant_stats(
                db, campaign_id, step.id, EmailVariant.A
            )
            variant_b_stats = None
            if step.subject_template_b or step.body_template_b:
                variant_b_stats = self._compute_variant_stats(
                    db, campaign_id, step.id, EmailVariant.B
                )

            result.append(
                StepStats(
                    step_id=step.id,
                    step_number=step.step_number,
                    delay_days=step.delay_days,
                    variant_a=variant_a_stats,
                    variant_b=variant_b_stats,
                )
            )

        return result

    def _compute_variant_stats(
        self,
        db: Session,
        campaign_id: UUID,
        step_id: UUID,
        variant: EmailVariant,
    ) -> VariantStats:
        """Compute stats for a specific variant of a step."""
        events = (
            db.query(EmailEvent.event_type, func.count(EmailEvent.id))
            .filter(
                EmailEvent.campaign_id == campaign_id,
                EmailEvent.step_id == step_id,
                EmailEvent.variant == variant,
            )
            .group_by(EmailEvent.event_type)
            .all()
        )

        counts = {event_type.value: count for event_type, count in events}

        sent = counts.get("sent", 0)
        opened = counts.get("opened", 0)
        clicked = counts.get("clicked", 0)
        replied = counts.get("replied", 0)
        bounced = counts.get("bounced", 0)

        return VariantStats(
            variant=variant.value,
            sent=sent,
            opened=opened,
            clicked=clicked,
            replied=replied,
            bounced=bounced,
            open_rate=round(opened / sent * 100, 2) if sent > 0 else 0.0,
            click_rate=round(clicked / sent * 100, 2) if sent > 0 else 0.0,
            reply_rate=round(replied / sent * 100, 2) if sent > 0 else 0.0,
        )

    def get_lead_timeline(
        self, db: Session, lead_id: UUID, user_id: UUID
    ) -> Optional[LeadTimeline]:
        """Get the full email event timeline for a lead."""
        lead = (
            db.query(Lead)
            .filter(Lead.id == lead_id, Lead.user_id == user_id)
            .first()
        )
        if not lead:
            return None

        events = (
            db.query(EmailEvent, Campaign.name, SequenceStep.step_number)
            .join(Campaign, EmailEvent.campaign_id == Campaign.id)
            .join(SequenceStep, EmailEvent.step_id == SequenceStep.id)
            .filter(EmailEvent.lead_id == lead_id)
            .order_by(EmailEvent.created_at.desc())
            .all()
        )

        timeline_events = [
            TimelineEvent(
                event_id=event.id,
                event_type=event.event_type.value,
                variant=event.variant.value,
                campaign_name=campaign_name,
                step_number=step_number,
                metadata=event.metadata_,
                created_at=event.created_at,
            )
            for event, campaign_name, step_number in events
        ]

        return LeadTimeline(
            lead_id=lead.id,
            lead_email=lead.email,
            events=timeline_events,
        )

    def get_dashboard_stats(
        self, db: Session, user_id: UUID
    ) -> DashboardStats:
        """Get aggregate dashboard stats for a user."""
        total_leads = (
            db.query(func.count(Lead.id))
            .filter(Lead.user_id == user_id)
            .scalar()
        ) or 0

        total_campaigns = (
            db.query(func.count(Campaign.id))
            .filter(Campaign.user_id == user_id)
            .scalar()
        ) or 0

        active_campaigns = (
            db.query(func.count(Campaign.id))
            .filter(
                Campaign.user_id == user_id,
                Campaign.status == CampaignStatus.ACTIVE,
            )
            .scalar()
        ) or 0

        # Get all campaign IDs for this user
        user_campaign_ids = (
            db.query(Campaign.id).filter(Campaign.user_id == user_id).all()
        )
        campaign_ids = [c.id for c in user_campaign_ids]

        total_sent = 0
        total_opened = 0
        total_clicked = 0
        total_replied = 0
        total_bounced = 0

        if campaign_ids:
            event_counts = (
                db.query(EmailEvent.event_type, func.count(EmailEvent.id))
                .filter(EmailEvent.campaign_id.in_(campaign_ids))
                .group_by(EmailEvent.event_type)
                .all()
            )

            counts = {et.value: c for et, c in event_counts}
            total_sent = counts.get("sent", 0)
            total_opened = counts.get("opened", 0)
            total_clicked = counts.get("clicked", 0)
            total_replied = counts.get("replied", 0)
            total_bounced = counts.get("bounced", 0)

        # Recent campaigns stats
        recent_campaigns_models = (
            db.query(Campaign)
            .filter(Campaign.user_id == user_id)
            .order_by(Campaign.updated_at.desc())
            .limit(5)
            .all()
        )

        recent_stats = []
        for campaign in recent_campaigns_models:
            stats = self.get_campaign_stats(db, campaign.id, user_id)
            recent_stats.append(stats)

        return DashboardStats(
            total_leads=total_leads,
            total_campaigns=total_campaigns,
            active_campaigns=active_campaigns,
            total_emails_sent=total_sent,
            overall_open_rate=round(total_opened / total_sent * 100, 2) if total_sent > 0 else 0.0,
            overall_click_rate=round(total_clicked / total_sent * 100, 2) if total_sent > 0 else 0.0,
            overall_reply_rate=round(total_replied / total_sent * 100, 2) if total_sent > 0 else 0.0,
            overall_bounce_rate=round(total_bounced / total_sent * 100, 2) if total_sent > 0 else 0.0,
            recent_campaigns=recent_stats,
        )


analytics_service = AnalyticsService()
