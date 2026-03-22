import time
from typing import Dict, Any
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from kan_prism.core.meta_controller import MetaController
from kan_prism.db.connection import get_db, check_db_connection
from kan_prism.utils.logger import logger, setup_logging
from kan_prism.config import settings

# Initialize logging as per skeleton BASELINE
setup_logging()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="KAN-PRISM: Parallel Multi-Agent Decision Intelligence System"
)

class AnalysisRequest(BaseModel):
    input_text: str
    user_id: str = "anonymous"

class AnalysisResponse(BaseModel):
    run_id: str
    status: str
    data: Dict[str, Any]
    execution_time_ms: int

@app.on_event("startup")
async def startup_event():
    logger.info("kan_prism_startup", version=settings.APP_VERSION)
    connected = await check_db_connection()
    if not connected:
        logger.error("database_connection_failed_at_startup")

@app.get("/health")
async def health_check():
    db_ok = await check_db_connection()
    return {
        "status": "healthy" if db_ok else "degraded",
        "database": "connected" if db_ok else "disconnected",
        "version": settings.APP_VERSION,
        "timestamp": time.time()
    }

@app.get("/agents")
async def list_agents():
    """Return all registered agents and their clusters."""
    from kan_prism.agents.registry import get_registry
    registry = get_registry()
    agents = registry.get_all()
    return {
        "count": len(agents),
        "agents": [
            {"name": a.name, "cluster": a.cluster} 
            for a in agents
        ]
    }

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(
    request: AnalysisRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Primary endpoint for KAN-PRISM decision intelligence.
    Triggers the mandatory 15-step multi-agent execution flow.
    """
    logger.info("analysis_request_received", user_id=request.user_id)
    start_time = time.time()
    
    try:
        controller = MetaController(db)
        result = await controller.process(request.input_text, user_id=request.user_id)
        
        execution_time = int((time.time() - start_time) * 1000)
        
        return AnalysisResponse(
            run_id=result["run_id"],
            status="success",
            data=result,
            execution_time_ms=execution_time
        )
        
    except Exception as e:
        logger.error("analysis_failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"KAN-PRISM Pipeline Error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    # Use standard production ports if not specified
    uvicorn.run(app, host="0.0.0.0", port=8000)
