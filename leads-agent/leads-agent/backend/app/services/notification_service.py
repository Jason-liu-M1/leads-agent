"""Notification service — APScheduler-based notification logic for follow-up reminders."""

import logging
from datetime import datetime

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.follow_up import FollowUp
from app.models.notification import Notification

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for managing notifications based on follow-up schedules."""

    def check_due_follow_ups(self) -> list[Notification]:
        """Check for follow-ups that are due and create notifications.

        This method is called by the APScheduler job.

        Returns:
            List of newly created Notification objects.
        """
        db: Session = SessionLocal()
        try:
            now = datetime.utcnow()

            # Find follow-ups that are due but not completed and not yet notified
            due_follow_ups = (
                db.query(FollowUp)
                .filter(
                    FollowUp.scheduled_at <= now,
                    FollowUp.is_completed == False,
                )
                .all()
            )

            created_notifications: list[Notification] = []
            for follow_up in due_follow_ups:
                # Check if a notification already exists for this follow-up
                existing = (
                    db.query(Notification)
                    .filter(Notification.follow_up_id == follow_up.id)
                    .first()
                )
                if existing:
                    continue

                # Create notification
                notification = Notification(
                    lead_id=follow_up.lead_id,
                    follow_up_id=follow_up.id,
                    message=f"Follow-up reminder: {follow_up.note or 'Scheduled follow-up is due'}",
                    is_read=False,
                )
                db.add(notification)
                created_notifications.append(notification)

            db.commit()
            for n in created_notifications:
                db.refresh(n)

            return created_notifications

        except Exception as e:
            db.rollback()
            logger.error("Error checking due follow-ups: %s", str(e))
            return []
        finally:
            db.close()

    @staticmethod
    def get_notifications(
        db: Session,
        is_read: bool = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Notification], int]:
        """Get paginated list of notifications with optional read filter.

        Args:
            db: Database session.
            is_read: Optional filter by read status.
            page: Page number (1-based).
            page_size: Items per page.

        Returns:
            Tuple of (list of notifications, total count).
        """
        query = db.query(Notification)

        if is_read is not None:
            query = query.filter(Notification.is_read == is_read)

        total = query.count()
        offset = (page - 1) * page_size
        items = (
            query.order_by(Notification.created_at.desc())
            .offset(offset)
            .limit(page_size)
            .all()
        )

        return items, total

    @staticmethod
    def mark_as_read(db: Session, notification_id: int) -> Notification:
        """Mark a notification as read.

        Args:
            db: Database session.
            notification_id: The ID of the notification.

        Returns:
            The updated Notification object.

        Raises:
            ValueError: If the notification is not found.
        """
        notification = (
            db.query(Notification).filter(Notification.id == notification_id).first()
        )
        if not notification:
            raise ValueError(f"Notification with id {notification_id} not found")

        notification.is_read = True
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def get_unread_count(db: Session) -> int:
        """Get the count of unread notifications.

        Args:
            db: Database session.

        Returns:
            Number of unread notifications.
        """
        return db.query(Notification).filter(Notification.is_read == False).count()


def start_scheduler():
    """Start the APScheduler to periodically check for due follow-ups."""
    try:
        from apscheduler.schedulers.background import BackgroundScheduler

        scheduler = BackgroundScheduler()
        notification_service = NotificationService()

        # Check every 5 minutes
        scheduler.add_job(
            notification_service.check_due_follow_ups,
            "interval",
            minutes=5,
            id="check_follow_ups",
            replace_existing=True,
        )

        scheduler.start()
        logger.info("Notification scheduler started (checking every 5 minutes)")
        return scheduler

    except Exception as e:
        logger.error("Failed to start scheduler: %s", str(e))
        return None
