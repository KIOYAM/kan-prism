from typing import List
from kan_prism.agents.base_agent import AgentOutput
from kan_prism.core.debate_engine import DebateResult
from kan_prism.core.critic_loop import CriticResult
from kan_prism.utils.logger import logger

class ConfidenceScorer:
    """
    KAN-PRISM Confidence Multiplier:
    Compute final confidence score (0.0-1.0) from all available signals.
    
    Signals & Weights:
    - 30%: Avg Agent Quality (Internal agent assessment)
    - 25%: Agent Consensus (Variance/Agreement between agent results)
    - 20%: Debate Verdict Confidence (Strength of the judge's decision)
    - 15%: Critic Improvement (High delta = initial quality was low)
    - 10%: Agent Participation (Robustness of the sample size)
    """
    
    def score(
        self,
        agent_outputs: List[AgentOutput],
        debate_result: DebateResult,
        critic_result: CriticResult,
    ) -> float:
        """
        Calculate the aggregate confidence score.
        """
        completed = [o for o in agent_outputs if o.status == "completed"]
        if not completed:
            return 0.1
        
        # 1. Avg Agent Quality (30%)
        avg_quality = sum(o.quality_score for o in completed) / len(completed)
        
        # 2. Agent Consensus (25%)
        # Penalize confidence if agents have widely varying individual confidence scores.
        confidences = [o.confidence for o in completed if o.confidence > 0]
        if confidences:
            avg_conf = sum(confidences) / len(confidences)
            variance = sum((c - avg_conf) ** 2 for c in confidences) / len(confidences)
            consensus_score = max(0.0, 1.0 - (variance * 5.0)) # 0.05 variance = 0.75 consensus
        else:
            consensus_score = 0.5
            
        # 3. Debate Verdict Confidence (20%)
        debate_conf = debate_result.verdict_confidence
        
        # 4. Critic Improvement (15%)
        # If the critic had to change a lot, the initial confidence was lower.
        # But if the improvement was successful, we gain some confidence back.
        # We penalize high improvement delta because it means the earlier stages were weak.
        critic_penalty = min(0.4, critic_result.improvement_delta)
        critic_score = max(0.0, critic_result.final_quality - critic_penalty)
        
        # 5. Agent Participation (10%)
        # Target: at least 15 agents for high confidence.
        participation_score = min(1.0, len(completed) / 15.0)
        
        # Aggregate
        final_score = (
            (avg_quality * 0.30) +
            (consensus_score * 0.25) +
            (debate_conf * 0.20) +
            (critic_score * 0.15) +
            (participation_score * 0.10)
        )
        
        # Ensure range
        final_score = max(0.0, min(1.0, final_score))
        
        logger.info(
            "confidence_scoring_complete",
            score=round(final_score, 4),
            quality=round(avg_quality, 4),
            consensus=round(consensus_score, 4),
            debate=round(debate_conf, 4),
            critic=round(critic_score, 4),
            participation=round(participation_score, 4)
        )
        
        return final_score

# Singleton confidence scorer
confidence_scorer = ConfidenceScorer()
