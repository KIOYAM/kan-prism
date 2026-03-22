from kan_prism.agents.base_agent import AgentOutput
from kan_prism.core.debate_engine import DebateResult
from kan_prism.core.critic_loop import CriticResult
from kan_prism.utils.gemini_client import gemini

class Synthesizer:
    
    async def synthesize(
        self,
        agent_outputs: list[AgentOutput],
        debate_result: DebateResult,
        critic_result: CriticResult,
        simulations: dict,
        failures: list,
        gaps: list,
        input_text: str,
    ) -> str:
        
        top_insights = "\\n".join([
            f"[{o.agent_name}]: {str(o.structured_output)[:300]}"
            for o in agent_outputs if o.status == "completed"
        ][:10])
        
        result = await gemini.generate(
            system_prompt="You are the master synthesizer. Create the final, actionable, brutally honest synthesis.",
            user_prompt=f\"\"\"
Question: {input_text}
Insights: {top_insights}
Debate Verdict: {debate_result.verdict}
Critic Feedback: {str(critic_result.improvements_made)}
Time Projections: {str(simulations)}
Failure Modes: {str(failures)}
Gaps: {str(gaps)}
\"\"\",
            expect_json=False
        )
        return result["content"].get("text", critic_result.final_synthesis)

    async def detect_knowledge_gaps(
        self,
        agent_outputs: list[AgentOutput],
        intent: dict,
    ) -> list[str]:
        result = await gemini.generate(
            system_prompt="Identify what critical information is missing from this analysis.",
            user_prompt=f"Intent: {str(intent)}\\nAgents: {[o.agent_name for o in agent_outputs]}",
            expect_json=True
        )
        return result["content"].get("gaps", [])
