.PHONY: run migrate-create upgrade

run:
	docker compose up -d --build
	uvicorn main:app --reload --port 8002


valid:
	docker compose 
	
er:
	docker compose logs -f app
	
cd:
	docker compose logs --tail=100 email_service
migrate-create:
	python -m alembic revision --autogenerate -m "$(MIGRATION)"

upgrade:
	python -m alembic upgrade head