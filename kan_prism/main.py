from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from kan_prism.config import settings
from kan_prism.utils.logger import logger
from kan_prism.api.routes import analyze, health

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("kan_prism_starting", version=settings.APP_VERSION)
    yield
    logger.info("kan_prism_shutting_down")

app = FastAPI(
    title="KAN-PRISM API",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["health"])
app.include_router(analyze.router, prefix="/v1", tags=["analyze"])

@app.get("/")
async def root():
    return {"message": "KAN-PRISM API", "version": settings.APP_VERSION}
