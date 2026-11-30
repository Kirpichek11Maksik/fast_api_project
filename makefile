.PHONY: run migrate-create upgrade

run:
	docker compose up -d --build app

migrate-create:
	python -m alembic revision --autogenerate -m "$(MIGRATION)"

upgrade:
	python -m alembic upgrade head