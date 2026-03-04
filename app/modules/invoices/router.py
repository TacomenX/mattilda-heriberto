import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.db.session import get_db
from app.modules.invoices import crud, schemas

router = APIRouter()


@router.get("", response_model=schemas.InvoicePagination)
async def read_invoices(
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
):
    invoices, total = await crud.get_invoices(db, skip=skip, limit=limit)
    return schemas.InvoicePagination(
        items=invoices, total=total, skip=skip, limit=limit
    )


@router.post("", response_model=schemas.Invoice, status_code=status.HTTP_201_CREATED)
async def create_invoice(
    *,
    db: AsyncSession = Depends(get_db),
    invoice_in: schemas.InvoiceCreate,
    current_user: str = Depends(get_current_user),
):
    return await crud.create_invoice(db=db, invoice_in=invoice_in)


@router.get("/{invoice_id}", response_model=schemas.Invoice)
async def read_invoice(*, db: AsyncSession = Depends(get_db), invoice_id: uuid.UUID):
    db_invoice = await crud.get_invoice(db=db, invoice_id=invoice_id)
    if not db_invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return db_invoice


@router.patch("/{invoice_id}", response_model=schemas.Invoice)
async def update_invoice(
    *,
    db: AsyncSession = Depends(get_db),
    invoice_id: uuid.UUID,
    invoice_in: schemas.InvoiceUpdate,
    current_user: str = Depends(get_current_user),
):
    db_invoice = await crud.get_invoice(db=db, invoice_id=invoice_id)
    if not db_invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return await crud.update_invoice(
        db=db, db_invoice=db_invoice, invoice_in=invoice_in
    )


@router.delete("/{invoice_id}", response_model=schemas.Invoice)
async def delete_invoice(
    *,
    db: AsyncSession = Depends(get_db),
    invoice_id: uuid.UUID,
    current_user: str = Depends(get_current_user),
):
    db_invoice = await crud.get_invoice(db=db, invoice_id=invoice_id)
    if not db_invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return await crud.delete_invoice(db=db, invoice_id=invoice_id)
