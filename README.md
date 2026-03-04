# Mattilda Backend

Take Home Challenge for Heriberto Prado.

A FastAPI backend for managing school financial operations, including students, schools, and invoices.

## Tech Stack
- **Language:** Python 3.12
- **Framework:** FastAPI
- **Database:** PostgreSQL
- **Cache/Queue:** Redis
- **ORM:** SQLAlchemy 2.x
- **Migrations:** Alembic
- **Dependency Management:** Poetry
- **Containerization:** Docker + Docker Compose
- **Quality Tools:** Pytest, Ruff, Mypy, Black, Isort, Loguru

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Python 3.12+ (optional, for local development)
- Poetry (optional, for local development)

### Running with Docker (Recommended)
The project includes a `Makefile` for common operations.

0. Make a copy of the .env.example file provided and name it .env

1. Build and start the services:
   ```bash
   cp .env.example .env
    #edit .env as needed
   make build
   make up
   make seed # Makes initial data for easy testing
   ```
   This will start the backend and database containers.

2. The API will be available at `http://localhost:8000/api/v1`
3. OpenAPI documentation: `http://localhost:8000/docs`
4. Account Statements Visualization (Frontend): `http://localhost:8000/static/account_statements.html`
5. Health check: `http://localhost:8000/health`

### Available Commands (via Makefile)
- `make up`: Start containers in detached mode.
- `make down`: Stop and remove containers.
- `make build`: Build Docker images.
- `make restart`: Restart containers.
- `make logs`: View container logs.
- `make test`: Run tests using Pytest inside the container.
- `make lint`: Run linters (Ruff, Mypy).
- `make format`: Format code (Black, Isort).
- `make migrate`: Run database migrations.
- `make revision msg="your message"`: Create a new migration revision.
- `make shell`: Open a shell in the backend container.

## Project Structure
The project follows a modular architecture:
- `app/`: Main application code.
  - `core/`: Core configuration, settings, and security.
  - `db/`: Database session management.
  - `modules/`: Feature-based modules (Domain logic and Routing).
    - `auth/`: Authentication and JWT management (schemas, service, router).
    - `schools/`: School management (models, schemas, crud, router).
    - `students/`: Student management (models, schemas, crud, router).
    - `invoices/`: Invoice management (models, schemas, crud, router).
    - `payments/`: Payment management (models, schemas, crud, router).
    - `account_statements/`: Account statement generation and logic (schemas, crud, service, router).
    - `health/`: Health check (router).
  - `api/v1/router.py`: Centralized API routing.
  - `main.py`: Application entry point and lifespan configuration.
- `static/`: Static files for web visualization.
  - `account_statements.html`: A simple vanilla JS interface to view account statements.
- `alembic/`: Database migrations.
- `tests/`: Application tests organized by API and module.

## API Endpoints
The following resource endpoints are available under `/api/v1`:
- `/health`: API health status and connectivity checks (DB and Redis).
- `/auth`: Login and token generation.
- `/schools`: School management (CRUD operations).
- `/students`: Student management (CRUD operations).
- `/invoices`: Invoice management (CRUD operations).
- `/payments`: Payment management (CRUD operations).
- `/account-statements`: Retrieve financial statements for schools and students.

## Web Visualization
A simple built-in web view is available for visualizing account statements without needing external tools:
- **Account Statements View:** `http://localhost:8000/static/account_statements.html`
  - Allows selecting a school or student from dropdowns.
  - Displays the account statement JSON in a readable, formatted way.
  - Useful for quick manual verification of financial data.

## Authentication
This project uses JWT (JSON Web Token) authentication to protect write operations. For detailed information on how to use it, see [AUTHENTICATION.md](./AUTHENTICATION.md).


## Optional Extras Included

* Pagination (should be standard on all list endpoints)
* Migrations via Alembic
* Observability: structured logging, `/health` endpoint 
* Redis caching on read-heavy endpoints
* A Basic auth/authorization
* A simple frontend consuming the API
* OpenAPI documentation: `http://localhost:8000/docs`

## Notes

* This project attempted to be as modular as possible in order to be able to be grown upon.
* It attempts in a small scope to capture the essence of the problems, payments and invoices as events.
* Therefore we did not link payments and invoices, because we try to see each one as an event.
* We implemented the FinancialEventMixin mixin to hint at this relation, and how more could come.
* Payments are fickle and can be reversed, our solution to this was to change the status of it, and if so we no longer use it to calculate.

## TODO

* The redis implementation does not get reset if we update, it probably should
* Soft Deletes, we really should never be attempting to delete a school.
* Amount calculation for invoices.
* A more robust auth system.
* And lots more.

