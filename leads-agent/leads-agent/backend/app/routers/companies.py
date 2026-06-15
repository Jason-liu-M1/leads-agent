"""Companies API router — get company reports and export."""

import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.company import Company
from app.models.lead import Lead
from app.schemas.company import CompanyExportResponse, CompanyResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/leads/{lead_id}/company", response_model=dict)
def get_company_by_lead(lead_id: int, db: Session = Depends(get_db)):
    """Get the company background report for a lead."""
    company = db.query(Company).filter(Company.lead_id == lead_id).first()
    if not company:
        return {
            "code": 1002,
            "data": None,
            "message": f"No company report found for lead {lead_id}",
        }
    return {
        "code": 0,
        "data": CompanyResponse.model_validate(company).model_dump(),
        "message": "success",
    }


@router.get("/companies/{company_id}/export", response_model=dict)
def export_company_report(company_id: int, db: Session = Depends(get_db)):
    """Export a company background report as Markdown."""
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        return {
            "code": 1002,
            "data": None,
            "message": f"Company with id {company_id} not found",
        }

    # Get the lead for company name
    lead = db.query(Lead).filter(Lead.id == company.lead_id).first()
    company_name = lead.company_name if lead else "Unknown"

    # Build Markdown report
    md_lines = [
        f"# {company_name} — Background Report",
        "",
        f"**Overview**: {company.overview or 'N/A'}",
        "",
        f"**Products/Services**: {company.products or 'N/A'}",
        "",
        f"**Scale**: {company.scale or 'N/A'}",
        "",
        f"**Headquarters**: {company.headquarters or 'N/A'}",
        "",
        f"**Founded Year**: {company.founded_year or 'N/A'}",
        "",
    ]

    if company.key_contacts:
        md_lines.append("**Key Contacts**:")
        md_lines.append("```json")
        md_lines.append(company.key_contacts)
        md_lines.append("```")
        md_lines.append("")

    if company.scraped_at:
        md_lines.append(f"---\n*Report generated at: {company.scraped_at.isoformat()}*")

    markdown = "\n".join(md_lines)

    return {
        "code": 0,
        "data": CompanyExportResponse(
            markdown=markdown,
            company_name=company_name,
        ).model_dump(),
        "message": "success",
    }
