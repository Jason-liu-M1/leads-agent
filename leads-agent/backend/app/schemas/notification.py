"""Notification Pydantic schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    """Response schema for a notification."""

    id: int
    lead_id: Optional[int] = None
    follow_up_id: Optional[int] = None
    message: str
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UnreadCountResponse(BaseModel):
    """Response for unread notification count."""

    count: int
