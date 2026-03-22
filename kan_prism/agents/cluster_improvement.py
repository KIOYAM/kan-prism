from kan_prism.agents.base_agent import BaseAgent

class SelfCriticAgent(BaseAgent):
    name = "self_critic"
    cluster = "improvement"
    keywords = ["critic", "review", "improve", "flaw", "feedback"]
    
    @property
    def system_prompt(self) -> str:
        return "You are a rigorous self-critic. Your goal is to find flaws, biases, and gaps in any analysis."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
Context: {context}
Critique the following synthesis. Identify 3 major flaws and suggest improvements.
Respond ONLY in JSON: {{"flaws": [str], "improvements": [str], "quality_score": float, "confidence": float}}\"\"\"

class SynthesizerAgent(BaseAgent):
    name = "synthesizer"
    cluster = "improvement"
    keywords = ["synthesis", "combine", "summarize", "master"]
    
    @property
    def system_prompt(self) -> str:
        return "You are the master synthesizer. Combine multiple agent outputs into a coherent, actionable final answer."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Inputs: {input}
Combine these insights into a master synthesis.
Respond ONLY in JSON: {{"synthesis": str, "key_points": [str], "conclusion": str, "confidence": float}}\"\"\"
