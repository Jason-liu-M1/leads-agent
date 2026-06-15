"""Follow-up Pydantic schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class FollowUpCreate(BaseModel):
    """Schema for creating a follow-up reminder."""

    scheduled_at: datetime
    note: Optional[str] = None


class FollowUpUpdate(BaseModel):
    """Schema for updating a follow-up (e.g., mark completed)."""

    scheduled_at: Optional[datetime] = None
    note: Optional[str] = None
    is_completed: Optional[bool] = None


class FollowUpResponse(BaseModel):
    """Response schema for a follow-up record."""

    id: int
    lead_id: int
    scheduled_at: datetime
    note: Optional[str] = None
    is_completed: bool
    completed_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}
