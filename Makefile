.PHONY: help install build up down restart logs ps shell test lint format migrate revision history seed clean

# Default target
help:
	@echo "Available commands:"
	@echo "  install    : Install dependencies locally using Poetry"
	@echo "  build      : Build Docker images"
	@echo "  up         : Start containers in detached mode"
	@echo "  down       : Stop and remove containers"
	@echo "  clean-data : Stop and REMOVE ALL DATA (Volumes)"
	@echo "  restart    : Restart containers"
	@echo "  logs       : View container logs"
	@echo "  ps         : List running containers"
	@echo "  shell      : Open a shell in the backend container"
	@echo "  test       : Run tests using Pytest"
	@echo "  lint       : Run linters (Ruff, Mypy)"
	@echo "  format     : Format code (Black, Isort)"
	@echo "  migrate    : Run database migrations"
	@echo "  revision   : Create a new migration revision (usage: make revision msg=\"migration message\")"
	@echo "  history    : Show migration history"
	@echo "  seed       : Seed database with sample data"
	@echo "  clean      : Remove temporary files and caches"

# Installation
install:
	poetry install

# Docker management
build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

clean-data:
	@echo "WARNING: This will delete all Docker volumes for the project. Are you sure? [y/N]"
	@read -p "Confirm: " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		docker-compose down -v; \
	else \
		echo "Aborted."; \
	fi

.PHONY: help install build up down restart logs ps shell test lint format migrate revision history seed clean clean-data

restart:
	docker-compose restart

logs:
	docker-compose logs -f

ps:
	docker-compose ps

shell:
	docker-compose exec backend bash

# Testing and Quality
test:
	docker-compose exec backend env PYTHONPATH=. poetry run pytest

lint:
	poetry run ruff check .
	poetry run mypy .

format:
	poetry run black .
	poetry run isort .

# Database and Migrations
migrate:
	docker-compose exec backend alembic upgrade head

revision:
	docker-compose exec backend alembic revision --autogenerate -m "$(msg)"

history:
	docker-compose exec backend alembic history --verbose

seed:
	docker-compose exec backend python -m app.db.seed

# Cleanup
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
