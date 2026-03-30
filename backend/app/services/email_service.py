import base64
import logging
import uuid
from typing import Optional, Dict, Any
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import redis

from app.core.config import settings

logger = logging.getLogger(__name__)

# 1x1 transparent PNG pixel (base64-encoded)
TRACKING_PIXEL_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4"
    "2mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)
TRACKING_PIXEL_BYTES = base64.b64decode(TRACKING_PIXEL_B64)


class EmailService:
    """Service for sending emails via Gmail, Outlook, or mock."""

    def __init__(self) -> None:
        self._redis: Optional[redis.Redis] = None

    @property
    def redis_client(self) -> Optional[redis.Redis]:
        if self._redis is None:
            try:
                self._redis = redis.Redis.from_url(
                    settings.REDIS_URL, decode_responses=True
                )
                self._redis.ping()
            except Exception as e:
                logger.warning(f"Redis connection failed: {e}. Rate limiting disabled.")
                self._redis = None
        return self._redis

    def _check_rate_limit(self, account_key: str) -> bool:
        """Check if the sending account has exceeded the hourly rate limit.
        Returns True if sending is allowed, False if rate limited.
        """
        client = self.redis_client
        if client is None:
            return True

        rate_key = f"email_rate:{account_key}"
        try:
            current_count = client.get(rate_key)
            if current_count is not None and int(current_count) >= settings.EMAIL_RATE_LIMIT_PER_HOUR:
                return False
            pipe = client.pipeline()
            pipe.incr(rate_key)
            pipe.expire(rate_key, 3600)
            pipe.execute()
            return True
        except Exception as e:
            logger.warning(f"Rate limit check failed: {e}")
            return True

    def _inject_tracking(
        self,
        html_body: str,
        event_id: str,
        links: Optional[list] = None,
    ) -> str:
        """Inject tracking pixel and wrap links in the email body."""
        tracking_base = settings.TRACKING_BASE_URL

        # Inject open tracking pixel
        pixel_url = f"{tracking_base}/open/{event_id}.png"
        tracking_pixel = f'<img src="{pixel_url}" width="1" height="1" style="display:none;" alt="" />'
        html_body += tracking_pixel

        # Wrap links for click tracking
        if links:
            for original_url in links:
                encoded_url = base64.urlsafe_b64encode(
                    original_url.encode()
                ).decode()
                tracked_url = f"{tracking_base}/click/{event_id}?url={encoded_url}"
                html_body = html_body.replace(
                    f'href="{original_url}"', f'href="{tracked_url}"'
                )

        return html_body

    def send_via_gmail(
        self,
        to_email: str,
        subject: str,
        html_body: str,
        oauth_token: str,
        event_id: str,
        sender_email: str,
    ) -> Dict[str, Any]:
        """Send an email via Gmail API using OAuth token."""
        account_key = f"gmail:{sender_email}"
        if not self._check_rate_limit(account_key):
            return {
                "success": False,
                "error": "Rate limit exceeded. Max 50 emails per hour per account.",
            }

        html_body = self._inject_tracking(html_body, event_id)

        try:
            from google.oauth2.credentials import Credentials
            from googleapiclient.discovery import build

            creds = Credentials(token=oauth_token)
            service = build("gmail", "v1", credentials=creds)

            message = MIMEMultipart("alternative")
            message["to"] = to_email
            message["from"] = sender_email
            message["subject"] = subject
            message.attach(MIMEText(html_body, "html"))

            raw_message = base64.urlsafe_b64encode(
                message.as_bytes()
            ).decode()

            result = (
                service.users()
                .messages()
                .send(userId="me", body={"raw": raw_message})
                .execute()
            )

            return {
                "success": True,
                "message_id": result.get("id"),
                "provider": "gmail",
            }
        except Exception as e:
            logger.error(f"Gmail send failed: {e}")
            return {"success": False, "error": str(e), "provider": "gmail"}

    def send_via_outlook(
        self,
        to_email: str,
        subject: str,
        html_body: str,
        oauth_token: str,
        event_id: str,
        sender_email: str,
    ) -> Dict[str, Any]:
        """Send an email via Microsoft Graph API using OAuth token."""
        account_key = f"outlook:{sender_email}"
        if not self._check_rate_limit(account_key):
            return {
                "success": False,
                "error": "Rate limit exceeded. Max 50 emails per hour per account.",
            }

        html_body = self._inject_tracking(html_body, event_id)

        try:
            import httpx

            headers = {
                "Authorization": f"Bearer {oauth_token}",
                "Content-Type": "application/json",
            }

            email_data = {
                "message": {
                    "subject": subject,
                    "body": {"contentType": "HTML", "content": html_body},
                    "toRecipients": [
                        {"emailAddress": {"address": to_email}}
                    ],
                },
                "saveToSentItems": "true",
            }

            response = httpx.post(
                "https://graph.microsoft.com/v1.0/me/sendMail",
                headers=headers,
                json=email_data,
                timeout=30.0,
            )

            if response.status_code == 202:
                return {
                    "success": True,
                    "message_id": str(uuid.uuid4()),
                    "provider": "outlook",
                }
            else:
                return {
                    "success": False,
                    "error": f"Graph API error: {response.status_code} - {response.text}",
                    "provider": "outlook",
                }
        except Exception as e:
            logger.error(f"Outlook send failed: {e}")
            return {"success": False, "error": str(e), "provider": "outlook"}

    def send_mock(
        self,
        to_email: str,
        subject: str,
        html_body: str,
        event_id: str,
    ) -> Dict[str, Any]:
        """Mock email send for development and testing."""
        html_body = self._inject_tracking(html_body, event_id)

        logger.info(
            f"[MOCK EMAIL] To: {to_email} | Subject: {subject} | Event: {event_id}"
        )
        logger.debug(f"[MOCK EMAIL] Body: {html_body[:200]}...")

        return {
            "success": True,
            "message_id": f"mock-{uuid.uuid4()}",
            "provider": "mock",
            "to": to_email,
            "subject": subject,
        }


email_service = EmailService()
