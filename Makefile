.PHONY: help run-crm run-chatbot db-up db-down setup-crm setup-chatbot

help:
	@echo "Available commands:"
	@echo "  make run-crm          - Run the CRM service locally on port 8000"
	@echo "  make run-chatbot      - Run the Chatbot service locally on port 8001"
	@echo "  make db-up            - Start the PostgreSQL database using Docker"
	@echo "  make db-down          - Stop the PostgreSQL database"
	@echo "  make setup-crm        - Install CRM dependencies, run migrations and seed DB"
	@echo "  make setup-chatbot    - Install Chatbot dependencies"

db-up:
	docker compose up -d postgres

db-down:
	docker compose stop postgres

setup-crm:
	cd crm-service && uv sync
	cd crm-service && uv run alembic upgrade head
	cd crm-service && uv run python -m app.seed

setup-chatbot:
	cd chatbot-service && uv sync

run-crm: db-up
	cd crm-service && uv run uvicorn app.main:app --reload --port 8000

run-chatbot:
	cd chatbot-service && uv run uvicorn app.main:app --reload --port 8001
