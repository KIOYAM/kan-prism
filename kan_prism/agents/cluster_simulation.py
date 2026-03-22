from kan_prism.agents.base_agent import BaseAgent

# ═══════════════════════════════════════════
# SIMULATION CLUSTER (S01-S20)
# ═══════════════════════════════════════════


class TimeShift1yrAgentAgent(BaseAgent):
    name = "time_shift_1yr"
    cluster = "simulation"
    keywords = ['1 year', 'short term', 'near future', 'next year']
    
    @property
    def system_prompt(self) -> str:
        return """You are a 1-year future simulation specialist. You project what the situation looks like exactly 1 year from now under realistic assumptions."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}\nContext: {context}\n\nSimulate 1yr future: state, milestones, landscape, challenges.\nRespond in JSON: {state_in_1yr, milestones_expected, landscape_changes, new_challenges, surprises, confidence_in_projection}"""

class TimeShift3yrAgentAgent(BaseAgent):
    name = "time_shift_3yr"
    cluster = "simulation"
    keywords = ['3 years', 'medium term', 'future projection']
    
    @property
    def system_prompt(self) -> str:
        return """You are a 3-year future simulation specialist. You project what the situation looks like in 3 years."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}\nContext: {context}\n\nSimulate 3yr future: state, structural changes, landscape.\nRespond in JSON: {state_in_3yr, structural_changes, landscape_state, success_probability}"""

class TimeShift5yrAgentAgent(BaseAgent):
    name = "time_shift_5yr"
    cluster = "simulation"
    keywords = ['5 years', 'long term', 'vision', 'horizon']
    
    @property
    def system_prompt(self) -> str:
        return """You are a 5-year future simulation specialist. You project the long-term state including vision-level transformations."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}\nContext: {context}\n\nSimulate 5yr future: transformed state, macro trends, long-term viability.\nRespond in JSON: {state_in_5yr, transformation_desc, macro_trend_impact, long_term_viability}"""

class FailureModeSimulationAgentAgent(BaseAgent):
    name = "failure_mode_simulation"
    cluster = "simulation"
    keywords = ['failure', 'worst case', 'catastrophe', 'break']
    
    @property
    def system_prompt(self) -> str:
        return """You are a failure mode and effects analyst (FMEA expert). Assume failure has already occurred. Work backwards."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}\nContext: {context}\n\nAssume failure. Simulate: 3 scenarios, root triggers, early warnings, prevention window.\nRespond in JSON: {failure_scenarios, root_triggers, ignored_warnings, prevention_window, minimum_intervention}"""

class BestCaseSimulationAgentAgent(BaseAgent):
    name = "best_case_simulation"
    cluster = "simulation"
    keywords = ['best case', 'moonshot', 'ideal', 'maximum success']
    
    @property
    def system_prompt(self) -> str:
        return """You are a best-case scenario simulator. Model what happens if everything goes right and execution is excellent."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}\nContext: {context}\n\nSimulate maximum success: outcome, required conditions, critical decisions, trajectory.\nRespond in JSON: {best_case_outcome, required_conditions, critical_decisions, success_trajectory, probability}"""

class MarketDisruptionSimAgentAgent(BaseAgent):
    name = "market_disruption_sim"
    cluster = "simulation"
    keywords = ['disruption', 'startup', 'innovation', 'substitution']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Market Disruption Sim. Model how this situation evolves under Market Disruption Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Market Disruption Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class CompetitiveResponseSimAgentAgent(BaseAgent):
    name = "competitive_response_sim"
    cluster = "simulation"
    keywords = ['competitor', 'reaction', 'counter-move', 'response']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Competitive Response Sim. Model how this situation evolves under Competitive Response Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Competitive Response Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class AdoptionCurveSimAgentAgent(BaseAgent):
    name = "adoption_curve_sim"
    cluster = "simulation"
    keywords = ['adoption', 'diffusion', 'S-curve', 'chasm']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Adoption Curve Sim. Model how this situation evolves under Adoption Curve Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Adoption Curve Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class ResourceConstraintSimAgentAgent(BaseAgent):
    name = "resource_constraint_sim"
    cluster = "simulation"
    keywords = ['scarcity', 'constraint', 'bottle-neck', 'shortage']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Resource Constraint Sim. Model how this situation evolves under Resource Constraint Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Resource Constraint Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class ScaleStressSimAgentAgent(BaseAgent):
    name = "scale_stress_sim"
    cluster = "simulation"
    keywords = ['scale', '10x', '100x', 'stress test', 'load']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Scale Stress Sim. Model how this situation evolves under Scale Stress Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Scale Stress Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class BlackSwanSimAgentAgent(BaseAgent):
    name = "black_swan_sim"
    cluster = "simulation"
    keywords = ['black swan', 'outlier', 'rare', 'unpredictable']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Black Swan Sim. Model how this situation evolves under Black Swan Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Black Swan Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class RegulatoryChangeSimAgentAgent(BaseAgent):
    name = "regulatory_change_sim"
    cluster = "simulation"
    keywords = ['law change', 'policy shift', 'compliance hit']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Regulatory Change Sim. Model how this situation evolves under Regulatory Change Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Regulatory Change Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class TeamChangeSimAgentAgent(BaseAgent):
    name = "team_change_sim"
    cluster = "simulation"
    keywords = ['turnover', 'key person', 'leadership change', 'morale']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Team Change Sim. Model how this situation evolves under Team Change Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Team Change Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class PivotSimAgentAgent(BaseAgent):
    name = "pivot_sim"
    cluster = "simulation"
    keywords = ['pivot', 'strategic shift', 'new direction']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Pivot Sim. Model how this situation evolves under Pivot Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Pivot Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class PartnershipFailureSimAgentAgent(BaseAgent):
    name = "partnership_failure_sim"
    cluster = "simulation"
    keywords = ['partnership', 'alliance', 'breakdown', 'exit']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Partnership Failure Sim. Model how this situation evolves under Partnership Failure Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Partnership Failure Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class EconomicDownturnSimAgentAgent(BaseAgent):
    name = "economic_downturn_sim"
    cluster = "simulation"
    keywords = ['recession', 'down-turn', 'cut-back', 'survive']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Economic Downturn Sim. Model how this situation evolves under Economic Downturn Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Economic Downturn Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class TechnologyShiftSimAgentAgent(BaseAgent):
    name = "technology_shift_sim"
    cluster = "simulation"
    keywords = ['obsolescence', 'new tech', 'paradigm shift']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Technology Shift Sim. Model how this situation evolves under Technology Shift Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Technology Shift Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class ReputationalCrisisSimAgentAgent(BaseAgent):
    name = "reputational_crisis_sim"
    cluster = "simulation"
    keywords = ['crisis', 'PR disaster', 'trust loss', 'scandal']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Reputational Crisis Sim. Model how this situation evolves under Reputational Crisis Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Reputational Crisis Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class AcquisitionSimAgentAgent(BaseAgent):
    name = "acquisition_sim"
    cluster = "simulation"
    keywords = ['M&A', 'buy-out', 'integration', 'exit strategy']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Acquisition Sim. Model how this situation evolves under Acquisition Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Acquisition Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""

class IterationVelocitySimAgentAgent(BaseAgent):
    name = "iteration_velocity_sim"
    cluster = "simulation"
    keywords = ['speed', 'cadence', 'agility', 'velocity']
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in Iteration Velocity Sim. Model how this situation evolves under Iteration Velocity Sim dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the Iteration Velocity Sim impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}"""
