import uuid
import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from kan_prism.utils.logger import logger

class Ledger:
    """
    Immutable audit trail. Every run MUST open and close a ledger entry.
    This is the FIRST thing that runs and the LAST thing that runs.
    
    The ledger cannot be deleted. It is the permanent record of KAN-PRISM decisions.
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def open(
        self,
        input_text: str,
        source: str = "api",
        user_id: str = None,
    ) -> str:
        """
        Open a new ledger entry. Returns run_id.
        MUST be called before any agent execution begins.
        """
        run_id = str(uuid.uuid4())
        input_hash = hashlib.sha256(input_text.encode()).hexdigest()
        
        await self.db.execute(
            text("""
                INSERT INTO ledger (run_id, input_text, input_hash, source, user_id, status)
                VALUES (:run_id, :input_text, :input_hash, :source, :user_id, 'open')
            """),
            {
                "run_id": run_id,
                "input_text": input_text,
                "input_hash": input_hash,
                "source": source,
                "user_id": user_id,
            }
        )
        await self.db.commit()
        
        logger.info("ledger_opened", run_id=run_id)
        return run_id
    
    async def close(
        self,
        run_id: str,
        final_output: dict,
        confidence_score: float,
        risk_score: float,
        feasibility_score: float,
        agents_selected: int,
        agents_completed: int,
        agents_failed: int,
        processing_time_ms: int,
        gemini_calls: int,
        status: str = "completed",
        intent_domain: str = None,
    ):
        """
        Close the ledger entry with final results.
        MUST be called after synthesis is complete.
        """
        await self.db.execute(
            text("""
                UPDATE ledger SET
                    status = :status,
                    closed_at = NOW(),
                    confidence_score = :confidence_score,
                    risk_score = :risk_score,
                    feasibility_score = :feasibility_score,
                    final_synthesis = :final_synthesis,
                    final_output_json = CAST(:final_output_json AS JSONB),
                    agents_selected = :agents_selected,
                    agents_completed = :agents_completed,
                    agents_failed = :agents_failed,
                    processing_time_ms = :processing_time_ms,
                    gemini_calls = :gemini_calls,
                    intent_domain = :intent_domain
                WHERE run_id = :run_id
            """),
            {
                "run_id": run_id,
                "status": status,
                "confidence_score": Decimal(str(confidence_score)),
                "risk_score": Decimal(str(risk_score)),
                "feasibility_score": Decimal(str(feasibility_score)),
                "final_synthesis": final_output.get("final_synthesis", ""),
                "final_output_json": json.dumps(final_output),
                "agents_selected": agents_selected,
                "agents_completed": agents_completed,
                "agents_failed": agents_failed,
                "processing_time_ms": processing_time_ms,
                "gemini_calls": gemini_calls,
                "intent_domain": intent_domain,
            }
        )
        await self.db.commit()
        logger.info("ledger_closed", run_id=run_id, status=status)
