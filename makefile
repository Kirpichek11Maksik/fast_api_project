.PHONY: run migrate-create upgrade

run:
	docker compose up -d --build app

valid:
	docker compose ps
migrate-create:
	python -m alembic revision --autogenerate -m "$(MIGRATION)"

upgrade:
	python -m alembic upgrade head