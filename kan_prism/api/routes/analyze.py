from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from kan_prism.db.connection import get_db
from kan_prism.core.meta_controller import MetaController, AnalysisRequest

router = APIRouter()

class AnalyzeRequestModel(BaseModel):
    input: str
    context: Optional[dict] = None

@router.post("/analyze")
async def analyze(request: AnalyzeRequestModel, db: AsyncSession = Depends(get_db)):
    controller = MetaController(db)
    try:
        req = AnalysisRequest(input_text=request.input, context=request.context)
        result = await controller.analyze(req)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
