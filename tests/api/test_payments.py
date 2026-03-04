from datetime import date

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.payments.models import Payment
from tests.factories import PaymentFactory, SchoolFactory, StudentFactory


@pytest_asyncio.fixture
async def school(db_session: AsyncSession):
    school = SchoolFactory()
    db_session.add(school)
    await db_session.commit()
    await db_session.refresh(school)
    return school


@pytest_asyncio.fixture
async def student(db_session: AsyncSession, school):
    student = StudentFactory(school=school)
    db_session.add(student)
    await db_session.commit()
    await db_session.refresh(student)
    return student


@pytest_asyncio.fixture
async def payment(db_session: AsyncSession, school, student):
    payment = PaymentFactory(school=school, student=student)
    db_session.add(payment)
    await db_session.commit()
    await db_session.refresh(payment)
    return payment


@pytest.mark.asyncio
async def test_create_payment(client: AsyncClient, school, student, auth_headers: dict):
    """
    Test creating a payment.
    """
    payment_data = {
        "school_id": str(school.id),
        "student_id": str(student.id),
        "amount": "150.00",
        "payment_date": str(date.today()),
        "payment_method": "card",
        "reference_number": "REF-API-123",
        "payment_status": "COMPLETED",
    }
    response = await client.post(
        "/api/v1/payments", json=payment_data, headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["amount"] == "150.00"
    assert data["reference_number"] == "REF-API-123"
    assert "id" in data


@pytest.mark.asyncio
async def test_read_payment(client: AsyncClient, payment: Payment):
    """
    Test reading a specific payment by ID.
    """
    payment_id = payment.id
    response = await client.get(f"/api/v1/payments/{payment_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(payment_id)
    assert data["amount"] == f"{payment.amount:.2f}"


@pytest.mark.asyncio
async def test_read_payments(client: AsyncClient, payment: Payment):
    """
    Test reading all payments.
    """
    response = await client.get("/api/v1/payments")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert isinstance(data["items"], list)
    assert len(data["items"]) >= 1


@pytest.mark.asyncio
async def test_update_payment(
    client: AsyncClient, payment: Payment, auth_headers: dict
):
    """
    Test updating a payment.
    """
    payment_id = payment.id
    update_data = {"amount": "250.00", "payment_status": "FAILED"}
    response = await client.patch(
        f"/api/v1/payments/{payment_id}", json=update_data, headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["amount"] == "250.00"
    assert data["payment_status"] == "FAILED"


@pytest.mark.asyncio
async def test_delete_payment(
    client: AsyncClient, payment: Payment, auth_headers: dict
):
    """
    Test deleting a payment.
    """
    payment_id = payment.id
    response = await client.delete(
        f"/api/v1/payments/{payment_id}", headers=auth_headers
    )
    assert response.status_code == 200

    get_response = await client.get(f"/api/v1/payments/{payment_id}")
    assert get_response.status_code == 404
