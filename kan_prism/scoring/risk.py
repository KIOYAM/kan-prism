from typing import List
from kan_prism.agents.base_agent import AgentOutput

class RiskScorer:
    \"\"\"
    Compute aggregate risk score (0.0-1.0).
    \"\"\"
    
    def score(self, agent_outputs: List[AgentOutput]) -> float:
        risk_outputs = [o for o in agent_outputs if o.cluster == "risk" and o.status == "completed"]
        
        if not risk_outputs:
            return 0.5
        
        scores = []
        for o in risk_outputs:
            if isinstance(o.structured_output, dict):
                s = o.structured_output.get("risk_score")
                if s is not None:
                    scores.append(float(s))
        
        if not scores:
            return 0.5
            
        # Use 75th percentile to highlight significant risks
        sorted_scores = sorted(scores)
        idx = int(len(sorted_scores) * 0.75)
        return round(sorted_scores[idx], 3)
