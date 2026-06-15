"""CRM API router — customer list and status management."""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.lead import Lead
from app.schemas.lead import LeadResponse
from app.services.crm_service import CRMService

logger = logging.getLogger(__name__)

router = APIRouter()
crm_service = CRMService()


@router.get("/crm/customers", response_model=dict)
def list_customers(
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get paginated list of customers with optional status filter."""
    items, total = crm_service.get_customers(
        db=db,
        status=status,
        page=page,
        page_size=page_size,
    )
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


@router.patch("/crm/customers/{lead_id}/status", response_model=dict)
def update_customer_status(
    lead_id: int,
    body: dict,
    db: Session = Depends(get_db),
):
    """Update a customer's status.

    Request body should contain: {"status": "new_status"}
    """
    new_status = body.get("status")
    if not new_status:
        return {"code": 1001, "data": None, "message": "Missing 'status' field in request body"}

    try:
        lead = crm_service.update_customer_status(
            db=db,
            lead_id=lead_id,
            new_status=new_status,
        )
        return {
            "code": 0,
            "data": LeadResponse.model_validate(lead).model_dump(),
            "message": "success",
        }
    except ValueError as e:
        return {"code": 1001, "data": None, "message": str(e)}
