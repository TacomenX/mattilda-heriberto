# Authentication with JWT for Mattilda API

This project implements JWT-based (JSON Web Token) authentication for the Mattilda API. Security is based on the `python-jose` library for token management and `passlib` (with `bcrypt`) for password hashing.

## How it Works

The authentication system is designed to secure write operations (POST, PUT, PATCH, DELETE) while keeping GET endpoints public.

1.  **Security Core**: The `app/core/security.py` module handles password hashing, verification, and JWT token generation/validation.
2.  **Configuration**: Key settings like `SECRET_KEY` and `ALGORITHM` are managed in `app/core/config.py` and can be customized via the `.env` file.
3.  **Auth Module**: The `app/modules/auth/` module provides the endpoint and service logic for user login.
4.  **Dependency Injection**: FastAPI's `Depends` system is used to inject `get_current_user` into protected routes.

## Using the API

### 1. Login to get a token

To access protected endpoints, you first need to obtain an access token by sending your credentials to the login endpoint.

**Endpoint**: `POST /api/v1/auth/login`

**Request Body**:
```json
{
  "email": "admin@mattilda.com",
  "password": "mattilda123"
}
```

**Response**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 2. Accessing Protected Endpoints

For any write operation (e.g., creating a new student or updating an invoice), you must include the access token in the `Authorization` header as a Bearer token.

**Header Format**:
`Authorization: Bearer <your_access_token>`

**Example with curl**:
```bash
curl -X POST "http://localhost:8000/api/v1/students" \
     -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
     -H "Content-Type: application/json" \
     -d '{
           "school_id": "...",
           "first_name": "John",
           "last_name": "Doe",
           "email": "john.doe@example.com",
           "status": "ACTIVE"
         }'
```

## Security Model

### Public Endpoints (GET)
All GET endpoints are public and do not require an Authorization header:
- `GET /api/v1/schools`
- `GET /api/v1/students`
- `GET /api/v1/invoices`
- `GET /api/v1/payments`
- `GET /api/v1/account-statements`
- `GET /api/v1/health`

### Protected Endpoints (POST, PUT, PATCH, DELETE)
All endpoints that modify data require authentication:
- `POST /api/v1/schools`, `PATCH /api/v1/schools/{id}`, `DELETE /api/v1/schools/{id}`
- `POST /api/v1/students`, `PATCH /api/v1/students/{id}`, `DELETE /api/v1/students/{id}`
- `POST /api/v1/invoices`, `PATCH /api/v1/invoices/{id}`, `DELETE /api/v1/invoices/{id}`
- `POST /api/v1/payments`, `PATCH /api/v1/payments/{id}`, `DELETE /api/v1/payments/{id}`

## Demo Credentials

For demonstration purposes, the following credentials are hardcoded in `app/modules/auth/service.py`:

- **Email**: `admin@mattilda.com`
- **Password**: `mattilda123`

The test suite includes a fixture called `auth_headers` in `tests/conftest.py` that automatically generates tokens for testing protected endpoints.

Please note that this is just a mock of a more robust authentication.
