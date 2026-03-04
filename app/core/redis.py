from typing import Optional

from loguru import logger
from redis.asyncio import ConnectionPool, Redis

from app.core.config import settings


class RedisClient:
    def __init__(self):
        self._pool: Optional[ConnectionPool] = None
        self._client: Optional[Redis] = None

    async def connect(self):
        if self._client:
            return

        try:
            self._pool = ConnectionPool.from_url(
                settings.REDIS_URL, decode_responses=True, max_connections=10
            )
            self._client = Redis(connection_pool=self._pool)
            # Test connection
            await self._client.ping()
            logger.info("Successfully connected to Redis")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self._client = None
            self._pool = None

    async def disconnect(self):
        if self._client:
            await self._client.aclose()
            self._client = None
        if self._pool:
            await self._pool.disconnect()
            self._pool = None
        logger.info("Redis connection closed")

    async def get(self, key: str) -> Optional[str]:
        if not self._client:
            logger.warning(f"Redis client not initialized, cannot get key: {key}")
            return None
        try:
            return await self._client.get(key)
        except Exception as e:
            logger.error(f"Error getting key {key} from Redis: {e}")
            return None

    async def set(self, key: str, value: str, expire: Optional[int] = None) -> bool:
        if not self._client:
            logger.warning(f"Redis client not initialized, cannot set key: {key}")
            return False
        try:
            await self._client.set(key, value, ex=expire)
            return True
        except Exception as e:
            logger.error(f"Error setting key {key} in Redis: {e}")
            return False

    async def delete(self, key: str) -> bool:
        if not self._client:
            logger.warning(f"Redis client not initialized, cannot delete key: {key}")
            return False
        try:
            await self._client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Error deleting key {key} from Redis: {e}")
            return False

    async def is_healthy(self) -> bool:
        if not self._client:
            return False
        try:
            await self._client.ping()
            return True
        except Exception:
            return False


redis_client = RedisClient()
