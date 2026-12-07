from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import database
from .modules.circles.router import router as circles_router
from .modules.resource_exchange.router import router as resource_exchange_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    database.init_db()
    yield


app = FastAPI(
    title="Malezi Kijiji API",
    description="Local demo API for Kijiji Circles and Mama Share.",
    version="1.0.0",
    lifespan=lifespan
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type"]
)
app.include_router(circles_router, prefix="/api/v1")
app.include_router(resource_exchange_router, prefix="/api/v1")


@app.get("/health")
def health_check():
    return {"status": "ok"}
