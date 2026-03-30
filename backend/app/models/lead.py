import uuid
import enum
from datetime import datetime, timezone

from sqlalchemy import Column, String, DateTime, Text, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship

from app.core.database import Base


class LeadSource(str, enum.Enum):
    CSV_IMPORT = "csv_import"
    MANUAL = "manual"
    API = "api"
    APOLLO = "apollo"
    LINKEDIN = "linkedin"
    OTHER = "other"


class LeadStatus(str, enum.Enum):
    ACTIVE = "active"
    UNSUBSCRIBED = "unsubscribed"
    BOUNCED = "bounced"


class Lead(Base):
    __tablename__ = "leads"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    email = Column(String(255), nullable=False, index=True)
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    company = Column(String(255), nullable=True)
    title = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    source = Column(
        Enum(LeadSource), nullable=False, default=LeadSource.MANUAL
    )
    tags = Column(JSON, nullable=True, default=list)
    custom_fields = Column(JSON, nullable=True, default=dict)
    enrichment_data = Column(JSON, nullable=True, default=dict)
    research_summary = Column(Text, nullable=True)
    status = Column(
        Enum(LeadStatus), nullable=False, default=LeadStatus.ACTIVE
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
    user = relationship("User", back_populates="leads")
    email_events = relationship(
        "EmailEvent", back_populates="lead", cascade="all, delete-orphan"
    )
    prospect_research = relationship(
        "ProspectResearch", back_populates="lead", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Lead {self.email}>"
