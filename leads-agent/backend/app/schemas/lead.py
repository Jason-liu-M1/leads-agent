"""Lead Pydantic schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class LeadSearchRequest(BaseModel):
    """Request body for searching leads."""

    country: Optional[str] = Field(None, description="Target country")
    industry: Optional[str] = Field(None, description="Industry/sector")
    keywords: Optional[str] = Field(None, description="Search keywords")
    source: Optional[str] = Field("google", description="Data source (default: google)")
    search_engine: Optional[str] = Field("openai", description="Search engine: 'bing', 'google', 'openai', 'gemini', or 'auto' (default: openai)")


class LeadCreate(BaseModel):
    """Schema for creating a new lead."""

    company_name: str = Field(..., max_length=255)
    website: Optional[str] = Field(None, max_length=500)
    country: Optional[str] = Field(None, max_length=100)
    industry: Optional[str] = Field(None, max_length=200)
    source_url: Optional[str] = Field(None, max_length=500)
    linkedin_url: Optional[str] = Field(None, max_length=500)
    contact_email: Optional[str] = Field(None, max_length=255)
    contact_name: Optional[str] = Field(None, max_length=255)


class LeadUpdate(BaseModel):
    """Schema for updating a lead."""

    company_name: Optional[str] = Field(None, max_length=255)
    website: Optional[str] = Field(None, max_length=500)
    country: Optional[str] = Field(None, max_length=100)
    industry: Optional[str] = Field(None, max_length=200)
    source_url: Optional[str] = Field(None, max_length=500)
    linkedin_url: Optional[str] = Field(None, max_length=500)
    status: Optional[str] = Field(None, max_length=20)
    contact_email: Optional[str] = Field(None, max_length=255)
    contact_name: Optional[str] = Field(None, max_length=255)


class LeadResponse(BaseModel):
    """Response schema for a lead."""

    id: int
    company_name: str
    website: Optional[str] = None
    country: Optional[str] = None
    industry: Optional[str] = None
    source_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    status: str
    contact_email: Optional[str] = None
    contact_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LeadListResponse(BaseModel):
    """Paginated list of leads."""

    items: list[LeadResponse]
    total: int
    page: int
    page_size: int
