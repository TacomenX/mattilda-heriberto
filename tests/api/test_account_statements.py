from datetime import date, timedelta
from decimal import Decimal

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.mixins import EventStatus
from tests.factories import (
    InvoiceFactory,
    PaymentFactory,
    SchoolFactory,
    StudentFactory,
)


@pytest.mark.asyncio
async def test_get_school_account_statement(
    client: AsyncClient,
    db_session: AsyncSession,
):
    # Setup
    school = SchoolFactory()
    student1 = StudentFactory(school=school)
    student2 = StudentFactory(school=school)
    db_session.add_all([school, student1, student2])
    await db_session.commit()

    today = date.today()
    yesterday = today - timedelta(days=1)

    # Student 1: 1 invoice (100), 1 payment (40)
    inv1 = InvoiceFactory(
        student=student1,
        school=school,
        total=Decimal("100.00"),
        issue_date=yesterday,
        status=EventStatus.ACTIVE,
    )
    pay1 = PaymentFactory(
        student=student1,
        school=school,
        amount=Decimal("40.00"),
        payment_date=today,
        status=EventStatus.ACTIVE,
    )

    # Student 2: 1 invoice (200), 1 payment (150)
    inv2 = InvoiceFactory(
        student=student2,
        school=school,
        total=Decimal("200.00"),
        issue_date=today,
        status=EventStatus.ACTIVE,
    )
    pay2 = PaymentFactory(
        student=student2,
        school=school,
        amount=Decimal("150.00"),
        payment_date=yesterday,
        status=EventStatus.ACTIVE,
    )

    # Cancelled records (should be ignored)
    inv_cancelled = InvoiceFactory(
        student=student1,
        school=school,
        total=Decimal("500.00"),
        status=EventStatus.CANCELLED,
    )
    pay_cancelled = PaymentFactory(
        student=student1,
        school=school,
        amount=Decimal("500.00"),
        status=EventStatus.CANCELLED,
    )

    db_session.add_all([inv1, inv2, pay1, pay2, inv_cancelled, pay_cancelled])
    await db_session.commit()

    # Execute
    response1 = await client.get(f"/api/v1/account-statements/schools/{school.id}")
    assert response1.status_code == 200
    data1 = response1.json()
    assert data1["summary"]["total_invoiced"] == "300.00"
    assert data1["summary"]["total_paid"] == "190.00"
    # Balance: 300 - 190 = -110
    assert data1["summary"]["current_balance"] == "-110.00"

    # Execute again to trigger cache collision if it exists
    response2 = await client.get(f"/api/v1/account-statements/schools/{school.id}")
    assert response2.status_code == 200
    data2 = response2.json()

    assert (
        data2["summary"]["total_paid"] == "190.00"
    ), f"Expected 190.00, got {data2['summary']['total_paid']}"
    assert data2["summary"]["current_balance"] == "-110.00"

    # Student filtering
    response_student = await client.get(
        f"/api/v1/account-statements/schools/{school.id}",
        params={"student_id": str(student1.id)},
    )
    assert response_student.status_code == 200
    data_s = response_student.json()
    assert data_s["summary"]["total_invoiced"] == "100.00"
    assert data_s["summary"]["total_paid"] == "40.00"


@pytest.mark.asyncio
async def test_get_account_statement(
    client: AsyncClient,
    db_session: AsyncSession,
):
    # Setup
    student = StudentFactory()
    school = student.school
    db_session.add(school)
    db_session.add(student)
    await db_session.commit()

    # Create 2 active invoices
    inv1 = InvoiceFactory(
        student=student,
        school=school,
        total=Decimal("100.00"),
        status=EventStatus.ACTIVE,
    )
    inv2 = InvoiceFactory(
        student=student,
        school=school,
        total=Decimal("50.00"),
        status=EventStatus.ACTIVE,
    )

    # Create 1 cancelled invoice (should be ignored)
    inv3 = InvoiceFactory(
        student=student,
        school=school,
        total=Decimal("200.00"),
        status=EventStatus.CANCELLED,
    )

    # Create 1 active payment
    pay1 = PaymentFactory(
        student=student,
        school=school,
        amount=Decimal("30.00"),
        status=EventStatus.ACTIVE,
    )

    # Create 1 cancelled payment (should be ignored)
    pay2 = PaymentFactory(
        student=student,
        school=school,
        amount=Decimal("1000.00"),
        status=EventStatus.CANCELLED,
    )

    db_session.add_all([inv1, inv2, inv3, pay1, pay2])
    await db_session.commit()

    # Execute
    response = await client.get(f"/api/v1/account-statements/student/{student.id}")

    # Assert
    assert response.status_code == 200
    data = response.json()

    assert data["student_id"] == str(student.id)
    assert data["summary"]["total_invoiced"] == "150.00"
    assert data["summary"]["total_paid"] == "30.00"
    # Balance: 150 - 30 = 120
    assert data["summary"]["current_balance"] == "-120.00"

    assert len(data["invoices"]) == 2
    assert len(data["payments"]) == 1


@pytest.mark.asyncio
async def test_get_account_statement_with_school_filter(
    client: AsyncClient,
    db_session: AsyncSession,
):
    # Setup
    student = StudentFactory()
    school1 = student.school
    school2 = SchoolFactory()
    db_session.add_all([school1, school2, student])
    await db_session.commit()

    # Invoice for school1
    inv1 = InvoiceFactory(student=student, school=school1, total=Decimal("100.00"))
    # Invoice for school2
    inv2 = InvoiceFactory(student=student, school=school2, total=Decimal("50.00"))

    db_session.add_all([inv1, inv2])
    await db_session.commit()

    # Execute filter by school1
    response = await client.get(
        f"/api/v1/account-statements/student/{student.id}",
        params={"school_id": str(school1.id)},
    )

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["summary"]["total_invoiced"] == "100.00"
    assert len(data["invoices"]) == 1
    assert data["invoices"][0]["school_id"] == str(school1.id)
