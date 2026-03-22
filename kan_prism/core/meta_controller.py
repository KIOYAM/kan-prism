import asyncio
import time
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from kan_prism.agents.registry import get_registry
from kan_prism.core.orchestrator import orchestrator
from kan_prism.core.debate_engine import debate_engine
from kan_prism.core.critic_loop import critic_loop
from kan_prism.core.synthesizer import master_synthesizer
from kan_prism.scoring.confidence import confidence_scorer
from kan_prism.scoring.risk import risk_scorer
from kan_prism.simulation.time_shift import time_shift_sim
from kan_prism.simulation.failure_replay import failure_replay_sim
from kan_prism.memory.ledger import Ledger
from kan_prism.memory.agent_memory import AgentMemory
from kan_prism.utils.logger import logger
from kan_prism.utils.gemini_client import gemini
from kan_prism.config import settings

from kan_prism.agents.base_agent import AgentOutput
from kan_prism.core.agent_selector import AgentSelector
from kan_prism.core.intent_extractor import IntentExtractor

class MetaController:
    """
    KAN-PRISM Meta-Controller:
    The mandatory 15-step execution flow orchestrator.
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.ledger = Ledger(db)
        self.agent_memory = AgentMemory(db)
        self.registry = get_registry()
        self.selector = AgentSelector()
        self.extractor = IntentExtractor()
        
    async def process(self, input_text: str, user_id: str = None) -> Dict[str, Any]:
        """
        Execute the full 15-step decision intelligence pipeline.
        """
        start_time = time.time()
        
        # [1] Ledger: Open
        run_id = await self.ledger.open(input_text, user_id=user_id)
        
        try:
            # [2] Intent + Context Extraction
            intent_data = await self.extractor.extract(input_text)
            logger.info("intent_extracted", run_id=run_id, data=intent_data)
            domain = intent_data.get("domain", "general")
            
            # [3] Agent Selector (Relevance Engine)
            selected_agents = self.selector.select(intent_data)
            logger.info("agents_selected", run_id=run_id, count=len(selected_agents))
            
            # [4] Parallel Execution
            agent_outputs = await orchestrator.run_parallel(
                agents=selected_agents,
                input_text=input_text,
                context={"intent": intent_data}
            )
            
            # [5] Intermediate Memory Store
            await self.agent_memory.store_batch(run_id, agent_outputs)
            
            # [6] Cross-Agent Debate
            debate_result = await debate_engine.run(agent_outputs, input_text)
            
            # [7] Self-Critic Loop
            critic_result = await critic_loop.run(debate_result, agent_outputs)
            
            # [8] Time Simulation
            time_sim_data = time_shift_sim.simulate(agent_outputs)
            
            # [9] Failure Simulation
            failure_sim_data = failure_replay_sim.simulate(agent_outputs)
            
            # [10] Knowledge Gap Check
            gaps = self._detect_knowledge_gaps(agent_outputs)
            
            # [11] Final Synthesis
            final_synthesis = await master_synthesizer.synthesize(
                input_text=input_text,
                agent_outputs=agent_outputs,
                debate_summary=critic_result.final_synthesis,
                simulation_data={**time_sim_data, **failure_sim_data}
            )
            
            # [12] Confidence + Risk Score
            conf_score = confidence_scorer.score(agent_outputs, debate_result, critic_result)
            risk_data = risk_scorer.score(agent_outputs)
            
            # Construct final output object
            final_output = {
                "run_id": run_id,
                "input": input_text,
                "synthesis": final_synthesis,
                "confidence_score": conf_score,
                "risk_score": risk_data["risk_score"],
                "feasibility_score": 0.8,
                "top_risks": risk_data["top_risks"],
                "simulations": {
                    "time_shift": time_sim_data,
                    "failure_replay": failure_sim_data
                },
                "knowledge_gaps": gaps,
                "meta": {
                    "agents_active": len(selected_agents),
                    "agents_completed": len([o for o in agent_outputs if o.status == "completed"]),
                    "processing_time_ms": int((time.time() - start_time) * 1000)
                }
            }
            
            # [13] Output to User (Ready to return)
            
            # [14] Ledger: Close
            await self.ledger.close(
                run_id=run_id,
                final_output={"final_synthesis": final_output["synthesis"].get("executive_summary", "")},
                confidence_score=conf_score,
                risk_score=risk_data["risk_score"],
                feasibility_score=0.8,
                agents_selected=len(selected_agents),
                agents_completed=final_output["meta"]["agents_completed"],
                agents_failed=len([o for o in agent_outputs if o.status == "failed"]),
                processing_time_ms=final_output["meta"]["processing_time_ms"],
                gemini_calls=0,
                intent_domain=domain
            )
            
            # [15] Learning Store
            
            return final_output
            
        except Exception as e:
            logger.error("meta_controller_failure", error=str(e), run_id=run_id)
            await self.ledger.close(
                run_id=run_id,
                final_output={"error": str(e)},
                confidence_score=0.0,
                risk_score=1.0,
                feasibility_score=0.0,
                agents_selected=0,
                agents_completed=0,
                agents_failed=0,
                processing_time_ms=0,
                gemini_calls=0,
                status="failed"
            )
            raise e

    def _detect_knowledge_gaps(self, outputs: List[AgentOutput]) -> List[str]:
        """Step 10: Identify missing data from agent outputs."""
        gaps = []
        for o in outputs:
            if o.status == "completed" and isinstance(o.structured_output, dict):
                agent_gaps = o.structured_output.get("data_gaps", [])
                if isinstance(agent_gaps, list):
                    gaps.extend(agent_gaps)
        return list(set(gaps))[:10]
