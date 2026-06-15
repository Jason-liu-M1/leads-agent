"""CRM service — customer CRUD, status management, and list filtering."""

import logging
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.lead import Lead

logger = logging.getLogger(__name__)

# Valid customer statuses and their allowed transitions
VALID_STATUSES = ["pending", "investigated", "contacted", "negotiating", "closed_won", "closed_lost"]

STATUS_TRANSITIONS = {
    "pending": ["investigated", "closed_lost"],
    "investigated": ["contacted", "closed_lost"],
    "contacted": ["negotiating", "closed_lost"],
    "negotiating": ["closed_won", "closed_lost"],
    "closed_won": [],
    "closed_lost": ["pending"],  # Allow re-activation
}


class CRMService:
    """Service for managing customer records and status transitions."""

    def get_customers(
        self,
        db: Session,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Lead], int]:
        """Get paginated list of customers with optional status filter.

        Args:
            db: Database session.
            status: Optional status filter.
            page: Page number (1-based).
            page_size: Items per page.

        Returns:
            Tuple of (list of leads, total count).
        """
        query = db.query(Lead)

        if status:
            query = query.filter(Lead.status == status)

        total = query.count()
        offset = (page - 1) * page_size
        items = query.order_by(Lead.updated_at.desc()).offset(offset).limit(page_size).all()

        return items, total

    def update_customer_status(self, db: Session, lead_id: int, new_status: str) -> Lead:
        """Update a customer's status with transition validation.

        Args:
            db: Database session.
            lead_id: The ID of the lead/customer.
            new_status: The new status to set.

        Returns:
            The updated Lead object.

        Raises:
            ValueError: If the lead is not found or the transition is invalid.
        """
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            raise ValueError(f"Lead with id {lead_id} not found")

        if new_status not in VALID_STATUSES:
            raise ValueError(f"Invalid status: {new_status}. Valid statuses: {VALID_STATUSES}")

        current_status = lead.status
        allowed = STATUS_TRANSITIONS.get(current_status, [])
        if new_status not in allowed and current_status != new_status:
            raise ValueError(
                f"Cannot transition from '{current_status}' to '{new_status}'. "
                f"Allowed transitions: {allowed}"
            )

        lead.status = new_status
        db.commit()
        db.refresh(lead)
        return lead
