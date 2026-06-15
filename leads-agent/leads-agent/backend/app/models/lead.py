"""Lead ORM model."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, func

from app.database import Base


class Lead(Base):
    """线索/客户表 — represents a potential or existing customer."""

    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String(255), nullable=False)
    website = Column(String(500), nullable=True)
    country = Column(String(100), nullable=True)
    industry = Column(String(200), nullable=True)
    source_url = Column(String(500), nullable=True)
    linkedin_url = Column(String(500), nullable=True)
    status = Column(String(20), nullable=False, default="pending")
    contact_email = Column(String(255), nullable=True)
    contact_name = Column(String(255), nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
