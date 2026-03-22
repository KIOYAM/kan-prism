from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
import json

class MetaLearning:
    """
    Meta-learning system for AMADIS / KAN-PRISM.
    Optimizes agent selection by tracking the quality of agent combinations.
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def record(
        self,
        domain: str,
        agents_used: list[str],
        quality: float,
        processing_ms: int,
    ):
        # Create a stable key for this combination of agents
        pattern_key = f"{domain}:{sorted(agents_used[:5])}"
        
        await self.db.execute(
            text("""
                INSERT INTO meta_learning 
                (pattern_type, pattern_key, domain, agent_combination, 
                 avg_quality, avg_processing_ms, observation_count, last_seen)
                VALUES 
                ('agent_combo', :pattern_key, :domain, :agents,
                 :quality, :processing_ms, 1, NOW())
                ON CONFLICT (pattern_type, pattern_key) DO UPDATE SET
                    observation_count = meta_learning.observation_count + 1,
                    avg_quality = (meta_learning.avg_quality * meta_learning.observation_count + :quality) 
                                  / (meta_learning.observation_count + 1),
                    avg_processing_ms = (meta_learning.avg_processing_ms * meta_learning.observation_count + :processing_ms)
                                        / (meta_learning.observation_count + 1),
                    last_seen = NOW()
            """),
            {
                "pattern_key": pattern_key,
                "domain": domain,
                "agents": agents_used,
                "quality": quality,
                "processing_ms": processing_ms,
            }
        )
        await self.db.commit()
