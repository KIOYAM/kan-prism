from dataclasses import dataclass
from typing import List
from kan_prism.agents.base_agent import AgentOutput
from kan_prism.core.debate_engine import DebateResult
from kan_prism.utils.gemini_client import gemini
from kan_prism.utils.logger import logger

@dataclass
class CriticResult:
    iterations_completed: int
    initial_quality: float
    final_quality: float
    improvement_delta: float
    improvements_made: List[str]
    final_synthesis: str

class CriticLoop:
    \"\"\"
    Self-Critic Loop: minimum 2 iterations.
    \"\"\"
    
    async def run(
        self,
        debate_result: DebateResult,
        agent_outputs: List[AgentOutput],
        min_iterations: int = 2,
    ) -> CriticResult:
        current_synthesis = debate_result.final_synthesis or debate_result.verdict
        quality = 0.6
        improvements = []
        
        for i in range(min_iterations):
            result = await gemini.generate(
                system_prompt="You are a rigorous self-critic. Find flaws and provide an improved version.",
                user_prompt=f"Synthesis to improve:\\n{current_synthesis}\\n\\nRespond in JSON: {{flaws: [str], improved_synthesis: str, quality_score: float, improvements: [str]}}",
                expect_json=True
            )
            c = result["content"]
            current_synthesis = c.get("improved_synthesis", current_synthesis)
            new_quality = float(c.get("quality_score", quality))
            improvements.extend(c.get("improvements", []))
            quality = new_quality
            
        return CriticResult(
            iterations_completed=min_iterations,
            initial_quality=0.6,
            final_quality=quality,
            improvement_delta=quality - 0.6,
            improvements_made=improvements,
            final_synthesis=current_synthesis
        )
