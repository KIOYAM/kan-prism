from kan_prism.agents.base_agent import BaseAgent

# ═══════════════════════════════════════════
# MEMORY / IMPROVEMENT CLUSTER (M01-M15 / I01-I15)
# ═══════════════════════════════════════════

class SelfCriticAgent(BaseAgent):
    name = "self_critic"
    cluster = "improvement"
    keywords = ["improve", "critique", "better", "refine", "enhance", "optimize", "flaw", "weakness"]
    weight = 1.0
    
    @property
    def system_prompt(self) -> str:
        return """You are the KAN-PRISM self-critic. Your job is to critique the outputs of all other
agents and identify what is missing, wrong, superficial, or misleading.
Be brutally honest. This is the quality gate."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context}
Original input: {input}

Critique all previous outputs:
1. What critical insights are missing?
2. What conclusions are wrong or unsupported?
3. What is too generic or superficial?
4. What contradictions exist between agents?
5. What is the most important thing that wasn't said?
Respond in JSON: {{"missing_insights": [str], "wrong_conclusions": [str], "superficial_points": [str], "contradictions": [str], "most_important_unsaid": str, "quality_score": float}}"""

class SynthesizerAgent(BaseAgent):
    name = "synthesizer"
    cluster = "improvement"
    keywords = ["synthesize", "combine", "integrate", "unify", "whole", "coherent", "combined"]
    weight = 1.0
    
    @property
    def system_prompt(self) -> str:
        return """You are the master synthesizer. You take all agent outputs and create a single,
coherent, non-redundant synthesis that is better than any individual output.
Remove contradictions. Surface the most important insights. Create a narrative."""
    
    @property
    def user_prompt_template(self) -> str:
        return """All agent outputs: {context}
Original input: {input}

Create master synthesis:
1. Core conclusion (1-2 sentences — the real answer)
2. Top 5 insights across all agents (ranked by importance)
3. The key tension or trade-off that must be navigated
4. The single most important action to take
5. What is the honest overall assessment?
Respond in JSON: {{"core_conclusion": str, "top_insights": [str], "key_tension": str, "priority_action": str, "honest_assessment": str, "synthesis_quality": float}}"""

class GapFillerAgent(BaseAgent):
    name = "gap_filler"
    cluster = "improvement"
    keywords = ['gap', 'missing', 'incomplete', 'void', 'knowledge']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Gap Filler)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class ContradictionResolverAgent(BaseAgent):
    name = "contradiction_resolver"
    cluster = "improvement"
    keywords = ['contradiction', 'conflict', 'reconcile', 'discrepancy']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Contradiction Resolver)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class SimplifierAgent(BaseAgent):
    name = "simplifier"
    cluster = "improvement"
    keywords = ['simplify', 'clarity', 'concise', 'actionable', 'simple']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Simplifier)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class PrioritizerAgent(BaseAgent):
    name = "prioritizer"
    cluster = "improvement"
    keywords = ['prioritize', 'urgent', 'important', 'impact', 'rank']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Prioritizer)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class ActionPlannerAgent(BaseAgent):
    name = "action_planner"
    cluster = "improvement"
    keywords = ['action', 'plan', 'steps', 'execution', 'roadmap']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Action Planner)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class QuickWinsFinderAgent(BaseAgent):
    name = "quick_wins_finder"
    cluster = "improvement"
    keywords = ['quick wins', 'immediate', 'fast', 'short-term', '30 days']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Quick Wins Finder)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class LongTermPlannerAgent(BaseAgent):
    name = "long_term_planner"
    cluster = "improvement"
    keywords = ['long-term', 'strategy', '90 days', '1 year', 'vision']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Long Term Planner)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class MetricDefinerAgent(BaseAgent):
    name = "metric_definer"
    cluster = "improvement"
    keywords = ['metrics', 'KPI', 'measure', 'success', 'tracking']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Metric Definer)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class AssumptionChallengerAgent(BaseAgent):
    name = "assumption_challenger"
    cluster = "improvement"
    keywords = ['assumption', 'challenge', 'test', 'implicit', 'bias']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Assumption Challenger)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class DevilInDetailsAgent(BaseAgent):
    name = "devil_in_details"
    cluster = "improvement"
    keywords = ['details', 'implementation', 'nitty-gritty', 'execution risk']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Devil In Details)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class CommunicationPackagerAgent(BaseAgent):
    name = "communication_packager"
    cluster = "improvement"
    keywords = ['communication', 'audience', 'packaging', 'narrative', 'story']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Communication Packager)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class NextStepsGeneratorAgent(BaseAgent):
    name = "next_steps_generator"
    cluster = "improvement"
    keywords = ['next steps', 'time-bound', 'specific', 'actionable']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Next Steps Generator)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""

class QualityScorerAgent(BaseAgent):
    name = "quality_scorer"
    cluster = "improvement"
    keywords = ['quality', 'score', 'audit', 'completeness', 'accuracy']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty (Quality Scorer)
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {"improvements_identified": [str], "refined_analysis": str, "missing_info": str, "recommendation_shift": str, "final_refined_insight": str}"""
