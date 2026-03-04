from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.payments import crud, schemas
from app.modules.payments.models import PaymentMethod, PaymentStatus
from tests.factories import PaymentFactory, SchoolFactory, StudentFactory


@pytest.mark.asyncio
async def test_create_payment_crud(db_session: AsyncSession):
    school = SchoolFactory()
    db_session.add(school)
    await db_session.commit()
    await db_session.refresh(school)

    student = StudentFactory(school=school)
    db_session.add(student)
    await db_session.commit()
    await db_session.refresh(student)

    payment_in = schemas.PaymentCreate(
        school_id=school.id,
        student_id=student.id,
        amount=Decimal("100.50"),
        payment_date=date.today(),
        payment_method=PaymentMethod.TRANSFER,
        reference_number="REF123",
        payment_status=PaymentStatus.COMPLETED,
    )
    db_payment = await crud.create_payment(db=db_session, payment_in=payment_in)
    assert db_payment.amount == payment_in.amount
    assert db_payment.reference_number == "REF123"
    assert db_payment.id is not None


@pytest.mark.asyncio
async def test_get_payment_crud(db_session: AsyncSession):
    school = SchoolFactory()
    student = StudentFactory(school=school)
    payment = PaymentFactory(school=school, student=student)
    db_session.add_all([school, student, payment])
    await db_session.commit()
    await db_session.refresh(payment)

    db_payment = await crud.get_payment(db=db_session, payment_id=payment.id)
    assert db_payment is not None
    assert db_payment.id == payment.id
    assert db_payment.amount == payment.amount


@pytest.mark.asyncio
async def test_get_payments_crud(db_session: AsyncSession):
    school = SchoolFactory()
    student = StudentFactory(school=school)
    p1 = PaymentFactory(school=school, student=student)
    p2 = PaymentFactory(school=school, student=student)
    db_session.add_all([school, student, p1, p2])
    await db_session.commit()

    payments = await crud.get_payments(db=db_session)
    assert len(payments) >= 2


@pytest.mark.asyncio
async def test_update_payment_crud(db_session: AsyncSession):
    school = SchoolFactory()
    student = StudentFactory(school=school)
    payment = PaymentFactory(school=school, student=student)
    db_session.add_all([school, student, payment])
    await db_session.commit()
    await db_session.refresh(payment)

    new_amount = Decimal("200.00")
    payment_update = schemas.PaymentUpdate(amount=new_amount)
    updated_payment = await crud.update_payment(
        db=db_session, db_payment=payment, payment_in=payment_update
    )
    assert updated_payment.amount == new_amount
    assert updated_payment.id == payment.id


@pytest.mark.asyncio
async def test_delete_payment_crud(db_session: AsyncSession):
    school = SchoolFactory()
    student = StudentFactory(school=school)
    payment = PaymentFactory(school=school, student=student)
    db_session.add_all([school, student, payment])
    await db_session.commit()
    await db_session.refresh(payment)

    deleted_payment = await crud.delete_payment(db=db_session, payment_id=payment.id)
    assert deleted_payment is not None
    assert deleted_payment.id == payment.id

    db_payment = await crud.get_payment(db=db_session, payment_id=payment.id)
    assert db_payment is None
