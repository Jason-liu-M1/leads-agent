"""Company background check Pydantic schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CompanyResponse(BaseModel):
    """Response schema for a company background report."""

    id: int
    lead_id: int
    overview: Optional[str] = None
    products: Optional[str] = None
    scale: Optional[str] = None
    headquarters: Optional[str] = None
    founded_year: Optional[str] = None
    key_contacts: Optional[str] = None  # JSON string
    raw_report: Optional[str] = None
    scraped_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class CompanyExportResponse(BaseModel):
    """Exported company report in Markdown format."""

    markdown: str
    company_name: str
