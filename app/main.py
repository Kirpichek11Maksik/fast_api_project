from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from excepction import AppException
from handlers import routers

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI()

for router in routers:
    app.include_router(router)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")