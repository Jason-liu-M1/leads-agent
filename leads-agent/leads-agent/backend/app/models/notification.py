"""Notification ORM model."""

from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, Text, func

from app.database import Base


class Notification(Base):
    """通知表 — stores notifications for follow-up reminders."""

    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    follow_up_id = Column(Integer, ForeignKey("follow_ups.id"), nullable=True)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
