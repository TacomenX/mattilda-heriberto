import uuid

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.students.models import Student, StudentStatus
from tests.factories import SchoolFactory, StudentFactory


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


@pytest.mark.asyncio
async def test_read_students(client: AsyncClient, student: Student):
    """
    Test reading students list.
    """
    response = await client.get("/api/v1/students")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert isinstance(data["items"], list)
    assert len(data["items"]) >= 1
    assert any(s["id"] == str(student.id) for s in data["items"])


@pytest.mark.asyncio
async def test_create_student(client: AsyncClient, school, auth_headers: dict):
    """
    Test creating a student.
    """
    student_data = {
        "school_id": str(school.id),
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "phone": "1234567890",
        "status": StudentStatus.ACTIVE.value,
    }
    response = await client.post(
        "/api/v1/students", json=student_data, headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["first_name"] == student_data["first_name"]
    assert data["school_id"] == student_data["school_id"]
    assert "id" in data


@pytest.mark.asyncio
async def test_read_student(client: AsyncClient, student: Student):
    """
    Test reading a specific student by ID.
    """
    response = await client.get(f"/api/v1/students/{student.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(student.id)
    assert data["first_name"] == student.first_name


@pytest.mark.asyncio
async def test_read_student_not_found(client: AsyncClient):
    """
    Test reading a non-existent student.
    """
    random_id = uuid.uuid4()
    response = await client.get(f"/api/v1/students/{random_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Student not found"


@pytest.mark.asyncio
async def test_update_student(
    client: AsyncClient, student: Student, auth_headers: dict
):
    """
    Test updating a student.
    """
    update_data = {"first_name": "Jane"}
    response = await client.patch(
        f"/api/v1/students/{student.id}", json=update_data, headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(student.id)
    assert data["first_name"] == "Jane"


@pytest.mark.asyncio
async def test_update_student_not_found(client: AsyncClient, auth_headers: dict):
    """
    Test updating a non-existent student.
    """
    random_id = uuid.uuid4()
    response = await client.patch(
        f"/api/v1/students/{random_id}",
        json={"first_name": "New Name"},
        headers=auth_headers,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_student(
    client: AsyncClient, student: Student, auth_headers: dict
):
    """
    Test deleting a student.
    """
    response = await client.delete(
        f"/api/v1/students/{student.id}", headers=auth_headers
    )
    assert response.status_code == 200

    # Verify it's gone
    get_response = await client.get(f"/api/v1/students/{student.id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_student_not_found(client: AsyncClient, auth_headers: dict):
    """
    Test deleting a non-existent student.
    """
    random_id = uuid.uuid4()
    response = await client.delete(
        f"/api/v1/students/{random_id}", headers=auth_headers
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_student_duplicate_email(
    client: AsyncClient, student: Student, school, auth_headers: dict
):
    """
    Test creating a student with a duplicate email.
    """
    student_data = {
        "school_id": str(school.id),
        "first_name": "Another",
        "last_name": "Student",
        "email": student.email,
        "phone": "555-5678",
        "status": StudentStatus.ACTIVE.value,
    }
    response = await client.post(
        "/api/v1/students", json=student_data, headers=auth_headers
    )
    assert response.status_code == 400
    assert (
        "a student with this email already exists" in response.json()["detail"].lower()
    )


@pytest.mark.asyncio
async def test_update_student_duplicate_email(
    client: AsyncClient, student: Student, school, auth_headers: dict
):
    """
    Test updating a student with a duplicate email from another student.
    """
    # Create another student first
    another_student_data = {
        "school_id": str(school.id),
        "first_name": "Another",
        "last_name": "Student",
        "email": "another.student@example.com",
        "phone": "555-5678",
        "status": StudentStatus.ACTIVE.value,
    }
    create_response = await client.post(
        "/api/v1/students", json=another_student_data, headers=auth_headers
    )
    assert create_response.status_code == 201
    another_student_id = create_response.json()["id"]

    # Try to update another_student with the email of the first student
    update_data = {"email": student.email}
    response = await client.patch(
        f"/api/v1/students/{another_student_id}", json=update_data, headers=auth_headers
    )
    assert response.status_code == 400
    assert (
        "a student with this email already exists" in response.json()["detail"].lower()
    )
