import uuid
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from app.modules.invoices.schemas import Invoice
from app.modules.payments.schemas import Payment


class AccountStatementSummary(BaseModel):
    total_invoiced: Decimal
    total_paid: Decimal
    current_balance: Decimal


class PageMeta(BaseModel):
    skip: int
    limit: int
    invoices_returned: int
    payments_returned: int


class AccountStatement(BaseModel):
    student_id: uuid.UUID
    school_id: Optional[uuid.UUID] = None
    summary: AccountStatementSummary
    invoices: List[Invoice]
    payments: List[Payment]

    model_config = ConfigDict(from_attributes=True)


class SchoolAccountStatement(BaseModel):
    school_id: uuid.UUID
    summary: AccountStatementSummary
    invoices: List[Invoice]
    payments: List[Payment]
    page: PageMeta

    model_config = ConfigDict(from_attributes=True)
