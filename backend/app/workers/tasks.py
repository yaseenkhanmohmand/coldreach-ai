import logging
from datetime import datetime, timezone

from app.workers.celery_app import celery_app
from app.core.database import SessionLocal
from app.models.email_event import EmailEvent, EmailEventType, EmailVariant
from app.models.lead import Lead
from app.models.campaign import Campaign, CampaignStatus
from app.models.sequence_step import SequenceStep
from app.services.email_service import email_service
from app.services.research_service import research_service
from app.services.llm_service import get_llm_provider

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_email_task(
    self,
    lead_id: str,
    campaign_id: str,
    step_id: str,
    variant: str = "a",
) -> dict:
    """Send a single email to a lead as part of a campaign step."""
    db = SessionLocal()
    try:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        step = db.query(SequenceStep).filter(SequenceStep.id == step_id).first()

        if not all([lead, campaign, step]):
            return {"success": False, "error": "Lead, campaign, or step not found"}

        # Select variant template
        if variant == "b" and step.subject_template_b and step.body_template_b:
            subject = step.subject_template_b
            body = step.body_template_b
        else:
            subject = step.subject_template_a
            body = step.body_template_a
            variant = "a"

        # Personalize with LLM if research data is available
        if lead.research_summary:
            llm = get_llm_provider()
            prospect_data = {
                "first_name": lead.first_name,
                "last_name": lead.last_name,
                "company": lead.company,
                "title": lead.title,
                "research_summary": lead.research_summary,
            }
            campaign_context = {
                "campaign_name": campaign.name,
                "subject_template": subject,
                "body_template": body,
            }
            body = llm.generate_personalized_email(prospect_data, campaign_context)

        # Simple template variable replacement
        template_vars = {
            "{{first_name}}": lead.first_name or "",
            "{{last_name}}": lead.last_name or "",
            "{{company}}": lead.company or "",
            "{{title}}": lead.title or "",
            "{{email}}": lead.email,
        }
        for key, value in template_vars.items():
            subject = subject.replace(key, value)
            body = body.replace(key, value)

        # Create sent event first to get the event ID for tracking
        sent_event = EmailEvent(
            lead_id=lead.id,
            campaign_id=campaign.id,
            step_id=step.id,
            variant=EmailVariant(variant),
            event_type=EmailEventType.SENT,
            metadata_={"subject": subject},
        )
        db.add(sent_event)
        db.commit()
        db.refresh(sent_event)

        event_id = str(sent_event.id)

        # Send via appropriate service
        from app.models.user import User

        user = db.query(User).filter(User.id == campaign.user_id).first()

        if campaign.sender_account_type.value == "gmail" and user and user.gmail_oauth_token:
            import json

            tokens = json.loads(user.gmail_oauth_token)
            result = email_service.send_via_gmail(
                to_email=lead.email,
                subject=subject,
                html_body=body,
                oauth_token=tokens.get("access_token", ""),
                event_id=event_id,
                sender_email=user.email,
            )
        elif campaign.sender_account_type.value == "outlook" and user and user.outlook_oauth_token:
            import json

            tokens = json.loads(user.outlook_oauth_token)
            result = email_service.send_via_outlook(
                to_email=lead.email,
                subject=subject,
                html_body=body,
                oauth_token=tokens.get("access_token", ""),
                event_id=event_id,
                sender_email=user.email,
            )
        else:
            result = email_service.send_mock(
                to_email=lead.email,
                subject=subject,
                html_body=body,
                event_id=event_id,
            )

        if not result.get("success"):
            # Record bounce if send failed
            bounce_event = EmailEvent(
                lead_id=lead.id,
                campaign_id=campaign.id,
                step_id=step.id,
                variant=EmailVariant(variant),
                event_type=EmailEventType.BOUNCED,
                metadata_={"error": result.get("error", "Unknown error")},
            )
            db.add(bounce_event)
            db.commit()

        return result

    except Exception as exc:
        logger.error(f"send_email_task failed: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=2, default_retry_delay=30)
def enrich_lead_task(self, lead_id: str) -> dict:
    """Enrich a lead with external data."""
    db = SessionLocal()
    try:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            return {"success": False, "error": "Lead not found"}

        enrichment = research_service.enrich_from_apollo(lead)
        lead.enrichment_data = enrichment
        db.commit()

        return {"success": True, "lead_id": lead_id}

    except Exception as exc:
        logger.error(f"enrich_lead_task failed: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=2, default_retry_delay=30)
def research_prospect_task(self, lead_id: str, force_refresh: bool = False) -> dict:
    """Run full prospect research pipeline for a lead."""
    db = SessionLocal()
    try:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            return {"success": False, "error": "Lead not found"}

        research = research_service.research_prospect(
            db, lead, force_refresh=force_refresh
        )

        return {
            "success": True,
            "lead_id": lead_id,
            "research_id": str(research.id),
        }

    except Exception as exc:
        logger.error(f"research_prospect_task failed: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=120)
def process_campaign_step_task(
    self,
    campaign_id: str,
    step_id: str,
    lead_ids: list,
) -> dict:
    """Process a campaign step for a batch of leads.
    Schedules individual send_email_task for each lead.
    """
    db = SessionLocal()
    try:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign or campaign.status != CampaignStatus.ACTIVE:
            return {
                "success": False,
                "error": "Campaign not found or not active",
            }

        step = db.query(SequenceStep).filter(SequenceStep.id == step_id).first()
        if not step:
            return {"success": False, "error": "Step not found"}

        scheduled = 0
        for lead_id in lead_ids:
            # Determine variant (simple A/B split: even=A, odd=B)
            has_b_variant = step.subject_template_b and step.body_template_b
            if has_b_variant:
                # Use the lead_id hash to deterministically split
                variant = "b" if hash(lead_id) % 2 == 0 else "a"
            else:
                variant = "a"

            # Schedule individual email send
            send_email_task.apply_async(
                kwargs={
                    "lead_id": lead_id,
                    "campaign_id": campaign_id,
                    "step_id": step_id,
                    "variant": variant,
                },
            )

            # Record scheduled event
            scheduled_event = EmailEvent(
                lead_id=lead_id,
                campaign_id=campaign_id,
                step_id=step_id,
                variant=EmailVariant(variant),
                event_type=EmailEventType.SCHEDULED,
                metadata_={"scheduled_at": datetime.now(timezone.utc).isoformat()},
            )
            db.add(scheduled_event)
            scheduled += 1

        db.commit()

        return {
            "success": True,
            "campaign_id": campaign_id,
            "step_id": step_id,
            "scheduled_count": scheduled,
        }

    except Exception as exc:
        logger.error(f"process_campaign_step_task failed: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()
