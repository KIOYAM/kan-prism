from dataclasses import dataclass
from typing import List, Optional
from kan_prism.agents.base_agent import AgentOutput
from kan_prism.utils.gemini_client import gemini
from kan_prism.utils.logger import logger

@dataclass
class DebateResult:
    rounds_completed: int
    argument_position: str
    counter_position: str
    verdict: str
    winning_position: str          # argument | counter | draw | synthesis
    verdict_confidence: float
    final_synthesis: str
    success: bool = True

class DebateEngine:
    """
    KAN-PRISM Cross-Agent Debate Engine:
    - Round 1: Primary argument (based on top agent outputs)
    - Round 2: Counter-argument (adversarial challenge)
    - Round 3: Judge verdict (neutral, final synthesis)
    
    RULE: Debate MUST complete before final synthesis in the meta-controller flow.
    """
    
    ARGUMENT_SYSTEM = """
    You are presenting the PRIMARY CASE based on KAN-PRISM agent analysis.
    State the strongest argument clearly with evidence from the agent outputs.
    Be specific. Use the data. Build the absolute best case possible for the majority view.
    """
    
    COUNTER_SYSTEM = """
    You are delivering the COUNTERARGUMENT.
    Challenge the primary argument. Find its weaknesses, logical gaps, and ignored risks.
    Use contradicting evidence from the agent outputs.
    Be adversarial but honest. Your goal is to break the consensus.
    """
    
    JUDGE_SYSTEM = """
    You are the KAN-PRISM DEBATE JUDGE. You have heard both the argument and counterargument.
    Make a ruling: which position is stronger and why?
    Extract the ultimate truth from the tension between positions.
    Be decisive. Don't just say "both have merit" — make a hard call or a deep synthesis.
    
    Respond in JSON: {
      "verdict": str,
      "winning_position": str,
      "confidence": float,
      "synthesis": str
    }
    """
    
    async def run(
        self,
        agent_outputs: List[AgentOutput],
        input_text: str,
        rounds: int = 3,
    ) -> DebateResult:
        """
        Execute the 3-round debate.
        """
        completed_outputs = [o for o in agent_outputs if o.status == "completed"]
        
        if len(completed_outputs) < 2:
            logger.warning("insufficient_agents_for_debate", count=len(completed_outputs))
            return self._empty_debate_result("Insufficient agent outputs for a valid debate.")
        
        # Summarize agent outputs for debate context
        output_summary = self._summarize_outputs(completed_outputs)
        
        logger.info("debate_engine_start", rounds=rounds, agent_count=len(completed_outputs))
        
        try:
            # Round 1: Primary Argument
            arg_result = await gemini.generate(
                system_prompt=self.ARGUMENT_SYSTEM,
                user_prompt=f"Original question: {input_text}\n\nAgent analysis summary:\n{output_summary}\n\nBuild the primary argument.",
                expect_json=False,
            )
            argument = arg_result["content"].get("text", arg_result["raw_text"])
            
            # Round 2: Adversarial Counter-argument
            counter_result = await gemini.generate(
                system_prompt=self.COUNTER_SYSTEM,
                user_prompt=f"Original question: {input_text}\n\nPrimary argument:\n{argument}\n\nAgent analysis summary:\n{output_summary}\n\nDeliver the counterargument.",
                expect_json=False,
            )
            counter = counter_result["content"].get("text", counter_result["raw_text"])
            
            # Round 3: Neutral Judge Verdict
            judge_result = await gemini.generate(
                system_prompt=self.JUDGE_SYSTEM,
                user_prompt=f"Question: {input_text}\n\nARGUMENT:\n{argument}\n\nCOUNTERARGUMENT:\n{counter}\n\nDeliver your verdict.\nIMPORTANT: Respond in valid JSON.",
                expect_json=True,
            )
            verdict_data = judge_result["content"]
            
            return DebateResult(
                rounds_completed=3,
                argument_position=argument,
                counter_position=counter,
                verdict=verdict_data.get("verdict", ""),
                winning_position=verdict_data.get("winning_position", "synthesis"),
                verdict_confidence=float(verdict_data.get("confidence", 0.7)),
                final_synthesis=verdict_data.get("synthesis", ""),
                success=True
            )
            
        except Exception as e:
            logger.error("debate_engine_failed", error=str(e))
            return self._empty_debate_result(f"Debate failed: {str(e)}", success=False)
    
    def _summarize_outputs(self, outputs: List[AgentOutput]) -> str:
        """Summarize top agent outputs for the debate models."""
        lines = []
        # Sort by quality/relevance/confidence first?
        sorted_outputs = sorted(outputs, key=lambda x: x.confidence, reverse=True)
        
        for o in sorted_outputs[:15]:  # Process top 15 agents to stay within context limits
            lines.append(f"AGENT: {o.agent_name} ({o.cluster})\nCONFIDENCE: {o.confidence:.2f}\nOUTPUT: {str(o.structured_output)[:500]}")
            
        return "\n---\n".join(lines)
    
    def _empty_debate_result(self, error_msg: str, success: bool = False) -> DebateResult:
        return DebateResult(
            rounds_completed=0,
            argument_position="",
            counter_position="",
            verdict=error_msg,
            winning_position="none",
            verdict_confidence=0.0,
            final_synthesis="",
            success=success
        )

# Singleton debate engine
debate_engine = DebateEngine()
