import base64
import logging
from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response, HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.email_event import EmailEvent, EmailEventType
from app.models.unsubscribe import UnsubscribeRecord
from app.services.email_service import TRACKING_PIXEL_BYTES

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/open/{event_id}.png")
def track_open(
    event_id: UUID,
    db: Session = Depends(get_db),
):
    """Track an email open event. Returns a 1x1 transparent PNG pixel."""
    try:
        # Find the original sent event to get lead/campaign/step info
        sent_event = (
            db.query(EmailEvent)
            .filter(
                EmailEvent.id == event_id,
                EmailEvent.event_type == EmailEventType.SENT,
            )
            .first()
        )

        if sent_event:
            # Record the open event
            open_event = EmailEvent(
                lead_id=sent_event.lead_id,
                campaign_id=sent_event.campaign_id,
                step_id=sent_event.step_id,
                variant=sent_event.variant,
                event_type=EmailEventType.OPENED,
                metadata_={
                    "original_event_id": str(event_id),
                    "opened_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            db.add(open_event)
            db.commit()
        else:
            logger.warning(f"No sent event found for tracking ID {event_id}")
    except Exception as e:
        logger.error(f"Error tracking open for {event_id}: {e}")

    # Always return the pixel, even if tracking failed
    return Response(
        content=TRACKING_PIXEL_BYTES,
        media_type="image/png",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
        },
    )


@router.get("/click/{event_id}")
def track_click(
    event_id: UUID,
    url: str = Query(..., description="Base64-encoded destination URL"),
    db: Session = Depends(get_db),
):
    """Track a link click event and redirect to the original URL."""
    # Decode the destination URL
    try:
        destination_url = base64.urlsafe_b64decode(url.encode()).decode()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid URL encoding",
        )

    try:
        sent_event = (
            db.query(EmailEvent)
            .filter(
                EmailEvent.id == event_id,
                EmailEvent.event_type == EmailEventType.SENT,
            )
            .first()
        )

        if sent_event:
            click_event = EmailEvent(
                lead_id=sent_event.lead_id,
                campaign_id=sent_event.campaign_id,
                step_id=sent_event.step_id,
                variant=sent_event.variant,
                event_type=EmailEventType.CLICKED,
                metadata_={
                    "original_event_id": str(event_id),
                    "destination_url": destination_url,
                    "clicked_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            db.add(click_event)
            db.commit()
        else:
            logger.warning(f"No sent event found for click tracking ID {event_id}")
    except Exception as e:
        logger.error(f"Error tracking click for {event_id}: {e}")

    return RedirectResponse(url=destination_url, status_code=302)


@router.get("/unsubscribe/{event_id}")
def unsubscribe_page(
    event_id: UUID,
    db: Session = Depends(get_db),
):
    """Display an unsubscribe confirmation page."""
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Unsubscribe</title>
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
                background-color: #f5f5f5;
            }}
            .container {{
                background: white;
                padding: 40px;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                text-align: center;
                max-width: 500px;
            }}
            h1 {{ color: #333; margin-bottom: 16px; }}
            p {{ color: #666; line-height: 1.6; }}
            form {{ margin-top: 24px; }}
            button {{
                background-color: #dc3545;
                color: white;
                border: none;
                padding: 12px 32px;
                border-radius: 6px;
                font-size: 16px;
                cursor: pointer;
            }}
            button:hover {{ background-color: #c82333; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Unsubscribe</h1>
            <p>We're sorry to see you go. Click the button below to confirm that you'd like to unsubscribe from future emails.</p>
            <form method="POST" action="/api/v1/tracking/unsubscribe/{event_id}/confirm">
                <button type="submit">Confirm Unsubscribe</button>
            </form>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@router.post("/unsubscribe/{event_id}/confirm")
def confirm_unsubscribe(
    event_id: UUID,
    db: Session = Depends(get_db),
):
    """Process the unsubscribe confirmation."""
    try:
        sent_event = (
            db.query(EmailEvent)
            .filter(
                EmailEvent.id == event_id,
                EmailEvent.event_type == EmailEventType.SENT,
            )
            .first()
        )

        email = None
        campaign_id = None

        if sent_event:
            from app.models.lead import Lead, LeadStatus

            lead = db.query(Lead).filter(Lead.id == sent_event.lead_id).first()
            if lead:
                email = lead.email
                lead.status = LeadStatus.UNSUBSCRIBED
                campaign_id = sent_event.campaign_id

        if email:
            # Check if already unsubscribed
            existing = (
                db.query(UnsubscribeRecord)
                .filter(UnsubscribeRecord.email == email)
                .first()
            )
            if not existing:
                unsub = UnsubscribeRecord(
                    email=email,
                    campaign_id=campaign_id,
                )
                db.add(unsub)

            db.commit()

    except Exception as e:
        logger.error(f"Error processing unsubscribe for {event_id}: {e}")
        db.rollback()

    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Unsubscribed</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
                background-color: #f5f5f5;
            }
            .container {
                background: white;
                padding: 40px;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                text-align: center;
                max-width: 500px;
            }
            h1 { color: #28a745; }
            p { color: #666; line-height: 1.6; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Successfully Unsubscribed</h1>
            <p>You have been removed from our mailing list. You will no longer receive emails from this campaign.</p>
            <p>If this was a mistake, please contact us to re-subscribe.</p>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)
