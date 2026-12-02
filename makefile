.PHONY: run migrate-create upgrade

run:
	docker compose up -d --build app

valid:
	docker compose 
	
er:
	docker compose logs -f app

	
migrate-create:
	python -m alembic revision --autogenerate -m "$(MIGRATION)"

upgrade:
	python -m alembic upgrade head