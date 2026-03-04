import uuid

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.schools.models import School
from tests.factories import SchoolFactory


@pytest_asyncio.fixture
async def school(db_session: AsyncSession):
    school = SchoolFactory()
    db_session.add(school)
    await db_session.commit()
    await db_session.refresh(school)
    return school


@pytest.mark.asyncio
async def test_create_school(client: AsyncClient, auth_headers: dict):
    """
    Test creating a school.
    """
    school_data = {
        "name": "Test School",
        "address": "123 Test St",
        "email": "test@school.com",
        "phone": "555-1234",
    }
    response = await client.post(
        "/api/v1/schools", json=school_data, headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == school_data["name"]
    assert "id" in data


@pytest.mark.asyncio
async def test_read_school_not_found(client: AsyncClient):
    """
    Test reading a non-existent school.
    """
    random_id = uuid.uuid4()
    response = await client.get(f"/api/v1/schools/{random_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "School not found"


@pytest.mark.asyncio
async def test_read_school(client: AsyncClient, school: School):
    """
    Test reading a specific school by ID.
    """
    school_id = school.id

    # Now read it
    response = await client.get(f"/api/v1/schools/{school_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(school_id)
    assert data["name"] == school.name


@pytest.mark.asyncio
async def test_update_school(client: AsyncClient, school: School, auth_headers: dict):
    """
    Test updating a school.
    """
    school_id = school.id

    # Update it
    new_school = SchoolFactory.build()
    update_data = {"name": new_school.name}
    response = await client.patch(
        f"/api/v1/schools/{school_id}", json=update_data, headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(school_id)
    assert data["name"] == new_school.name


@pytest.mark.asyncio
async def test_update_school_not_found(client: AsyncClient, auth_headers: dict):
    """
    Test updating a non-existent school.
    """
    random_id = uuid.uuid4()
    response = await client.patch(
        f"/api/v1/schools/{random_id}", json={"name": "New Name"}, headers=auth_headers
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_school(client: AsyncClient, school: School, auth_headers: dict):
    """
    Test deleting a school.
    """
    school_id = school.id

    # Delete it
    response = await client.delete(f"/api/v1/schools/{school_id}", headers=auth_headers)
    assert response.status_code == 200

    # Verify it's gone
    get_response = await client.get(f"/api/v1/schools/{school_id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_school_not_found(client: AsyncClient, auth_headers: dict):
    """
    Test deleting a non-existent school.
    """
    random_id = uuid.uuid4()
    response = await client.delete(f"/api/v1/schools/{random_id}", headers=auth_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_school_duplicate_email(
    client: AsyncClient, school: School, auth_headers: dict
):
    """
    Test creating a school with a duplicate email.
    """
    school_data = {
        "name": "Another School",
        "address": "456 Test St",
        "email": school.email,
        "phone": "555-5678",
    }
    response = await client.post(
        "/api/v1/schools", json=school_data, headers=auth_headers
    )
    assert response.status_code == 400
    assert (
        "a school with this email already exists" in response.json()["detail"].lower()
    )


@pytest.mark.asyncio
async def test_update_school_duplicate_email(
    client: AsyncClient, school: School, auth_headers: dict
):
    """
    Test updating a school with a duplicate email from another school.
    """
    # Create another school first
    another_school_data = {
        "name": "Another School",
        "address": "456 Test St",
        "email": "another@school.com",
        "phone": "555-5678",
    }
    create_response = await client.post(
        "/api/v1/schools", json=another_school_data, headers=auth_headers
    )
    assert create_response.status_code == 201
    another_school_id = create_response.json()["id"]

    # Try to update another_school with the email of the first school
    update_data = {"email": school.email}
    response = await client.patch(
        f"/api/v1/schools/{another_school_id}", json=update_data, headers=auth_headers
    )
    assert response.status_code == 400
    assert (
        "a school with this email already exists" in response.json()["detail"].lower()
    )


@pytest.mark.asyncio
async def test_update_school_same_email(
    client: AsyncClient, school: School, auth_headers: dict
):
    """
    Test updating a school with its own email (should be allowed).
    """
    school_id = school.id
    update_data = {"email": school.email}
    response = await client.patch(
        f"/api/v1/schools/{school_id}", json=update_data, headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == school.email


@pytest.mark.asyncio
async def test_read_schools(client: AsyncClient, school: School):
    """
    Test reading schools list.
    """
    response = await client.get("/api/v1/schools")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert isinstance(data["items"], list)
    assert len(data["items"]) >= 1
    assert any(s["id"] == str(school.id) for s in data["items"])
