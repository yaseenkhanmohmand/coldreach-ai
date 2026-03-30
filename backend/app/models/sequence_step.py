import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Integer, DateTime, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class SequenceStep(Base):
    __tablename__ = "sequence_steps"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(
        UUID(as_uuid=True),
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        nullable=False,
    )
    step_number = Column(Integer, nullable=False)
    delay_days = Column(Integer, nullable=False, default=0)
    subject_template_a = Column(String(500), nullable=False)
    body_template_a = Column(Text, nullable=False)
    subject_template_b = Column(String(500), nullable=True)
    body_template_b = Column(Text, nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    campaign = relationship("Campaign", back_populates="sequence_steps")
    email_events = relationship(
        "EmailEvent", back_populates="step", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<SequenceStep campaign={self.campaign_id} step={self.step_number}>"
