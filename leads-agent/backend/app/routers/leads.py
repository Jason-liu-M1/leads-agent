"""Leads API router — search, list, get, update, delete leads."""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.lead import Lead
from app.models.company import Company
from app.schemas.lead import (
    LeadListResponse,
    LeadResponse,
    LeadSearchRequest,
    LeadUpdate,
)
from app.services.agent_service import AgentService

logger = logging.getLogger(__name__)

router = APIRouter()
agent_service = AgentService()


@router.post("/leads/search", response_model=dict)
async def search_leads(
    request: LeadSearchRequest,
    db: Session = Depends(get_db),
):
    """Search for potential customers based on criteria.

    Uses Bing or Google Search API to find companies matching the criteria,
    then saves results as new leads.
    """
    try:
        leads = await agent_service.search_and_save(
            db=db,
            keywords=request.keywords or "",
            country=request.country,
            industry=request.industry,
            source=request.source,
            search_engine=request.search_engine,
        )
        return {
            "code": 0,
            "data": {"items": [LeadResponse.model_validate(l).model_dump() for l in leads], "total": len(leads)},
            "message": "success",
        }
    except RuntimeError as e:
        logger.error("Search failed: %s", str(e))
        return {"code": 2001, "data": None, "message": str(e)}
    except Exception as e:
        logger.error("Unexpected error during search: %s", str(e))
        return {"code": 2001, "data": None, "message": f"Search failed: {str(e)}"}


@router.get("/leads", response_model=dict)
def list_leads(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    industry: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Get paginated list of leads with optional filters."""
    query = db.query(Lead)

    if status:
        query = query.filter(Lead.status == status)
    if country:
        query = query.filter(Lead.country.ilike(f"%{country}%"))
    if industry:
        query = query.filter(Lead.industry.ilike(f"%{industry}%"))

    total = query.count()
    offset = (page - 1) * page_size
    items = query.order_by(Lead.created_at.desc()).offset(offset).limit(page_size).all()

    return {
        "code": 0,
        "data": {
            "items": [LeadResponse.model_validate(l).model_dump() for l in items],
            "total": total,
            "page": page,
            "page_size": page_size,
        },
        "message": "success",
    }


@router.get("/leads/{lead_id}", response_model=dict)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    """Get a specific lead by ID."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        return {"code": 1002, "data": None, "message": f"Lead with id {lead_id} not found"}
    return {"code": 0, "data": LeadResponse.model_validate(lead).model_dump(), "message": "success"}


@router.patch("/leads/{lead_id}", response_model=dict)
def update_lead(lead_id: int, update_data: LeadUpdate, db: Session = Depends(get_db)):
    """Update a lead's information."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        return {"code": 1002, "data": None, "message": f"Lead with id {lead_id} not found"}

    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(lead, key, value)

    db.commit()
    db.refresh(lead)
    return {"code": 0, "data": LeadResponse.model_validate(lead).model_dump(), "message": "success"}


@router.delete("/leads/{lead_id}", response_model=dict)
def delete_lead(lead_id: int, db: Session = Depends(get_db)):
    """Delete a lead by ID."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        return {"code": 1002, "data": None, "message": f"Lead with id {lead_id} not found"}

    db.delete(lead)
    db.commit()
    return {"code": 0, "data": None, "message": "Lead deleted successfully"}


@router.post("/leads/{lead_id}/investigate", response_model=dict)
async def investigate_lead(
    lead_id: int,
    engine: str = Query("openai", description="LLM engine: openai or gemini"),
    db: Session = Depends(get_db),
):
    """Trigger background investigation (scraping + LLM) for a lead."""
    try:
        company = await agent_service.investigate_company(db=db, lead_id=lead_id, engine=engine)
        from app.schemas.company import CompanyResponse

        return {
            "code": 0,
            "data": CompanyResponse.model_validate(company).model_dump(),
            "message": "success",
        }
    except ValueError as e:
        return {"code": 1002, "data": None, "message": str(e)}
    except RuntimeError as e:
        logger.error("Investigation failed: %s", str(e))
        return {"code": 2002, "data": None, "message": str(e)}
    except Exception as e:
        logger.error("Unexpected error during investigation: %s", str(e))
        return {"code": 2002, "data": None, "message": f"Investigation failed: {str(e)}"}
