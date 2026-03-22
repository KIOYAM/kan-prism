from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from kan_prism.db.connection import get_db

router = APIRouter()

@router.get("/ledger")
async def get_ledger(db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT * FROM ledger ORDER BY opened_at DESC LIMIT 50"))
    rows = result.fetchall()
    return [dict(row._mapping) for row in rows]

@router.get("/ledger/{run_id}")
async def get_ledger_entry(run_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("SELECT * FROM ledger WHERE run_id = :run_id"),
        {"run_id": run_id}
    )
    row = result.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Run not found")
        
    # Get agent logs for this run
    logs_result = await db.execute(
        text("SELECT * FROM agent_run_log WHERE run_id = :run_id"),
        {"run_id": run_id}
    )
    logs = logs_result.fetchall()
    
    return {
        "ledger": dict(row._mapping),
        "agent_logs": [dict(l._mapping) for l in logs]
    }
