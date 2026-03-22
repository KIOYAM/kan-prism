from dataclasses import dataclass
from typing import List, Optional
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
    success: bool = True

class CriticLoop:
    """
    KAN-PRISM Self-Critic Loop:
    - Minimum 2 iterations, maximum 3.
    - Iteration 1: Brutal critique of the debate result.
    - Iteration 2: Improvement based on critique.
    - Iteration 3 (Optional): Final refinement if quality threshold not met.
    
    RULE: MUST run at least 2 iterations. No shortcuts.
    """
    
    CRITIC_SYSTEM = """
    You are the KAN-PRISM Self-Critic. Your job is brutal quality control.
    Find every flaw, gap, and weakness in the current synthesis. 
    Be specific — vague criticism is useless.
    After critique, provide a significantly improved version that addresses every point.
    
    Respond in JSON: {
      "flaws": [str],
      "missing_insights": [str],
      "improved_synthesis": str,
      "quality_score": float,
      "improvements_made": [str]
    }
    """
    
    async def run(
        self,
        debate_result: DebateResult,
        agent_outputs: List[AgentOutput],
        min_iterations: int = 2,
        max_iterations: int = 3,
        quality_threshold: float = 0.85,
    ) -> CriticResult:
        """
        Execute the iterative self-critic loop.
        """
        current_synthesis = debate_result.final_synthesis or debate_result.verdict
        improvements_made = []
        initial_quality = 0.5  # Base quality estimate
        current_quality = initial_quality
        
        logger.info("critic_loop_start", min_iterations=min_iterations, max_iterations=max_iterations)
        
        try:
            for i in range(max_iterations):
                logger.info("critic_iteration_start", iteration=i+1)
                
                # We always run at least min_iterations.
                # After that, we check if we met the quality threshold.
                
                result = await gemini.generate(
                    system_prompt=self.CRITIC_SYSTEM,
                    user_prompt=f"""
                    Original Question: {debate_result.argument_position[:500]}... (truncated)
                    Current Synthesis to Critique and Improve:
                    {current_synthesis}
                    
                    Iteration: {i+1} of {max_iterations}
                    Current Quality Estimate: {current_quality:.2f}
                    
                    1. List specific flaws (be brutal)
                    2. List missing critical insights
                    3. Write an IMPROVED version that addresses all flaws
                    4. Rate the quality of your improved version (0.0-1.0)
                    """,
                    expect_json=True,
                )
                
                content = result["content"]
                new_synthesis = content.get("improved_synthesis", current_synthesis)
                new_quality = float(content.get("quality_score", current_quality))
                iteration_improvements = content.get("improvements_made", [])
                
                improvements_made.extend(iteration_improvements)
                
                logger.info(
                    "critic_iteration_complete",
                    iteration=i+1,
                    quality_before=current_quality,
                    quality_after=new_quality,
                    improvements=len(iteration_improvements),
                )
                
                current_synthesis = new_synthesis
                current_quality = new_quality
                
                # Check for early stop conditions after MIN iterations
                if i >= min_iterations - 1:
                    if current_quality >= quality_threshold:
                        logger.info("critic_loop_early_stop", quality=current_quality)
                        break
                    elif i == max_iterations - 1:
                        logger.info("critic_loop_max_reached", quality=current_quality)
            
            return CriticResult(
                iterations_completed=i + 1,
                initial_quality=initial_quality,
                final_quality=current_quality,
                improvement_delta=current_quality - initial_quality,
                improvements_made=improvements_made,
                final_synthesis=current_synthesis,
                success=True
            )
            
        except Exception as e:
            logger.error("critic_loop_failed", error=str(e))
            return CriticResult(
                iterations_completed=0,
                initial_quality=initial_quality,
                final_quality=current_quality,
                improvement_delta=0.0,
                improvements_made=[],
                final_synthesis=current_synthesis,
                success=False
            )

# Singleton critic loop
critic_loop = CriticLoop()
