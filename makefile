.PHONY: run migrate-create upgrade

run:
	docker compose up -d --build


valid:
	docker compose 
	
er:
	docker compose logs -f app
msg:
	docker compose exec app python -c "import asyncio; from setting import Settings; from client.mail import MailClient; asyncio.run(MailClient(Settings()).send_welcome_email('md@mektep24.kz'))

	
migrate-create:
	python -m alembic revision --autogenerate -m "$(MIGRATION)"

upgrade:
	python -m alembic upgrade head