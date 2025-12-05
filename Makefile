.PHONY: help install test migrate run worker

help:
	@echo "Available commands:"
	@echo "  make install     Install dependencies"
	@echo "  make migrate     Run database migrations"
	@echo "  make run         Start Django server"
	@echo "  make worker      Start Celery worker"
	@echo "  make test        Run tests with coverage"

install:
	poetry install

migrate:
	python manage.py migrate

run:
	python manage.py runserver

worker:
	celery -A config worker --loglevel=info

test:
	pytest --cov=payouts --cov-report=html --cov-report=term

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down