import uuid
from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.payments.models import Payment
from app.modules.payments.schemas import PaymentCreate, PaymentUpdate


async def get_payment(db: AsyncSession, payment_id: uuid.UUID) -> Optional[Payment]:
    result = await db.execute(select(Payment).where(Payment.id == payment_id))
    return result.scalars().first()


async def get_payments(
    db: AsyncSession, skip: int = 0, limit: int = 100
) -> Tuple[List[Payment], int]:
    total = await db.scalar(select(func.count()).select_from(Payment))
    result = await db.execute(select(Payment).offset(skip).limit(limit))
    return list(result.scalars().all()), total or 0


async def create_payment(db: AsyncSession, payment_in: PaymentCreate) -> Payment:
    db_payment = Payment(**payment_in.model_dump())
    db.add(db_payment)
    await db.commit()
    await db.refresh(db_payment)
    return db_payment


async def update_payment(
    db: AsyncSession, db_payment: Payment, payment_in: PaymentUpdate
) -> Payment:
    update_data = payment_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_payment, field, value)
    db.add(db_payment)
    await db.commit()
    await db.refresh(db_payment)
    return db_payment


async def delete_payment(db: AsyncSession, payment_id: uuid.UUID) -> Optional[Payment]:
    """
    Delete a payment.
    """
    db_payment = await get_payment(db, payment_id)
    if db_payment:
        await db.delete(db_payment)
        await db.commit()
    return db_payment
