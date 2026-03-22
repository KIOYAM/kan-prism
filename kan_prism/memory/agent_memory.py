from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from kan_prism.agents.base_agent import AgentOutput
import json

class AgentMemory:
    """
    Persistent storage for individual agent execution results.
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def store_batch(self, run_id: str, outputs: list[AgentOutput]):
        for output in outputs:
            await self._store_one(run_id, output)
        await self.db.commit()
    
    async def _store_one(self, run_id: str, output: AgentOutput):
        await self.db.execute(
            text("""
                INSERT INTO agent_run_log 
                (run_id, agent_name, cluster, status, raw_output,
                 structured_output, relevance_score, quality_score, confidence,
                 execution_ms, prompt_tokens, error_message)
                VALUES 
                (:run_id, :agent_name, :cluster, :status, :raw_output,
                 CAST(:structured_output AS JSONB), :relevance_score, :quality_score,
                 :confidence, :execution_ms, :prompt_tokens, :error_message)
            """),
            {
                "run_id": run_id,
                "agent_name": output.agent_name,
                "cluster": output.cluster,
                "status": output.status,
                "raw_output": output.raw_output[:10000] if output.raw_output else "",
                "structured_output": json.dumps(output.structured_output),
                "relevance_score": getattr(output, "relevance_score", 0.0),
                "quality_score": getattr(output, "quality_score", 0.0),
                "confidence": output.confidence,
                "execution_ms": output.execution_ms,
                "prompt_tokens": output.prompt_tokens,
                "error_message": output.error_message,
            }
        )
