import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    """
    Test successful login.
    """
    login_data = {"username": "admin@mattilda.com", "password": "mattilda123"}
    response = await client.post("/api/v1/auth/login", data=login_data)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient):
    """
    Test login with invalid credentials.
    """
    login_data = {"username": "admin@mattilda.com", "password": "wrongpassword"}
    response = await client.post("/api/v1/auth/login", data=login_data)
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


@pytest.mark.asyncio
async def test_unauthorized_access(client: AsyncClient):
    """
    Test unauthorized access to protected endpoint.
    """
    school_data = {
        "name": "Unauthorized School",
        "address": "123 Test St",
        "email": "unauth@school.com",
        "phone": "555-1234",
    }
    # No Authorization header
    response = await client.post("/api/v1/schools", json=school_data)
    assert response.status_code == 401
