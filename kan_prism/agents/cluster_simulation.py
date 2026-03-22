from kan_prism.agents.base_agent import BaseAgent

# ═══════════════════════════════════════════
# SIMULATION CLUSTER (S01-S20)
# ═══════════════════════════════════════════

class TimeShift1YrAgent(BaseAgent):
    name = "time_shift_1yr"
    cluster = "simulation"
    keywords = ["future", "1 year", "projection", "horizon", "short-term"]
    weight = 1.0
    
    @property
    def system_prompt(self) -> str:
        return """You are a future state simulator specialized in the 1-year horizon.
Project what the situation looks like in exactly 12 months.
Be realistic — not optimistic, not pessimistic. What actually happens?"""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Project the state at 1 year from now:
1. What has changed vs today?
2. What milestones should have been hit by this point?
3. What does the landscape look like in 12 months?
4. What new challenges have emerged?
5. What is the probability of success at this 1-year mark?
Respond in JSON: {{"horizon": "1yr", "state_description": str, "milestones_expected": [str], "landscape_changes": [str], "new_challenges": [str], "success_probability": float}}"""

class TimeShift3YrAgent(BaseAgent):
    name = "time_shift_3yr"
    cluster = "simulation"
    keywords = ["future", "3 years", "projection", "horizon", "medium-term"]
    weight = 0.95
    
    @property
    def system_prompt(self) -> str:
        return """You are a future state simulator specialized in the 3-year horizon.
Project what the situation looks like in 3 years. Focus on structural shifts."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Project the state at 3 years from now:
1. What structural changes have occurred?
2. What is the competitive/environmental landscape?
3. What has become obsolete by this point?
4. What are the major outcomes (positive or negative)?
5. What is the success probability at this 3-year mark?
Respond in JSON: {{"horizon": "3yr", "state_description": str, "structural_changes": [str], "landscape_state": str, "obsolescence_list": [str], "success_probability": float}}"""

class TimeShift5YrAgent(BaseAgent):
    name = "time_shift_5yr"
    cluster = "simulation"
    keywords = ["future", "5 years", "projection", "horizon", "long-term", "vision"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return """You are a future state simulator specialized in the 5-year horizon.
Project the long-term state. Think about industry-level or life-level transformations."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Project the state at 5 years from now:
1. What is the transformed state of this situation?
2. What macro-trends have fully played out?
3. What is the long-term viability assessment?
4. What are the 2nd and 3rd order effects that are now visible?
5. What is the success probability at this 5-year mark?
Respond in JSON: {{"horizon": "5yr", "transformed_state": str, "macro_trends_impact": [str], "viability_assessment": str, "n_order_effects": [str], "success_probability": float}}"""

class FailureModeSimulationAgent(BaseAgent):
    name = "failure_mode_simulation"
    cluster = "simulation"
    keywords = ["failure", "FMEA", "break", "crash", "wrong", "pre-mortem", "disaster", "risk"]
    weight = 1.0
    
    @property
    def system_prompt(self) -> str:
        return """You are a failure mode and effects analyst (FMEA expert).
You simulate how systems fail in realistic, detailed ways.
Assume failure has already occurred. Work backwards to understand why."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Assume this has failed catastrophically. Simulate the failure:
1. The 3 most likely failure scenarios (with narrative)
2. What was the actual root trigger in each scenario?
3. What early warning signs were ignored?
4. At what point was the failure still preventable?
5. What would have been the minimum intervention to prevent it?
Respond in JSON: {{"failure_scenarios": [str], "root_triggers": [str], "ignored_warnings": [str], "prevention_window": str, "minimum_intervention": str}}"""

class BestCaseSimulationAgent(BaseAgent):
    name = "best_case_simulation"
    cluster = "simulation"
    keywords = ["best case", "optimal", "maximum", "ideal", "perfect", "moonshot", "vision"]
    weight = 0.85
    
    @property
    def system_prompt(self) -> str:
        return """You are a best-case scenario simulator. Not delusional optimism —
but what actually happens if everything goes right and execution is excellent?"""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Simulate the best-realistic-case scenario:
1. What does maximum success look like specifically?
2. What conditions must be true for this to happen?
3. What key decisions must be made correctly?
4. What does the trajectory look like from now to success?
5. What is the probability of this best case actually occurring?
Respond in JSON: {{"best_case_outcome": str, "required_conditions": [str], "critical_decisions": [str], "success_trajectory": [str], "probability": float, "what_makes_it_real": str}}"""

class MarketDisruptionSimAgent(BaseAgent):
    name = "market_disruption_sim"
    cluster = "simulation"
    keywords = ['market', 'disruption', 'change', 'shift', 'new entrant']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class CompetitiveResponseSimAgent(BaseAgent):
    name = "competitive_response_sim"
    cluster = "simulation"
    keywords = ['competition', 'response', 'retaliation', 'move', 'counter-move']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class AdoptionCurveSimAgent(BaseAgent):
    name = "adoption_curve_sim"
    cluster = "simulation"
    keywords = ['adoption', 'curve', 'diffusion', 'users', 'growth']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class ResourceConstraintSimAgent(BaseAgent):
    name = "resource_constraint_sim"
    cluster = "simulation"
    keywords = ['resource', 'constraint', 'scarcity', 'lack', 'limit']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class ScaleStressSimAgent(BaseAgent):
    name = "scale_stress_sim"
    cluster = "simulation"
    keywords = ['scale', 'stress', '10x', '100x', 'load', 'capacity']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class BlackSwanSimAgent(BaseAgent):
    name = "black_swan_sim"
    cluster = "simulation"
    keywords = ['black swan', 'unexpected', 'outlier', 'impact', 'extreme']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class RegulatoryChangeSimAgent(BaseAgent):
    name = "regulatory_change_sim"
    cluster = "simulation"
    keywords = ['regulatory', 'law', 'change', 'policy', 'government']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class TeamChangeSimAgent(BaseAgent):
    name = "team_change_sim"
    cluster = "simulation"
    keywords = ['team', 'change', 'turnover', 'key person', 'leadership']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class PivotSimAgent(BaseAgent):
    name = "pivot_sim"
    cluster = "simulation"
    keywords = ['pivot', 'strategy change', 'direction', 'adaptation']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class PartnershipFailureSimAgent(BaseAgent):
    name = "partnership_failure_sim"
    cluster = "simulation"
    keywords = ['partnership', 'failure', 'breakdown', 'alliance', 'trust']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class EconomicDownturnSimAgent(BaseAgent):
    name = "economic_downturn_sim"
    cluster = "simulation"
    keywords = ['economy', 'downturn', 'recession', 'financial', 'crisis']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class TechnologyShiftSimAgent(BaseAgent):
    name = "technology_shift_sim"
    cluster = "simulation"
    keywords = ['technology', 'shift', 'obsolete', 'innovation', 'next gen']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class ReputationalCrisisSimAgent(BaseAgent):
    name = "reputational_crisis_sim"
    cluster = "simulation"
    keywords = ['reputation', 'crisis', 'PR', 'brand', 'trust', 'public']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class AcquisitionSimAgent(BaseAgent):
    name = "acquisition_sim"
    cluster = "simulation"
    keywords = ['acquisition', 'M&A', 'buy', 'sell', 'exit', 'merge']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""

class IterationVelocitySimAgent(BaseAgent):
    name = "iteration_velocity_sim"
    cluster = "simulation"
    keywords = ['iteration', 'velocity', 'speed', 'agile', 'learning rate']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {"scenario_description": str, "key_dynamics": [str], "simulation_outcome": str, "risks_revealed": [str], "preparation_strategy": str}"""
