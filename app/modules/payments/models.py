import enum
import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, Enum, Index, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.mixins import FinancialEventMixin

if TYPE_CHECKING:
    from app.modules.schools.models import School
    from app.modules.students.models import Student


class PaymentMethod(enum.Enum):
    CASH = "cash"
    CARD = "card"
    TRANSFER = "transfer"
    OTHER = "other"


class PaymentStatus(enum.Enum):
    COMPLETED = "COMPLETED"
    PENDING = "PENDING"
    FAILED = "FAILED"
    REVERSED = "REVERSED"


class Payment(Base, FinancialEventMixin):
    __tablename__ = "payments"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    payment_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    payment_method: Mapped[PaymentMethod] = mapped_column(
        Enum(PaymentMethod), nullable=False
    )
    reference_number: Mapped[str | None] = mapped_column(
        String(100), unique=True, nullable=True
    )
    payment_status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False
    )

    # amount field
    amount_field: Mapped[Decimal] = mapped_column(
        "amount", Numeric(12, 2), nullable=False
    )

    school: Mapped["School"] = relationship("School", back_populates="payments")
    student: Mapped["Student"] = relationship("Student", back_populates="payments")

    __table_args__ = (
        CheckConstraint("amount > 0", name="payment_amount_positive"),
        Index(
            "ix_payments_school_status_payment_date",
            "school_id",
            "status",
            "payment_date",
        ),
        Index(
            "ix_payments_student_status_payment_date",
            "student_id",
            "status",
            "payment_date",
        ),
    )

    # -- FinancialEventMixin implementation ----------------------------------

    @property
    def event_date(self) -> date:
        return self.payment_date

    @property
    def amount(self) -> Decimal:
        return self.amount_field

    @amount.setter
    def amount(self, value: Decimal) -> None:
        self.amount_field = value
