import uuid
import enum
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship

from app.core.database import Base


class EmailVariant(str, enum.Enum):
    A = "a"
    B = "b"


class EmailEventType(str, enum.Enum):
    SCHEDULED = "scheduled"
    SENT = "sent"
    OPENED = "opened"
    CLICKED = "clicked"
    REPLIED = "replied"
    BOUNCED = "bounced"


class EmailEvent(Base):
    __tablename__ = "email_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id = Column(
        UUID(as_uuid=True),
        ForeignKey("leads.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    campaign_id = Column(
        UUID(as_uuid=True),
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    step_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sequence_steps.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    variant = Column(Enum(EmailVariant), nullable=False, default=EmailVariant.A)
    event_type = Column(Enum(EmailEventType), nullable=False)
    metadata_ = Column("metadata", JSON, nullable=True, default=dict)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    # Relationships
    lead = relationship("Lead", back_populates="email_events")
    campaign = relationship("Campaign", back_populates="email_events")
    step = relationship("SequenceStep", back_populates="email_events")

    def __repr__(self) -> str:
        return f"<EmailEvent {self.event_type} lead={self.lead_id}>"
