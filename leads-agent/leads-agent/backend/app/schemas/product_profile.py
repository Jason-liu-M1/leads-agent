"""Product profile Pydantic schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ProductProfileCreate(BaseModel):
    """Schema for creating a product profile."""

    company_name: str = Field(..., max_length=255)
    description: Optional[str] = None
    main_products: Optional[str] = None
    advantages: Optional[str] = None
    target_markets: Optional[str] = None
    is_default: bool = False


class ProductProfileUpdate(BaseModel):
    """Schema for updating a product profile."""

    company_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    main_products: Optional[str] = None
    advantages: Optional[str] = None
    target_markets: Optional[str] = None
    is_default: Optional[bool] = None


class ProductProfileResponse(BaseModel):
    """Response schema for a product profile."""

    id: int
    company_name: str
    description: Optional[str] = None
    main_products: Optional[str] = None
    advantages: Optional[str] = None
    target_markets: Optional[str] = None
    is_default: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
