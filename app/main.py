from contextlib import asynccontextmanager
import os
from pathlib import Path
from excepction import AppException
from handlers import routers
from aio_pika.exceptions import AMQPConnectionError
import sentry_sdk
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".local.env")

environment = os.getenv("ENVIRONMENT", "local")
sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    environment=environment,
    release=os.getenv("SENTRY_RELEASE"),
    traces_sample_rate=1.0 if environment == "local" else 0.1,
)

app = FastAPI()

for router in routers:
    app.include_router(router)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


static_dir = BASE_DIR / "static"
if static_dir.is_dir():
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

