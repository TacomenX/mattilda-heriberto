import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.mixins import EventStatus
from app.modules.account_statements import crud, schemas


async def get_school_account_statement(
    db: AsyncSession,
    school_id: uuid.UUID,
    skip: int,
    limit: int,
    student_id: Optional[uuid.UUID] = None,
    status: EventStatus = EventStatus.ACTIVE,
) -> schemas.SchoolAccountStatement:
    """
    Orchestrates fetching totals and paginated records for a school account statement.
    """
    # 1. Fetch totals
    total_invoiced = await crud.get_school_invoice_total(
        db, school_id, student_id, status
    )
    total_paid = await crud.get_school_payment_total(db, school_id, student_id, status)

    # 2. Compute current balance
    # Balance = total_invoiced - total_paid
    current_balance = total_paid - total_invoiced

    summary = schemas.AccountStatementSummary(
        total_invoiced=total_invoiced,
        total_paid=total_paid,
        current_balance=current_balance,
    )

    # 3. Fetch paginated invoices and payments
    invoices = await crud.list_school_invoices(
        db, school_id, skip, limit, student_id, status
    )
    payments = await crud.list_school_payments(
        db, school_id, skip, limit, student_id, status
    )

    page = schemas.PageMeta(
        skip=skip,
        limit=limit,
        invoices_returned=len(invoices),
        payments_returned=len(payments),
    )

    return schemas.SchoolAccountStatement(
        school_id=school_id,
        summary=summary,
        invoices=invoices,
        payments=payments,
        page=page,
    )
