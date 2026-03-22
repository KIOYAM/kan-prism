import time
import asyncio
from dataclasses import dataclass
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from kan_prism.core.orchestrator import ParallelOrchestrator
from kan_prism.core.debate_engine import DebateEngine
from kan_prism.core.critic_loop import CriticLoop
from kan_prism.core.agent_selector import AgentSelector
from kan_prism.core.intent_extractor import IntentExtractor
from kan_prism.core.synthesizer import Synthesizer
from kan_prism.simulation.time_shift import TimeShiftSimulation
from kan_prism.simulation.failure_replay import FailureReplay
from kan_prism.scoring.confidence import ConfidenceScorer
from kan_prism.scoring.risk import RiskScorer
from kan_prism.memory.ledger import Ledger
from kan_prism.memory.agent_memory import AgentMemory
from kan_prism.memory.meta_learning import MetaLearning
from kan_prism.utils.logger import logger
from kan_prism.config import settings

@dataclass
class AnalysisRequest:
    input_text: str
    context: dict = None
    max_agents: int = 40
    debate_rounds: int = 3
    critic_iterations: int = 2
    include_simulation: bool = True
    include_failure_replay: bool = True
    source: str = "api"
    user_id: str = None

class MetaController:
    \"\"\"
    Orchestrates the complete KAN-PRISM execution flow.
    \"\"\"
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.orchestrator = ParallelOrchestrator()
        self.debate_engine = DebateEngine()
        self.critic_loop = CriticLoop()
        self.agent_selector = AgentSelector()
        self.intent_extractor = IntentExtractor()
        self.synthesizer = Synthesizer()
        self.time_sim = TimeShiftSimulation()
        self.failure_replay = FailureReplay()
        self.confidence_scorer = ConfidenceScorer()
        self.risk_scorer = RiskScorer()
        self.ledger = Ledger(db)
        self.agent_memory = AgentMemory(db)
        self.meta_learning = MetaLearning(db)
    
    async def analyze(self, request: AnalysisRequest) -> dict:
        start_time = time.time()
        run_id = None
        gemini_calls = 0
        
        try:
            # 1. Ledger open
            run_id = await self.ledger.open(
                input_text=request.input_text,
                source=request.source,
                user_id=request.user_id,
            )
            
            # 2. Intent extraction
            intent = await self.intent_extractor.extract(request.input_text)
            gemini_calls += 1
            
            # 3. Agent selection
            agents = self.agent_selector.select(
                intent=intent,
                max_agents=request.max_agents,
            )
            
            # 4. Parallel execution
            agent_outputs = await self.orchestrator.run_parallel(
                agents=agents,
                input_text=request.input_text,
                context={"intent": intent, **(request.context or {})},
            )
            gemini_calls += len([o for o in agent_outputs if o.status == "completed"])
            
            # 5. Store in Memory
            await self.agent_memory.store_batch(run_id, agent_outputs)
            
            # 6. Cross-agent debate
            debate_result = await self.debate_engine.run(
                agent_outputs=agent_outputs,
                input_text=request.input_text,
                rounds=request.debate_rounds,
            )
            gemini_calls += request.debate_rounds
            
            # 7. Self-critic loop
            critic_result = await self.critic_loop.run(
                debate_result=debate_result,
                agent_outputs=agent_outputs,
                min_iterations=request.critic_iterations,
            )
            gemini_calls += critic_result.iterations_completed
            
            # 8 & 9. Simulations
            simulations = {}
            if request.include_simulation:
                simulations = await self.time_sim.run(
                    synthesis=critic_result.final_synthesis,
                    input_text=request.input_text
                )
                gemini_calls += len(simulations)
                
            failures = []
            if request.include_failure_replay:
                failures = await self.failure_replay.run(
                    synthesis=critic_result.final_synthesis,
                    input_text=request.input_text
                )
                gemini_calls += 1
            
            # 10. Knowledge gap check
            gaps = await self.synthesizer.detect_knowledge_gaps(agent_outputs, intent)
            gemini_calls += 1
            
            # 11. Final synthesis
            final_synthesis = await self.synthesizer.synthesize(
                agent_outputs, debate_result, critic_result, simulations, failures, gaps, request.input_text
            )
            gemini_calls += 1
            
            # 12. Score
            confidence_score = self.confidence_scorer.score(agent_outputs, debate_result, critic_result)
            risk_score = self.risk_scorer.score(agent_outputs)
            feasibility_score = 0.6 # Placeholder
            
            processing_ms = int((time.time() - start_time) * 1000)
            
            # 13. Build response
            response = self._build_response(
                run_id=run_id, input_text=request.input_text, intent=intent,
                agents=agents, agent_outputs=agent_outputs, debate_result=debate_result,
                critic_result=critic_result, simulations=simulations, failures=failures,
                gaps=gaps, final_synthesis=final_synthesis, confidence_score=confidence_score,
                risk_score=risk_score, feasibility_score=feasibility_score, processing_ms=processing_ms
            )
            
            # 14. Close Ledger
            await self.ledger.close(
                run_id=run_id, final_output=response, confidence_score=confidence_score,
                risk_score=risk_score, feasibility_score=feasibility_score,
                agents_selected=len(agents), agents_completed=len([o for o in agent_outputs if o.status == "completed"]),
                agents_failed=len([o for o in agent_outputs if o.status != "completed"]),
                processing_time_ms=processing_ms, gemini_calls=gemini_calls,
                intent_domain=intent.get("domain")
            )
            
            # 15. Meta Learning
            await self.meta_learning.record(
                domain=intent.get("domain"), agents_used=[a.name for a in agents],
                quality=confidence_score, processing_ms=processing_ms
            )
            
            return response
            
        except Exception as e:
            logger.error("meta_controller_failed", error=str(e))
            raise e

    def _build_response(self, **kwargs) -> dict:
        return {
            "run_id": kwargs["run_id"],
            "input": kwargs["input_text"],
            "intent": kwargs["intent"],
            "agents_used": [{"name": a.name, "cluster": a.cluster} for a in kwargs["agents"]],
            "agent_count": len(kwargs["agents"]),
            "debate_summary": kwargs["debate_result"].verdict,
            "critic_iterations": kwargs["critic_result"].iterations_completed,
            "final_synthesis": kwargs["final_synthesis"],
            "confidence_score": kwargs["confidence_score"],
            "risk_score": kwargs["risk_score"],
            "feasibility_score": kwargs["feasibility_score"],
            "processing_time_ms": kwargs["processing_ms"],
        }
