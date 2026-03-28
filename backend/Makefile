.PHONY: dev test lint migrate seed admin

dev:
	uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest tests/ -v --tb=short

lint:
	ruff check src/ tests/
	ruff format --check src/ tests/

format:
	ruff check --fix src/ tests/
	ruff format src/ tests/

migrate:
	alembic upgrade head

migrate-create:
	alembic revision --autogenerate -m "$(msg)"

seed:
	python -m scripts.seed_db

admin:
	python -m scripts.create_admin

worker:
	celery -A src.workers.celery_app worker --loglevel=info --concurrency=4

beat:
	celery -A src.workers.celery_app beat --loglevel=info

download-whisper:
	python -m scripts.download_whisper
