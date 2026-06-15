"""Email draft ORM model."""

from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, func

from app.database import Base


class EmailDraft(Base):
    """开发信表 — stores generated cold email drafts."""

    __tablename__ = "email_drafts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    product_profile_id = Column(Integer, ForeignKey("product_profiles.id"), nullable=True)
    subject = Column(String(500), nullable=True)
    body = Column(Text, nullable=False)
    tone = Column(String(20), nullable=True, default="professional")
    template_name = Column(String(100), nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
