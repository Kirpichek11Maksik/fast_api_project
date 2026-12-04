.PHONY: run migrate-create upgrade

run:
	docker compose up -d --build
	uvicorn main:app --reload --port 8002


valid:
	docker compose 
	
er:
	docker compose logs -f app
	
migrate-create:
	python -m alembic revision --autogenerate -m "$(MIGRATION)"

upgrade:
	python -m alembic upgrade head