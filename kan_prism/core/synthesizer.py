from typing import List, Dict, Any
from kan_prism.agents.base_agent import AgentOutput
from kan_prism.utils.gemini_client import gemini
from kan_prism.utils.logger import logger

class MasterSynthesizer:
    """
    KAN-PRISM Master Synthesizer:
    Integrates all agent outputs, debate results, and simulation data into a final coherent narrative.
    
    RULE: Synthesis must be non-redundant and surface the most important insights.
    """
    
    SYNTHESIS_SYSTEM = """
    You are the KAN-PRISM Master Synthesizer. 
    You have received outputs from up to 40 specialized agents, a cross-agent debate, and multiple simulations.
    
    Your goal: Create a single, high-fidelity, actionable strategic narrative.
    - Resolve any remaining contradictions.
    - Highlight the most critical "hidden" insights.
    - Be decisive. Do not just list options. Recommend the best path.
    - Synthesize, don't summarize. Create a new, higher-level whole.
    
    Respond in JSON: {
      "executive_summary": str,
      "top_5_insights": [str],
      "strategic_recommendation": str,
      "key_tension_resolved": str,
      "implementation_roadmap": [str],
      "final_verdict": str
    }
    """
    
    async def synthesize(
        self,
        input_text: str,
        agent_outputs: List[AgentOutput],
        debate_summary: str,
        simulation_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Produce the final system output via a structured multi-stage synthesis.
        """
        logger.info("master_synthesis_start", agent_count=len(agent_outputs))
        
        # Prepare context
        completed_outputs = [o for o in agent_outputs if o.status == "completed"]
        agent_data_summary = self._summarize_for_synthesis(completed_outputs)
        
        try:
            result = await gemini.generate(
                system_prompt=self.SYNTHESIS_SYSTEM,
                user_prompt=f"""
                Original Question: {input_text}
                
                --- DEBATE VERDICT ---
                {debate_summary}
                
                --- SIMULATION DATA ---
                {str(simulation_data)}
                
                --- RAW AGENT INTELLIGENCE ---
                {agent_data_summary}
                """,
                expect_json=True
            )
            
            logger.info("master_synthesis_complete")
            return result["content"]
            
        except Exception as e:
            logger.error("master_synthesis_failed", error=str(e))
            return {
                "executive_summary": "Synthesis failed due to an internal error.",
                "error": str(e)
            }
            
    def _summarize_for_synthesis(self, outputs: List[AgentOutput]) -> str:
        """Condensed summary of all agents for the synthesizer context window."""
        lines = []
        for o in outputs:
            # Only include the meat of the output
            lines.append(f"[{o.agent_name}]: {str(o.structured_output)[:400]}")
        return "\n---\n".join(lines)

# Singleton synthesizer
master_synthesizer = MasterSynthesizer()
