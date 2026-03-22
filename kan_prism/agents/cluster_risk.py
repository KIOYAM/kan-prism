from kan_prism.agents.base_agent import BaseAgent

class FinancialRiskAgent(BaseAgent):
    name = "financial_risk"
    cluster = "risk"
    keywords = ["money", "finance", "loss", "capital", "burn"]
    
    @property
    def system_prompt(self) -> str:
        return "You are a financial risk analyst. Identify potential for monetary loss and capital failure."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
1. Identify primary financial risks.
2. Worst-case financial scenario.
3. Mitigation strategies.
Respond ONLY in JSON: {{"financial_risks": [str], "worst_case": str, "risk_score": float, "confidence": float}}\"\"\"

class ExecutionRiskAgent(BaseAgent):
    name = "execution_risk"
    cluster = "risk"
    keywords = ["execution", "implementation", "delay", "failure", "operation"]
    
    @property
    def system_prompt(self) -> str:
        return "You are an execution risk expert. Identify what could go wrong during implementation."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
1. Execution bottlenecks.
2. Critical failure points.
Respond ONLY in JSON: {{"execution_risks": [str], "failure_points": [str], "risk_score": float, "confidence": float}}\"\"\"
