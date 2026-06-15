"""Notifications API router — list, mark as read, unread count."""

import logging

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.notification import NotificationResponse, UnreadCountResponse
from app.services.notification_service import NotificationService

logger = logging.getLogger(__name__)

router = APIRouter()
notification_service = NotificationService()


@router.get("/notifications", response_model=dict)
def list_notifications(
    is_read: bool = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get paginated list of notifications with optional read filter."""
    items, total = notification_service.get_notifications(
        db=db,
        is_read=is_read,
        page=page,
        page_size=page_size,
    )
    return {
        "code": 0,
        "data": {
            "items": [NotificationResponse.model_validate(n).model_dump() for n in items],
            "total": total,
            "page": page,
            "page_size": page_size,
        },
        "message": "success",
    }


@router.patch("/notifications/{notification_id}/read", response_model=dict)
def mark_notification_read(notification_id: int, db: Session = Depends(get_db)):
    """Mark a notification as read."""
    try:
        notification = notification_service.mark_as_read(db=db, notification_id=notification_id)
        return {
            "code": 0,
            "data": NotificationResponse.model_validate(notification).model_dump(),
            "message": "success",
        }
    except ValueError as e:
        return {"code": 1002, "data": None, "message": str(e)}


@router.get("/notifications/unread-count", response_model=dict)
def get_unread_count(db: Session = Depends(get_db)):
    """Get the count of unread notifications."""
    count = notification_service.get_unread_count(db=db)
    return {
        "code": 0,
        "data": UnreadCountResponse(count=count).model_dump(),
        "message": "success",
    }
