import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.mixins import EventStatus
from app.modules.account_statements import crud, schemas, service

router = APIRouter()


@router.get("/student/{student_id}", response_model=schemas.AccountStatement)
async def get_account_statement(
    student_id: uuid.UUID,
    school_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db),
):
    invoices, payments = await crud.get_student_account_statement(
        db, student_id=student_id, school_id=school_id
    )

    total_invoiced = sum(invoice.amount for invoice in invoices)
    total_paid = sum(payment.amount for payment in payments)
    current_balance = total_paid - total_invoiced

    summary = schemas.AccountStatementSummary(
        total_invoiced=total_invoiced,
        total_paid=total_paid,
        current_balance=current_balance,
    )

    return schemas.AccountStatement(
        student_id=student_id,
        school_id=school_id,
        summary=summary,
        invoices=invoices,
        payments=payments,
    )


@router.get(
    "/schools/{school_id}",
    response_model=schemas.SchoolAccountStatement,
    summary="Get school account statement",
)
async def get_school_account_statement(
    school_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    student_id: Optional[uuid.UUID] = None,
    status: EventStatus = EventStatus.ACTIVE,
    db: AsyncSession = Depends(get_db),
):
    """
    Returns a school's account statement including summary totals
    and paginated lists of invoices and payments.
    """
    return await service.get_school_account_statement(
        db=db,
        school_id=school_id,
        skip=skip,
        limit=limit,
        student_id=student_id,
        status=status,
    )
