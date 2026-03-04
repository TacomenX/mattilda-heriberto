import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.mixins import EventStatus
from app.modules.payments.models import PaymentMethod, PaymentStatus
from app.schemas.pagination import PaginatedResponse


class PaymentBase(BaseModel):
    school_id: uuid.UUID
    student_id: uuid.UUID
    amount: Decimal
    payment_date: date
    payment_method: PaymentMethod
    reference_number: Optional[str] = None
    payment_status: PaymentStatus = PaymentStatus.PENDING
    status: EventStatus = EventStatus.ACTIVE


class PaymentCreate(PaymentBase):
    pass


class PaymentUpdate(BaseModel):
    school_id: Optional[uuid.UUID] = None
    student_id: Optional[uuid.UUID] = None
    amount: Optional[Decimal] = None
    payment_date: Optional[date] = None
    payment_method: Optional[PaymentMethod] = None
    reference_number: Optional[str] = None
    payment_status: Optional[PaymentStatus] = None
    status: Optional[EventStatus] = None


class PaymentInDBBase(PaymentBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Payment(PaymentInDBBase):
    pass


class PaymentPagination(PaginatedResponse[Payment]):
    pass
