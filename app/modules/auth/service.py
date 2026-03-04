from app.core.security import get_password_hash, verify_password
from app.modules.auth.schemas import Login

# Hardcoded user for demo purposes
DEMO_USER = {
    "email": "admin@mattilda.com",
    "password": get_password_hash("mattilda123"),
}


def authenticate_user(login_data: Login) -> str | None:
    if login_data.email == DEMO_USER["email"] and verify_password(
        login_data.password, DEMO_USER["password"]
    ):
        return login_data.email
    return None
