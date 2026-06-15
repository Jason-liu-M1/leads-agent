"""Product profile ORM model."""

from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, func

from app.database import Base


class ProductProfile(Base):
    """用户产品信息表 — stores the user's own product/company information for email generation."""

    __tablename__ = "product_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    main_products = Column(Text, nullable=True)
    advantages = Column(Text, nullable=True)
    target_markets = Column(Text, nullable=True)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
