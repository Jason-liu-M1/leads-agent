"""Follow-ups API router — create, list, update, delete follow-up reminders."""

import logging
from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.follow_up import FollowUp
from app.models.lead import Lead
from app.models.notification import Notification
from app.schemas.follow_up import FollowUpCreate, FollowUpResponse, FollowUpUpdate

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/leads/{lead_id}/follow-ups", response_model=dict)
def create_follow_up(
    lead_id: int,
    data: FollowUpCreate,
    db: Session = Depends(get_db),
):
    """Create a follow-up reminder for a lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        return {"code": 1002, "data": None, "message": f"Lead with id {lead_id} not found"}

    follow_up = FollowUp(
        lead_id=lead_id,
        scheduled_at=data.scheduled_at,
        note=data.note,
    )
    db.add(follow_up)
    db.commit()
    db.refresh(follow_up)
    return {
        "code": 0,
        "data": FollowUpResponse.model_validate(follow_up).model_dump(),
        "message": "success",
    }


@router.get("/leads/{lead_id}/follow-ups", response_model=dict)
def list_follow_ups(lead_id: int, db: Session = Depends(get_db)):
    """Get all follow-up records for a lead."""
    follow_ups = (
        db.query(FollowUp)
        .filter(FollowUp.lead_id == lead_id)
        .order_by(FollowUp.scheduled_at.desc())
        .all()
    )
    return {
        "code": 0,
        "data": [FollowUpResponse.model_validate(f).model_dump() for f in follow_ups],
        "message": "success",
    }


@router.patch("/follow-ups/{follow_up_id}", response_model=dict)
def update_follow_up(
    follow_up_id: int,
    data: FollowUpUpdate,
    db: Session = Depends(get_db),
):
    """Update a follow-up record (e.g., mark as completed)."""
    follow_up = db.query(FollowUp).filter(FollowUp.id == follow_up_id).first()
    if not follow_up:
        return {
            "code": 1002,
            "data": None,
            "message": f"Follow-up with id {follow_up_id} not found",
        }

    update_dict = data.model_dump(exclude_unset=True)

    # If marking as completed, set completed_at
    if update_dict.get("is_completed") is True and not follow_up.is_completed:
        update_dict["completed_at"] = datetime.utcnow()

    for key, value in update_dict.items():
        setattr(follow_up, key, value)

    db.commit()
    db.refresh(follow_up)
    return {
        "code": 0,
        "data": FollowUpResponse.model_validate(follow_up).model_dump(),
        "message": "success",
    }


@router.delete("/follow-ups/{follow_up_id}", response_model=dict)
def delete_follow_up(follow_up_id: int, db: Session = Depends(get_db)):
    """Delete a follow-up record by ID."""
    follow_up = db.query(FollowUp).filter(FollowUp.id == follow_up_id).first()
    if not follow_up:
        return {
            "code": 1002,
            "data": None,
            "message": f"Follow-up with id {follow_up_id} not found",
        }

    db.delete(follow_up)
    db.commit()
    return {"code": 0, "data": None, "message": "Follow-up deleted successfully"}
