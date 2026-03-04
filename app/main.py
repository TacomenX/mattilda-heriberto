import sys
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from loguru import logger

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.redis import redis_client


def setup_logging() -> None:
    """
    Configure logging using Loguru.
    """
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO",
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Lifespan handler for FastAPI app.
    Used for startup and shutdown events.
    """
    logger.info("Starting up...")
    # Initialize Redis connection
    await redis_client.connect()
    yield
    logger.info("Shutting down gracefully...")
    try:
        # Close Redis connection
        await redis_client.disconnect()
        # Note: Don't dispose engine during uvicorn --reload restarts
        # Engine disposal is handled when container actually stops
        logger.info("Shutdown complete")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url="/api/v1/openapi.json",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory="static"), name="static")

# Set up logging
setup_logging()

# Include API router
app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
async def root_health() -> dict[str, str]:
    """
    Root health check endpoint.
    """
    redis_healthy = await redis_client.is_healthy()
    return {
        "status": "ok" if redis_healthy else "degraded",
        "redis": "healthy" if redis_healthy else "unhealthy",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
