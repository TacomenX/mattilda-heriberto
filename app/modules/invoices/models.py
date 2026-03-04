import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, Index, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.mixins import FinancialEventMixin

if TYPE_CHECKING:
    from app.modules.schools.models import School
    from app.modules.students.models import Student


class Invoice(Base, FinancialEventMixin):
    __tablename__ = "invoices"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    invoice_number: Mapped[str] = mapped_column(
        String(100), nullable=False, unique=True
    )
    issue_date: Mapped[date] = mapped_column(Date, nullable=False)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), default=Decimal("0.00")
    )
    tax: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    school: Mapped["School"] = relationship("School", back_populates="invoices")
    student: Mapped["Student"] = relationship("Student", back_populates="invoices")

    __table_args__ = (
        Index(
            "ix_invoices_school_status_issue_date", "school_id", "status", "issue_date"
        ),
        Index(
            "ix_invoices_student_status_issue_date",
            "student_id",
            "status",
            "issue_date",
        ),
    )

    # -- FinancialEventMixin implementation ----------------------------------

    @property
    def event_date(self) -> date:
        return self.issue_date

    @property
    def amount(self) -> Decimal:
        return self.total
