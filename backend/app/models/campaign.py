import uuid
import enum
from datetime import datetime, timezone

from sqlalchemy import Column, String, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship

from app.core.database import Base


class CampaignStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"


class SenderAccountType(str, enum.Enum):
    GMAIL = "gmail"
    OUTLOOK = "outlook"


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name = Column(String(255), nullable=False)
    status = Column(
        Enum(CampaignStatus), nullable=False, default=CampaignStatus.DRAFT
    )
    sender_account_type = Column(
        Enum(SenderAccountType), nullable=False, default=SenderAccountType.GMAIL
    )
    schedule_settings = Column(
        JSON,
        nullable=True,
        default=lambda: {
            "send_window": {"start": "09:00", "end": "17:00"},
            "timezone": "America/New_York",
            "weekdays_only": True,
        },
    )
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="campaigns")
    sequence_steps = relationship(
        "SequenceStep", back_populates="campaign", cascade="all, delete-orphan",
        order_by="SequenceStep.step_number",
    )
    email_events = relationship(
        "EmailEvent", back_populates="campaign", cascade="all, delete-orphan"
    )
    unsubscribe_records = relationship(
        "UnsubscribeRecord", back_populates="campaign"
    )

    def __repr__(self) -> str:
        return f"<Campaign {self.name}>"
