from typing import List
from kan_prism.agents.base_agent import AgentOutput
from kan_prism.core.debate_engine import DebateResult
from kan_prism.core.critic_loop import CriticResult

class ConfidenceScorer:
    \"\"\"
    Compute final confidence score (0.0-1.0).
    \"\"\"
    
    def score(
        self,
        agent_outputs: List[AgentOutput],
        debate_result: DebateResult,
        critic_result: CriticResult,
    ) -> float:
        completed = [o for o in agent_outputs if o.status == "completed"]
        if not completed:
            return 0.1
        
        # Factor 1: Avg quality (30%)
        avg_quality = sum(getattr(o, "quality_score", 0.7) for o in completed) / len(completed)
        
        # Factor 2: Consensus (25%)
        confidences = [o.confidence for o in completed if o.confidence > 0]
        avg_conf = sum(confidences) / len(confidences) if confidences else 0.5
        
        # Factor 3: Debate confidence (20%)
        debate_conf = debate_result.verdict_confidence
        
        # Factor 4: Critic delta (15%) - less improvement needed = higher confidence
        critic_score = max(0.4, 1.0 - (critic_result.improvement_delta * 0.5))
        
        # Factor 5: Coverage (10%)
        coverage = min(1.0, len(completed) / 15)
        
        final = (avg_quality * 0.3 + avg_conf * 0.25 + debate_conf * 0.2 + 
                 critic_score * 0.15 + coverage * 0.1)
        
        return round(min(1.0, max(0.0, final)), 3)
