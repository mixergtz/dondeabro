.PHONY: dev dev-build dev-web test test-api test-web migrate lint help

dev:
	docker compose up

dev-build:
	docker compose up --build

dev-web:
	cd apps/web && npm run dev

test: test-api test-web

test-api:
	docker compose run --rm --no-deps api pytest -v

test-web:
	docker compose run --rm --no-deps web npm test

migrate:
	docker compose run --rm api alembic upgrade head

lint:
	docker compose run --rm --no-deps api ruff check .

help:
	@echo ""
	@echo "DóndeAbro — comandos disponibles:"
	@echo ""
	@echo "  make dev          Levanta DB + API + web (docker compose up)"
	@echo "  make dev-build    Levanta con rebuild de imágenes"
	@echo "  make dev-web      Corre el frontend local (hot-reload rápido)"
	@echo "  make test         Corre todos los tests"
	@echo "  make test-api     Solo tests de la API (pytest)"
	@echo "  make test-web     Solo tests del frontend (vitest)"
	@echo "  make migrate      Aplica migraciones Alembic contra la DB en Docker"
	@echo "  make lint         Corre ruff en apps/api"
	@echo ""
