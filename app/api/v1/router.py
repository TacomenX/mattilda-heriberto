from fastapi import APIRouter

from app.modules.account_statements.router import router as account_statements_router
from app.modules.auth.router import router as auth_router
from app.modules.health.router import router as health_router
from app.modules.invoices.router import router as invoices_router
from app.modules.payments.router import router as payments_router
from app.modules.schools.router import router as schools_router
from app.modules.students.router import router as students_router

api_router = APIRouter()
api_router.include_router(health_router, prefix="/health", tags=["health"])
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(schools_router, prefix="/schools", tags=["schools"])
api_router.include_router(students_router, prefix="/students", tags=["students"])
api_router.include_router(invoices_router, prefix="/invoices", tags=["invoices"])
api_router.include_router(payments_router, prefix="/payments", tags=["payments"])
api_router.include_router(
    account_statements_router, prefix="/account-statements", tags=["account-statements"]
)
