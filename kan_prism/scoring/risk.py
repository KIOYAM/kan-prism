from typing import List, Dict, Any
from kan_prism.agents.base_agent import AgentOutput
from kan_prism.utils.logger import logger

class RiskScorer:
    """
    KAN-PRISM Risk Assessment Multiplier:
    Compute final risk score (0.0-1.0) and aggregate threats from Risk cluster agents (RK01-RK25).
    """
    
    def score(self, agent_outputs: List[AgentOutput]) -> Dict[str, Any]:
        """
        Calculate the aggregate risk score and extract top risks.
        """
        # Filter for risk cluster agents (RK01-RK25)
        risk_outputs = [o for o in agent_outputs if o.cluster == "risk" and o.status == "completed"]
        
        if not risk_outputs:
            logger.warning("no_risk_agent_outputs_found")
            return {
                "risk_score": 0.0,
                "top_risks": [],
                "mitigation_summary": "Insufficient risk assessment data."
            }
        
        all_identified_risks = []
        total_probability_impact = 0.0
        count = 0
        
        for o in risk_outputs:
            data = o.structured_output
            if not isinstance(data, dict):
                continue
                
            risks = data.get("risks", [])
            for r in risks:
                if isinstance(r, dict):
                    prob = float(r.get("probability", 0.0))
                    impact = float(r.get("impact", 0.0))
                    r["agent_source"] = o.agent_name
                    all_identified_risks.append(r)
                    total_probability_impact += (prob * impact)
                    count += 1
        
        # Aggregate Risk Score (0.0 - 1.0)
        # Based on average expected value of all identified risks.
        aggregate_risk = total_probability_impact / count if count > 0 else 0.0
        
        # Sort risks by (probability * impact) descending
        all_identified_risks.sort(key=lambda x: float(x.get("probability", 0)) * float(x.get("impact", 0)), reverse=True)
        
        # Extract top 5 threats
        top_risks = all_identified_risks[:5]
        
        # Aggregate mitigation strategies for top risks
        mitigations = [r.get("mitigation", "") for r in top_risks if r.get("mitigation")]
        
        res = {
            "risk_score": round(min(1.0, aggregate_risk * 1.5), 4), # Scaling factor
            "top_risks": top_risks,
            "mitigation_summary": "; ".join(set(mitigations))[:500]
        }
        
        logger.info(
            "risk_scoring_complete",
            score=res["risk_score"],
            identified_risks=len(all_identified_risks)
        )
        
        return res

# Singleton risk scorer
risk_scorer = RiskScorer()
