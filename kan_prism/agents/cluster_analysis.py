from kan_prism.agents.base_agent import BaseAgent

class SWOTAnalysisAgent(BaseAgent):
    name = "swot_analysis"
    cluster = "analysis"
    keywords = ["SWOT", "strengths", "weaknesses", "opportunities", "threats"]
    
    @property
    def system_prompt(self) -> str:
        return "Perform a comprehensive SWOT analysis."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
Provide Strengths, Weaknesses, Opportunities, and Threats.
Respond ONLY in JSON: {{"strengths": [str], "weaknesses": [str], "opportunities": [str], "threats": [str], "confidence": float}}\"\"\"

class CostBenefitAgent(BaseAgent):
    name = "cost_benefit"
    cluster = "analysis"
    keywords = ["cost", "benefit", "ROI", "value", "tradeoff"]
    
    @property
    def system_prompt(self) -> str:
        return "Perform a cost-benefit analysis."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
1. Immediate costs.
2. Long-term benefits.
3. Net value assessment.
Respond ONLY in JSON: {{"costs": [str], "benefits": [str], "net_value": str, "confidence": float}}\"\"\"
