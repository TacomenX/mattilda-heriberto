#!/bin/bash

# Exit on any error
set -e

# Graceful shutdown handler
cleanup() {
    echo "Received shutdown signal, stopping gracefully..."
    if [ ! -z "$UVICORN_PID" ]; then
        kill -TERM "$UVICORN_PID" 2>/dev/null || true
        wait "$UVICORN_PID" 2>/dev/null || true
    fi
    exit 0
}

trap cleanup SIGTERM SIGINT

echo "Waiting for database to be ready..."
until pg_isready -h db -U postgres; do
  echo "Database is unavailable - sleeping"
  sleep 1
done

echo "Running database migrations..."
alembic upgrade head

echo "Verifying database schema integrity..."
python -c "
import asyncio
from sqlalchemy import text
from app.db.session import AsyncSessionLocal

async def verify_schema():
    async with AsyncSessionLocal() as session:
        try:
            result = await session.execute(text(
                \"SELECT COUNT(*) FROM pg_tables WHERE schemaname='public' \"
                \"AND tablename IN ('schools', 'students', 'invoices', 'payments')\"
            ))
            count = result.scalar()
            if count != 4:
                print(f'WARNING: Expected 4 tables, found {count}. Resetting migrations...')
                await session.execute(text('DROP TABLE IF EXISTS alembic_version CASCADE'))
                await session.commit()
                exit(1)
            print(f'✓ Schema validation passed ({count} tables)')
        except Exception as e:
            print(f'Schema validation error: {e}')
            exit(1)

asyncio.run(verify_schema())
"

if [ $? -ne 0 ]; then
    echo "Schema validation failed. Re-running migrations..."
    alembic upgrade head
fi

echo "Starting application..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
UVICORN_PID=$!

# Wait for uvicorn process
wait "$UVICORN_PID"
