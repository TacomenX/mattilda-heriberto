from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis import redis_client
from app.db.session import get_db

router = APIRouter()


@router.get("", response_model=dict[str, Any])
async def health_check(db: AsyncSession = Depends(get_db)) -> Any:
    """
    Health check endpoint that verifies DB and Redis connectivity.
    """
    db_status = "healthy"
    try:
        # Check if we can execute a simple query
        await db.execute(text("SELECT 1"))
        # Check if a critical table exists
        await db.execute(text("SELECT 1 FROM schools LIMIT 1"))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    redis_status = "healthy" if await redis_client.is_healthy() else "unhealthy"

    overall_status = (
        "ok" if db_status == "healthy" and redis_status == "healthy" else "degraded"
    )

    return {
        "status": overall_status,
        "database": db_status,
        "redis": redis_status,
    }
