from dataclasses import dataclass
from typing import List
from kan_prism.agents.base_agent import AgentOutput
from kan_prism.utils.gemini_client import gemini
from kan_prism.utils.logger import logger

@dataclass
class DebateResult:
    rounds_completed: int
    argument_position: str
    counter_position: str
    verdict: str
    winning_position: str
    verdict_confidence: float
    final_synthesis: str

class DebateEngine:
    \"\"\"
    3-round cross-agent debate.
    \"\"\"
    
    async def run(
        self,
        agent_outputs: List[AgentOutput],
        input_text: str,
        rounds: int = 3,
    ) -> DebateResult:
        completed_outputs = [o for o in agent_outputs if o.status == "completed"]
        if len(completed_outputs) < 2:
            return DebateResult(0, "", "", "Insufficient outputs", "synthesis", 0.5, "")
        
        output_summary = "\\n---\\n".join([f"[{o.agent_name}]: {str(o.structured_output)[:300]}" for o in completed_outputs[:15]])
        
        # Round 1: Argument
        arg_result = await gemini.generate(
            system_prompt="Present the PRIMARY CASE based on agent analysis.",
            user_prompt=f"Question: {input_text}\\n\\nAnalysis:\\n{output_summary}",
            expect_json=False
        )
        argument = arg_result["content"].get("text", "")
        
        # Round 2: Counter
        counter_result = await gemini.generate(
            system_prompt="Present the COUNTERARGUMENT challenging the primary case.",
            user_prompt=f"Question: {input_text}\\n\\nArgument:\\n{argument}\\n\\nAnalysis:\\n{output_summary}",
            expect_json=False
        )
        counter = counter_result["content"].get("text", "")
        
        # Round 3: Judge
        judge_result = await gemini.generate(
            system_prompt="Deliver a final verdict as a DEBATE JUDGE.",
            user_prompt=f"Question: {input_text}\\n\\nARGUMENT:\\n{argument}\\n\\nCOUNTER:\\n{counter}\\n\\nRespond in JSON: {{verdict, winning_position, confidence, synthesis}}",
            expect_json=True
        )
        v = judge_result["content"]
        
        return DebateResult(
            rounds_completed=3,
            argument_position=argument,
            counter_position=counter,
            verdict=v.get("verdict", ""),
            winning_position=v.get("winning_position", "synthesis"),
            verdict_confidence=float(v.get("confidence", 0.7)),
            final_synthesis=v.get("synthesis", "")
        )
