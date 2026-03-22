from kan_prism.agents.base_agent import BaseAgent

class TimeShift1YrAgent(BaseAgent):
    name = "time_shift_1yr"
    cluster = "simulation"
    keywords = ["future", "1 year", "projection"]
    
    @property
    def system_prompt(self) -> str:
        return "Project the situation at a 1-year horizon."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
What is the state in 1 year?
Respond ONLY in JSON: {{"horizon": "1yr", "state": str, "risks": [str], "confidence": float}}\"\"\"

class FailureModeSimulationAgent(BaseAgent):
    name = "failure_simulation"
    cluster = "simulation"
    keywords = ["failure", "pre-mortem", "disaster"]
    
    @property
    def system_prompt(self) -> str:
        return "Perform a pre-mortem failure simulation."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
Assume it failed. Why?
Respond ONLY in JSON: {{"failure_reason": str, "warning_signs": [str], "confidence": float}}\"\"\"
