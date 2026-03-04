import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from enum import Enum

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column


class EventStatus(str, Enum):
    """Lifecycle status of a financial event."""

    ACTIVE = "active"
    CANCELLED = "cancelled"
    VOIDED = "voided"
    PENDING = "pending"


class FinancialEventMixin:
    """
    Mixin for financial events that affect student-school balances.

    Concrete models must:
      - Implement the abstract properties: `event_date`, `amount`
      - Declare their own `student` and `school` relationships with proper back_populates
    """

    student_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("students.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    school_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("schools.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    status: Mapped[EventStatus] = mapped_column(
        default=EventStatus.ACTIVE,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # -- Abstract interface --------------------------------------------------
    # Subclasses must implement these. Relationships are intentionally excluded
    # from this mixin; each concrete model declares its own student/school
    # relationships with the correct back_populates name.

    @property
    def event_date(self) -> date:
        """The date this financial event occurred."""
        raise NotImplementedError(f"{type(self).__name__} must implement `event_date`")

    @property
    def amount(self) -> Decimal:
        """The absolute (unsigned) monetary amount of this event."""
        raise NotImplementedError(f"{type(self).__name__} must implement `amount`")
