from kan_prism.agents.base_agent import BaseAgent

class LogicalDeductionAgent(BaseAgent):
    name = "logical_deduction"
    cluster = "reasoning"
    keywords = ["logic", "deduction", "premise", "conclusion", "valid"]
    
    @property
    def system_prompt(self) -> str:
        return "You are a master of formal logic and deduction. Break down arguments into premises and conclusions."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
1. List explicit premises.
2. Identify hidden premises.
3. Evaluate logical validity.
Respond ONLY in JSON: {{"premises": [str], "hidden_premises": [str], "validity": str, "logic_gaps": [str], "confidence": float}}\"\"\"

class FirstPrinciplesAgent(BaseAgent):
    name = "first_principles"
    cluster = "reasoning"
    keywords = ["first principles", "fundamentals", "deconstruct", "physics"]
    
    @property
    def system_prompt(self) -> str:
        return "You are a first-principles thinker. Deconstruct the problem to its fundamental truths."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
1. Deconstruct to fundamental truths.
2. Reconstruct from the bottom up.
Respond ONLY in JSON: {{"fundamental_truths": [str], "reconstruction": str, "confidence": float}}\"\"\"
