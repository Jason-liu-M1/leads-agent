"""Company background check ORM model."""

from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, func

from app.database import Base


class Company(Base):
    """公司背调报告表 — stores investigation results for a lead."""

    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), unique=True, nullable=False)
    overview = Column(Text, nullable=True)
    products = Column(Text, nullable=True)
    scale = Column(String(100), nullable=True)
    headquarters = Column(String(200), nullable=True)
    founded_year = Column(String(20), nullable=True)
    key_contacts = Column(Text, nullable=True)  # JSON string
    raw_report = Column(Text, nullable=True)
    scraped_at = Column(DateTime, nullable=True)
