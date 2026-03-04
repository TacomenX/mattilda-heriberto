import uuid

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.invoices.models import Invoice
from tests.factories import InvoiceFactory, SchoolFactory, StudentFactory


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
async def invoice(db_session: AsyncSession, school, student):
    invoice = InvoiceFactory(school=school, student=student)
    db_session.add(invoice)
    await db_session.commit()
    await db_session.refresh(invoice)
    return invoice


@pytest.mark.asyncio
async def test_read_invoices(client: AsyncClient, invoice: Invoice):
    """
    Test reading invoices list.
    """
    response = await client.get("/api/v1/invoices")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert isinstance(data["items"], list)
    assert len(data["items"]) >= 1
    assert any(i["id"] == str(invoice.id) for i in data["items"])


@pytest.mark.asyncio
async def test_create_invoice(client: AsyncClient, school, student, auth_headers: dict):
    """
    Test creating an invoice.
    """
    invoice_data = {
        "school_id": str(school.id),
        "student_id": str(student.id),
        "invoice_number": f"INV-TEST-{uuid.uuid4().hex[:6]}",
        "issue_date": "2023-01-01",
        "due_date": "2023-02-01",
        "subtotal": "100.00",
        "discount_amount": "0.00",
        "tax": "16.00",
        "total": "116.00",
        "status": "active",
        "description": "Test invoice",
    }
    response = await client.post(
        "/api/v1/invoices", json=invoice_data, headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["invoice_number"] == invoice_data["invoice_number"]
    assert data["school_id"] == invoice_data["school_id"]
    assert "id" in data


@pytest.mark.asyncio
async def test_read_invoice(client: AsyncClient, invoice: Invoice):
    """
    Test reading a specific invoice by ID.
    """
    response = await client.get(f"/api/v1/invoices/{invoice.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(invoice.id)
    assert data["invoice_number"] == invoice.invoice_number


@pytest.mark.asyncio
async def test_read_invoice_not_found(client: AsyncClient):
    """
    Test reading a non-existent invoice.
    """
    random_id = uuid.uuid4()
    response = await client.get(f"/api/v1/invoices/{random_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Invoice not found"


@pytest.mark.asyncio
async def test_update_invoice(
    client: AsyncClient, invoice: Invoice, auth_headers: dict
):
    """
    Test updating an invoice.
    """
    update_data = {"description": "Updated description"}
    response = await client.patch(
        f"/api/v1/invoices/{invoice.id}", json=update_data, headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(invoice.id)
    assert data["description"] == "Updated description"


@pytest.mark.asyncio
async def test_update_invoice_not_found(client: AsyncClient, auth_headers: dict):
    """
    Test updating a non-existent invoice.
    """
    random_id = uuid.uuid4()
    response = await client.patch(
        f"/api/v1/invoices/{random_id}",
        json={"description": "New description"},
        headers=auth_headers,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_invoice(
    client: AsyncClient, invoice: Invoice, auth_headers: dict
):
    """
    Test deleting an invoice.
    """
    response = await client.delete(
        f"/api/v1/invoices/{invoice.id}", headers=auth_headers
    )
    assert response.status_code == 200

    # Verify it's gone
    get_response = await client.get(f"/api/v1/invoices/{invoice.id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_invoice_not_found(client: AsyncClient, auth_headers: dict):
    """
    Test deleting a non-existent invoice.
    """
    random_id = uuid.uuid4()
    response = await client.delete(
        f"/api/v1/invoices/{random_id}", headers=auth_headers
    )
    assert response.status_code == 404
