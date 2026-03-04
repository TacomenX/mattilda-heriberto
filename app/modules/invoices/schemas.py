import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.mixins import EventStatus
from app.schemas.pagination import PaginatedResponse


class InvoiceBase(BaseModel):
    school_id: uuid.UUID
    student_id: uuid.UUID
    invoice_number: str
    issue_date: date
    due_date: date
    subtotal: Decimal
    discount_amount: Decimal = Decimal("0.00")
    tax: Decimal = Decimal("0.00")
    total: Decimal
    status: EventStatus = EventStatus.ACTIVE
    description: Optional[str] = None


class InvoiceCreate(InvoiceBase):
    pass


class InvoiceUpdate(BaseModel):
    school_id: Optional[uuid.UUID] = None
    student_id: Optional[uuid.UUID] = None
    invoice_number: Optional[str] = None
    issue_date: Optional[date] = None
    due_date: Optional[date] = None
    subtotal: Optional[Decimal] = None
    discount_amount: Optional[Decimal] = None
    tax: Optional[Decimal] = None
    total: Optional[Decimal] = None
    status: Optional[EventStatus] = None
    description: Optional[str] = None


class InvoiceInDBBase(InvoiceBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Invoice(InvoiceInDBBase):
    pass


class InvoicePagination(PaginatedResponse[Invoice]):
    pass
