import uuid
from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.invoices.models import Invoice
from app.modules.invoices.schemas import InvoiceCreate, InvoiceUpdate


async def get_invoice(db: AsyncSession, invoice_id: uuid.UUID) -> Optional[Invoice]:
    result = await db.execute(select(Invoice).where(Invoice.id == invoice_id))
    return result.scalars().first()


async def get_invoices(
    db: AsyncSession, skip: int = 0, limit: int = 100
) -> Tuple[List[Invoice], int]:
    total = await db.scalar(select(func.count()).select_from(Invoice))
    result = await db.execute(select(Invoice).offset(skip).limit(limit))
    return list(result.scalars().all()), total or 0


async def create_invoice(db: AsyncSession, invoice_in: InvoiceCreate) -> Invoice:
    db_invoice = Invoice(**invoice_in.model_dump())
    db.add(db_invoice)
    await db.commit()
    await db.refresh(db_invoice)
    return db_invoice


async def update_invoice(
    db: AsyncSession, db_invoice: Invoice, invoice_in: InvoiceUpdate
) -> Invoice:
    update_data = invoice_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_invoice, field, value)
    db.add(db_invoice)
    await db.commit()
    await db.refresh(db_invoice)
    return db_invoice


async def delete_invoice(db: AsyncSession, invoice_id: uuid.UUID) -> Optional[Invoice]:
    db_invoice = await get_invoice(db, invoice_id)
    if db_invoice:
        await db.delete(db_invoice)
        await db.commit()
    return db_invoice
