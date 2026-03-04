import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.db.session import get_db
from app.modules.payments import crud, schemas

router = APIRouter()


@router.get("", response_model=schemas.PaymentPagination)
async def read_payments(
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
):
    payments, total = await crud.get_payments(db, skip=skip, limit=limit)
    return schemas.PaymentPagination(
        items=payments, total=total, skip=skip, limit=limit
    )


@router.post("", response_model=schemas.Payment, status_code=status.HTTP_201_CREATED)
async def create_payment(
    *,
    db: AsyncSession = Depends(get_db),
    payment_in: schemas.PaymentCreate,
    current_user: str = Depends(get_current_user),
):
    return await crud.create_payment(db=db, payment_in=payment_in)


@router.get("/{payment_id}", response_model=schemas.Payment)
async def read_payment(*, db: AsyncSession = Depends(get_db), payment_id: uuid.UUID):
    db_payment = await crud.get_payment(db=db, payment_id=payment_id)
    if not db_payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return db_payment


@router.patch("/{payment_id}", response_model=schemas.Payment)
async def update_payment(
    *,
    db: AsyncSession = Depends(get_db),
    payment_id: uuid.UUID,
    payment_in: schemas.PaymentUpdate,
    current_user: str = Depends(get_current_user),
):
    db_payment = await crud.get_payment(db=db, payment_id=payment_id)
    if not db_payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return await crud.update_payment(
        db=db, db_payment=db_payment, payment_in=payment_in
    )


@router.delete("/{payment_id}", response_model=schemas.Payment)
async def delete_payment(
    *,
    db: AsyncSession = Depends(get_db),
    payment_id: uuid.UUID,
    current_user: str = Depends(get_current_user),
):
    db_payment = await crud.get_payment(db=db, payment_id=payment_id)
    if not db_payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return await crud.delete_payment(db=db, payment_id=payment_id)
