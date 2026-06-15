"""Email drafts API router — generate, list, get, update, delete email drafts."""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.email_draft import EmailDraft
from app.schemas.email_draft import (
    EmailDraftResponse,
    EmailDraftUpdate,
    GenerateEmailRequest,
)
from app.services.agent_service import AgentService

logger = logging.getLogger(__name__)

router = APIRouter()
agent_service = AgentService()


@router.post("/leads/{lead_id}/generate-email", response_model=dict)
def generate_email(
    lead_id: int,
    request: GenerateEmailRequest,
    db: Session = Depends(get_db),
):
    """Generate a cold email draft for a lead."""
    try:
        draft = agent_service.generate_email(
            db=db,
            lead_id=lead_id,
            product_profile_id=request.product_profile_id,
            tone=request.tone,
            custom_instructions=request.custom_instructions,
            engine=request.engine,
        )
        return {
            "code": 0,
            "data": EmailDraftResponse.model_validate(draft).model_dump(),
            "message": "success",
        }
    except ValueError as e:
        return {"code": 1002, "data": None, "message": str(e)}
    except RuntimeError as e:
        logger.error("Email generation failed: %s", str(e))
        return {"code": 2003, "data": None, "message": str(e)}
    except Exception as e:
        logger.error("Unexpected error during email generation: %s", str(e))
        return {"code": 2003, "data": None, "message": f"Email generation failed: {str(e)}"}


@router.get("/leads/{lead_id}/email-drafts", response_model=dict)
def list_email_drafts_for_lead(
    lead_id: int,
    db: Session = Depends(get_db),
):
    """Get all email drafts for a specific lead."""
    drafts = (
        db.query(EmailDraft)
        .filter(EmailDraft.lead_id == lead_id)
        .order_by(EmailDraft.created_at.desc())
        .all()
    )
    return {
        "code": 0,
        "data": [EmailDraftResponse.model_validate(d).model_dump() for d in drafts],
        "message": "success",
    }


@router.get("/email-drafts/{draft_id}", response_model=dict)
def get_email_draft(draft_id: int, db: Session = Depends(get_db)):
    """Get a specific email draft by ID."""
    draft = db.query(EmailDraft).filter(EmailDraft.id == draft_id).first()
    if not draft:
        return {"code": 1002, "data": None, "message": f"Email draft with id {draft_id} not found"}
    return {
        "code": 0,
        "data": EmailDraftResponse.model_validate(draft).model_dump(),
        "message": "success",
    }


@router.put("/email-drafts/{draft_id}", response_model=dict)
def update_email_draft(
    draft_id: int,
    update_data: EmailDraftUpdate,
    db: Session = Depends(get_db),
):
    """Update an email draft's content."""
    draft = db.query(EmailDraft).filter(EmailDraft.id == draft_id).first()
    if not draft:
        return {"code": 1002, "data": None, "message": f"Email draft with id {draft_id} not found"}

    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(draft, key, value)

    db.commit()
    db.refresh(draft)
    return {
        "code": 0,
        "data": EmailDraftResponse.model_validate(draft).model_dump(),
        "message": "success",
    }


@router.delete("/email-drafts/{draft_id}", response_model=dict)
def delete_email_draft(draft_id: int, db: Session = Depends(get_db)):
    """Delete an email draft by ID."""
    draft = db.query(EmailDraft).filter(EmailDraft.id == draft_id).first()
    if not draft:
        return {"code": 1002, "data": None, "message": f"Email draft with id {draft_id} not found"}

    db.delete(draft)
    db.commit()
    return {"code": 0, "data": None, "message": "Email draft deleted successfully"}
