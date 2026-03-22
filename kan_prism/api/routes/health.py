from fastapi import APIRouter
from kan_prism.db.connection import check_db_connection
from kan_prism.config import settings

router = APIRouter()

@router.get("/health")
async def health():
    db_ok = await check_db_connection()
    return {
        "status": "healthy" if db_ok else "degraded",
        "version": settings.APP_VERSION,
        "database": "connected" if db_ok else "disconnected",
    }
