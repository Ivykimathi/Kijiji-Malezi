from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import database
from .modules.accounts.router import router as accounts_router
from .modules.circles.router import router as circles_router
from .modules.guidance.router import router as guidance_router
from .modules.mamawell.router import router as mamawell_router
from .modules.resource_exchange.router import router as resource_exchange_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    database.init_db()
    yield


app = FastAPI(
    title="Malezi Kijiji API",
    description="Village API for circles, Mama Share, resources, MamaWell, and Mama Plus.",
    version="1.2.0",
    lifespan=lifespan
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"]
)
app.include_router(accounts_router, prefix="/api/v1")
app.include_router(circles_router, prefix="/api/v1")
app.include_router(resource_exchange_router, prefix="/api/v1")
app.include_router(guidance_router, prefix="/api/v1")
app.include_router(mamawell_router, prefix="/api/v1")


@app.get("/health")
def health_check():
    return {"status": "ok"}
