import uuid
from decimal import Decimal
from typing import List, Optional, Tuple

from loguru import logger
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis import redis_client
from app.models.mixins import EventStatus
from app.modules.invoices.models import Invoice
from app.modules.payments.models import Payment


async def get_student_account_statement(
    db: AsyncSession, student_id: uuid.UUID, school_id: Optional[uuid.UUID] = None
) -> Tuple[List[Invoice], List[Payment]]:
    """
    Queries all ACTIVE invoices and payments for the student.
    Returns both lists.
    """
    # Query ACTIVE invoices
    invoice_stmt = select(Invoice).where(
        Invoice.student_id == student_id, Invoice.status == EventStatus.ACTIVE
    )
    if school_id:
        invoice_stmt = invoice_stmt.where(Invoice.school_id == school_id)

    result = await db.execute(invoice_stmt)
    invoices = list(result.scalars().all())

    # Query ACTIVE payments
    payment_stmt = select(Payment).where(
        Payment.student_id == student_id, Payment.status == EventStatus.ACTIVE
    )
    if school_id:
        payment_stmt = payment_stmt.where(Payment.school_id == school_id)

    result = await db.execute(payment_stmt)
    payments = list(result.scalars().all())

    return invoices, payments


async def get_school_invoice_total(
    db: AsyncSession,
    school_id: uuid.UUID,
    student_id: Optional[uuid.UUID] = None,
    status: EventStatus = EventStatus.ACTIVE,
) -> Decimal:
    """
    This functionallity is different from student invoice total
    because we are assuming schools will have significant more
    invoices and payments, therefore the in memory approach
    does not work here.
    """

    # Try cache first
    student_str = str(student_id) if student_id else "none"
    cache_key = f"account_stmt:totals:invoices:{school_id}:{student_str}:{status.value}"

    try:
        cached_val = await redis_client.get(cache_key)
        if cached_val is not None:
            return Decimal(cached_val)
    except Exception as e:
        logger.warning(f"Error reading from Redis for key {cache_key}: {e}")

    stmt = select(func.coalesce(func.sum(Invoice.total), 0)).where(
        Invoice.school_id == school_id, Invoice.status == status
    )
    if student_id:
        stmt = stmt.where(Invoice.student_id == student_id)

    result = await db.execute(stmt)
    total = Decimal(result.scalar_one())

    # Store in cache
    try:
        await redis_client.set(cache_key, str(total), expire=600)
    except Exception as e:
        logger.warning(f"Error writing to Redis for key {cache_key}: {e}")

    return total


async def get_school_payment_total(
    db: AsyncSession,
    school_id: uuid.UUID,
    student_id: Optional[uuid.UUID] = None,
    status: EventStatus = EventStatus.ACTIVE,
) -> Decimal:
    """SUM(Payment.amount) with filters"""
    # Try cache first
    student_str = str(student_id) if student_id else "none"
    cache_key = f"account_stmt:totals:payments:{school_id}:{student_str}:{status.value}"

    try:
        cached_val = await redis_client.get(cache_key)
        if cached_val is not None:
            return Decimal(cached_val)
    except Exception as e:
        logger.warning(f"Error reading from Redis for key {cache_key}: {e}")

    # Payment model has amount_field mapped to "amount" column
    stmt = select(func.coalesce(func.sum(Payment.amount_field), 0)).where(
        Payment.school_id == school_id, Payment.status == status
    )
    if student_id:
        stmt = stmt.where(Payment.student_id == student_id)

    result = await db.execute(stmt)
    total = Decimal(result.scalar_one())

    # Store in cache
    try:
        await redis_client.set(cache_key, str(total), expire=600)
    except Exception as e:
        logger.warning(f"Error writing to Redis for key {cache_key}: {e}")

    return total


async def list_school_invoices(
    db: AsyncSession,
    school_id: uuid.UUID,
    skip: int,
    limit: int,
    student_id: Optional[uuid.UUID] = None,
    status: EventStatus = EventStatus.ACTIVE,
) -> List[Invoice]:
    """Order by issue_date DESC, then created_at DESC for stable pagination"""
    stmt = (
        select(Invoice)
        .where(Invoice.school_id == school_id, Invoice.status == status)
        .order_by(Invoice.issue_date.desc(), Invoice.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    if student_id:
        stmt = stmt.where(Invoice.student_id == student_id)

    result = await db.execute(stmt)
    return list(result.scalars().all())


async def list_school_payments(
    db: AsyncSession,
    school_id: uuid.UUID,
    skip: int,
    limit: int,
    student_id: Optional[uuid.UUID] = None,
    status: EventStatus = EventStatus.ACTIVE,
) -> List[Payment]:
    """Order by payment_date DESC, then created_at DESC for stable pagination"""
    stmt = (
        select(Payment)
        .where(Payment.school_id == school_id, Payment.status == status)
        .order_by(Payment.payment_date.desc(), Payment.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    if student_id:
        stmt = stmt.where(Payment.student_id == student_id)

    result = await db.execute(stmt)
    return list(result.scalars().all())
