import uuid
from datetime import datetime, timezone, timedelta

from sqlalchemy import Column, DateTime, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship

from app.core.database import Base


class ProspectResearch(Base):
    __tablename__ = "prospect_research"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id = Column(
        UUID(as_uuid=True),
        ForeignKey("leads.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    raw_data = Column(JSON, nullable=True, default=dict)
    llm_summary = Column(Text, nullable=True)
    sources = Column(JSON, nullable=True, default=list)
    fetched_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    expires_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc) + timedelta(days=30),
        nullable=False,
    )

    # Relationships
    lead = relationship("Lead", back_populates="prospect_research")

    def __repr__(self) -> str:
        return f"<ProspectResearch lead={self.lead_id}>"
