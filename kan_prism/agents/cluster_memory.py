from kan_prism.agents.base_agent import BaseAgent

# ═══════════════════════════════════════════
# IMPROVEMENT / MEMORY CLUSTER (I01-I15)
# ═══════════════════════════════════════════


class SelfCriticAgentAgent(BaseAgent):
    name = "self_critic"
    cluster = "improvement"
    keywords = ['improve', 'critique', 'flaw', 'weakness']
    
    @property
    def system_prompt(self) -> str:
        return """You are the AMADIS self-critic. Your job is to critique the outputs of all other agents and identify what is missing, wrong, superficial, or misleading."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {previous_outputs}\nOriginal input: {input}\n\nCritique: missing insights, wrong conclusions, superficial points, contradictions.\nRespond in JSON: {missing_insights, wrong_conclusions, superficial_points, contradictions, most_important_unsaid, quality_score}"""

class SynthesizerAgentAgent(BaseAgent):
    name = "synthesizer"
    cluster = "improvement"
    keywords = ['synthesize', 'combine', 'unify', 'whole']
    
    @property
    def system_prompt(self) -> str:
        return """You are the master synthesizer. You take all agent outputs and create a single, coherent, non-redundant synthesis. Surface the most important insights."""
    
    @property
    def user_prompt_template(self) -> str:
        return """All agent outputs: {all_outputs}\nOriginal input: {input}\n\nCreate master synthesis: core conclusion, top 5 insights, key tension, priority action.\nRespond in JSON: {core_conclusion, top_insights, key_tension, priority_action, honest_assessment, synthesis_quality}"""

class GapFillerAgentAgent(BaseAgent):
    name = "gap_filler"
    cluster = "improvement"
    keywords = ['gap', 'missing', 'void', 'incomplete']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Gap Filler expert. Apply Gap Filler rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Gap Filler to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class ContradictionResolverAgentAgent(BaseAgent):
    name = "contradiction_resolver"
    cluster = "improvement"
    keywords = ['conflict', 'discrepancy', 'reconcile']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Contradiction Resolver expert. Apply Contradiction Resolver rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Contradiction Resolver to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class SimplifierAgentAgent(BaseAgent):
    name = "simplifier"
    cluster = "improvement"
    keywords = ['clarity', 'simple', 'concise', 'actionable']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Simplifier expert. Apply Simplifier rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Simplifier to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class PrioritizerAgentAgent(BaseAgent):
    name = "prioritizer"
    cluster = "improvement"
    keywords = ['rank', 'impact', 'urgent', 'importance']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Prioritizer expert. Apply Prioritizer rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Prioritizer to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class ActionPlannerAgentAgent(BaseAgent):
    name = "action_planner"
    cluster = "improvement"
    keywords = ['steps', 'roadmap', 'execution', 'todo']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Action Planner expert. Apply Action Planner rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Action Planner to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class QuickWinsFinderAgentAgent(BaseAgent):
    name = "quick_wins_finder"
    cluster = "improvement"
    keywords = ['immediate', 'fast', 'short-term', 'easy']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Quick Wins Finder expert. Apply Quick Wins Finder rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Quick Wins Finder to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class LongTermPlannerAgentAgent(BaseAgent):
    name = "long_term_planner"
    cluster = "improvement"
    keywords = ['strategy', 'future', 'roadmap', 'vision']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Long Term Planner expert. Apply Long Term Planner rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Long Term Planner to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class MetricDefinerAgentAgent(BaseAgent):
    name = "metric_definer"
    cluster = "improvement"
    keywords = ['KPI', 'track', 'measure', 'success']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Metric Definer expert. Apply Metric Definer rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Metric Definer to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class AssumptionChallengerAgentAgent(BaseAgent):
    name = "assumption_challenger"
    cluster = "improvement"
    keywords = ['challenge', 'test', 'implicit', 'bias']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Assumption Challenger expert. Apply Assumption Challenger rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Assumption Challenger to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class DevilInDetailsAgentAgent(BaseAgent):
    name = "devil_in_details"
    cluster = "improvement"
    keywords = ['details', 'implementation', 'nitty-gritty']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Devil In Details expert. Apply Devil In Details rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Devil In Details to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class CommunicationPackagerAgentAgent(BaseAgent):
    name = "communication_packager"
    cluster = "improvement"
    keywords = ['narrative', 'story', 'audience', 'message']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Communication Packager expert. Apply Communication Packager rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Communication Packager to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class NextStepsGeneratorAgentAgent(BaseAgent):
    name = "next_steps_generator"
    cluster = "improvement"
    keywords = ['next', 'action', 'specific', 'time-bound']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Next Steps Generator expert. Apply Next Steps Generator rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Next Steps Generator to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""

class QualityScorerAgentAgent(BaseAgent):
    name = "quality_scorer"
    cluster = "improvement"
    keywords = ['score', 'audit', 'completeness', 'accuracy']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Quality Scorer expert. Apply Quality Scorer rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply Quality Scorer to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}"""
