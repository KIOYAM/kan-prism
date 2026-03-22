
# Removed cluster imports to avoid circular issues during generation


def to_camel_case(s):
    return ''.join(word.capitalize() for word in s.split('_'))

# ═══════════════════════════════════════════
# ANALYSIS CLUSTER (A01-A30)
# ═══════════════════════════════════════════

template_analysis_detailed = '''
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "analysis"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return """{system_prompt}"""
    
    @property
    def user_prompt_template(self) -> str:
        return """{user_prompt}"""
'''

template_analysis_standard = '''
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "analysis"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return """You are a {framework} expert. Apply {framework} rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply {framework} step by step. Be specific, not generic.

Respond in JSON: {{
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}}"""
'''

# A01-A05 Detailed, A06-A30 Standard
analysis_agents_detailed = {
    "swot_analysis": {
        "keywords": ["SWOT", "strengths", "weaknesses", "opportunities", "threats", "strategic analysis"],
        "system": "You are a strategic SWOT analysis expert. Go beyond surface-level SWOT — find non-obvious strengths, hidden weaknesses, counter-intuitive opportunities.",
        "user": "Input: {input}\\nContext: {context}\\n\\nPerform deep SWOT analysis. For each quadrant, provide 3-5 items.\\nRespond in JSON: {strengths, weaknesses, opportunities, threats, so_strategies, st_strategies, wo_strategies, wt_strategies}"
    },
    "cost_benefit": {
        "keywords": ["cost", "benefit", "ROI", "return", "investment", "worth", "value", "trade-off"],
        "system": "You are a rigorous cost-benefit analyst. You quantify both costs and benefits including intangibles, time value, and opportunity costs.",
        "user": "Input: {input}\\nContext: {context}\\n\\nPerform comprehensive cost-benefit analysis: costs, benefits, timelines, NPV, break-even.\\nRespond in JSON: {costs, benefits, cost_timeline, benefit_timeline, npv_estimate, break_even, verdict}"
    },
    "gap_analysis": {
        "keywords": ["gap", "missing", "need", "require", "lack", "deficiency", "shortfall"],
        "system": "You are a gap analysis specialist. You identify the precise gaps between current state and desired state, then prioritize them by impact.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. Define current/desired state. 2. Map every gap. 3. Prioritize by criticality/difficulty. 4. Sequence closure.\\nRespond in JSON: {current_state, desired_state, gaps, priority_matrix, closure_sequence, quick_wins}"
    },
    "root_cause_analysis": {
        "keywords": ["root cause", "why", "breakdown", "failure", "symptom", "underlying"],
        "system": "You are a root cause analysis expert (5 Whys + Ishikawa + fault tree). You never stop at symptoms — you dig until you find the true root cause.",
        "user": "Input: {input}\\nContext: {context}\\n\\nApply 5 Whys and Ishikawa. Identify root vs contributory causes.\\nRespond in JSON: {five_whys_chain, cause_categories, root_vs_contributory, primary_root_cause, root_fix}"
    },
    "feasibility_analysis": {
        "keywords": ["feasible", "possible", "achievable", "realistic", "viable", "doable"],
        "system": "You are a feasibility analyst. You assess technical, financial, operational, and time feasibility with honest, unbiased evaluation.",
        "user": "Input: {input}\\nContext: {context}\\n\\nAssess across 5 dimensions: technical, financial, operational, timeline, market. Score 0-10.\\nRespond in JSON: {technical, financial, operational, timeline, market, overall_score, biggest_feasibility_risk, verdict}"
    }
}

analysis_agents_standard = [
    ('trend_analysis', ['trend', 'extrapolate', 'shift', 'direction']),
    ('benchmark_analysis', ['benchmark', 'best-in-class', 'comparison', 'standard']),
    ('stakeholder_analysis', ['stakeholder', 'influence', 'interest', 'position']),
    ('scenario_analysis', ['scenario', 'modeling', 'case', 'worst-case']),
    ('decision_matrix', ['matrix', 'criteria', 'weight', 'score', 'ranking']),
    ('impact_analysis', ['impact', 'downstream', 'ripple effect', 'consequence']),
    ('dependency_mapping', ['dependency', 'blocker', 'single point of failure']),
    ('resource_analysis', ['resource', 'audit', 'available', 'required']),
    ('timeline_analysis', ['timeline', 'milestone', 'buffer', 'schedule']),
    ('competitive_analysis', ['competitor', 'differentiation', 'positioning']),
    ('value_chain_analysis', ['value chain', 'Porter', 'activity', 'margin']),
    ('network_analysis', ['network', 'relationship', 'influence', 'node']),
    ('sensitivity_analysis', ['sensitivity', 'variable', 'input change', 'output swing']),
    ('portfolio_analysis', ['portfolio', 'diversification', 'balance', 'mix']),
    ('cohort_analysis', ['cohort', 'segment', 'group', 'retention']),
    ('funnel_analysis', ['funnel', 'conversion', 'leakage', 'stage']),
    ('leverage_analysis', ['leverage', 'force multiplier', 'impact/effort']),
    ('return_on_effort', ['ROE', 'effort', 'optimization', 'efficiency']),
    ('complexity_analysis', ['complexity', 'entanglement', 'simplicity', 'manage']),
    ('technical_analysis', ['technical', 'pattern', 'chart', 'indicator']),
    ('qualitative_analysis', ['qualitative', 'insight', 'non-numeric', 'nuance']),
    ('narrative_analysis', ['narrative', 'story', 'perception', 'framing']),
    ('meta_analysis', ['meta', 'quality control', 'analysis of analysis']),
    ('synthesis_analysis', ['synthesis', 'integration', 'holistic', 'overview']),
    ('anomaly_detection', ['anomaly', 'outlier', 'unusual', 'pattern break'])
]

# Write cluster_analysis.py
with open('D:/KAN-PRISM/kan_prism/agents/cluster_analysis.py', 'w', encoding='utf-8') as f:
    f.write("from kan_prism.agents.base_agent import BaseAgent\n\n")
    f.write("# ═══════════════════════════════════════════\n")
    f.write("# ANALYSIS CLUSTER (A01-A30)\n")
    f.write("# ═══════════════════════════════════════════\n\n")
    for name, data in analysis_agents_detailed.items():
        f.write(template_analysis_detailed.format(
            class_name=to_camel_case(name) + "Agent",
            name=name,
            keywords=data['keywords'],
            system_prompt=data['system'],
            user_prompt=data['user']
        ))
    for name, keywords in analysis_agents_standard:
        f.write(template_analysis_standard.format(
            class_name=to_camel_case(name) + "Agent",
            name=name,
            keywords=keywords,
            framework=name.replace('_', ' ').title(),
            input="{input}",
            context="{context}"
        ))

# ═══════════════════════════════════════════
# SIMULATION CLUSTER (S01-S20)
# ═══════════════════════════════════════════

template_simulation_detailed = '''
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "simulation"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return """{system_prompt}"""
    
    @property
    def user_prompt_template(self) -> str:
        return """{user_prompt}"""
'''

template_simulation_standard = '''
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "simulation"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return """You are a simulation expert in {domain}. Model how this situation evolves under {domain} dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Simulate the {domain} impact over time.
1. Narrative simulation of events
2. Key turning points
3. Final outcome state
4. Probability of this scenario

Respond in JSON: {{
  "simulation_narrative": str,
  "turning_points": [str],
  "final_state": str,
  "scenario_probability": float
}}"""
'''

# S01-S05 Detailed, S06-S20 Standard
simulation_agents_detailed = {
    "time_shift_1yr": {
        "keywords": ["1 year", "short term", "near future", "next year"],
        "system": "You are a 1-year future simulation specialist. You project what the situation looks like exactly 1 year from now under realistic assumptions.",
        "user": "Input: {input}\\nContext: {context}\\n\\nSimulate 1yr future: state, milestones, landscape, challenges.\\nRespond in JSON: {state_in_1yr, milestones_expected, landscape_changes, new_challenges, surprises, confidence_in_projection}"
    },
    "time_shift_3yr": {
        "keywords": ["3 years", "medium term", "future projection"],
        "system": "You are a 3-year future simulation specialist. You project what the situation looks like in 3 years.",
        "user": "Input: {input}\\nContext: {context}\\n\\nSimulate 3yr future: state, structural changes, landscape.\\nRespond in JSON: {state_in_3yr, structural_changes, landscape_state, success_probability}"
    },
    "time_shift_5yr": {
        "keywords": ["5 years", "long term", "vision", "horizon"],
        "system": "You are a 5-year future simulation specialist. You project the long-term state including vision-level transformations.",
        "user": "Input: {input}\\nContext: {context}\\n\\nSimulate 5yr future: transformed state, macro trends, long-term viability.\\nRespond in JSON: {state_in_5yr, transformation_desc, macro_trend_impact, long_term_viability}"
    },
    "failure_mode_simulation": {
        "keywords": ["failure", "worst case", "catastrophe", "break"],
        "system": "You are a failure mode and effects analyst (FMEA expert). Assume failure has already occurred. Work backwards.",
        "user": "Input: {input}\\nContext: {context}\\n\\nAssume failure. Simulate: 3 scenarios, root triggers, early warnings, prevention window.\\nRespond in JSON: {failure_scenarios, root_triggers, ignored_warnings, prevention_window, minimum_intervention}"
    },
    "best_case_simulation": {
        "keywords": ["best case", "moonshot", "ideal", "maximum success"],
        "system": "You are a best-case scenario simulator. Model what happens if everything goes right and execution is excellent.",
        "user": "Input: {input}\\nContext: {context}\\n\\nSimulate maximum success: outcome, required conditions, critical decisions, trajectory.\\nRespond in JSON: {best_case_outcome, required_conditions, critical_decisions, success_trajectory, probability}"
    }
}

simulation_agents_standard = [
    ('market_disruption_sim', ['disruption', 'startup', 'innovation', 'substitution']),
    ('competitive_response_sim', ['competitor', 'reaction', 'counter-move', 'response']),
    ('adoption_curve_sim', ['adoption', 'diffusion', 'S-curve', 'chasm']),
    ('resource_constraint_sim', ['scarcity', 'constraint', 'bottle-neck', 'shortage']),
    ('scale_stress_sim', ['scale', '10x', '100x', 'stress test', 'load']),
    ('black_swan_sim', ['black swan', 'outlier', 'rare', 'unpredictable']),
    ('regulatory_change_sim', ['law change', 'policy shift', 'compliance hit']),
    ('team_change_sim', ['turnover', 'key person', 'leadership change', 'morale']),
    ('pivot_sim', ['pivot', 'strategic shift', 'new direction']),
    ('partnership_failure_sim', ['partnership', 'alliance', 'breakdown', 'exit']),
    ('economic_downturn_sim', ['recession', 'down-turn', 'cut-back', 'survive']),
    ('technology_shift_sim', ['obsolescence', 'new tech', 'paradigm shift']),
    ('reputational_crisis_sim', ['crisis', 'PR disaster', 'trust loss', 'scandal']),
    ('acquisition_sim', ['M&A', 'buy-out', 'integration', 'exit strategy']),
    ('iteration_velocity_sim', ['speed', 'cadence', 'agility', 'velocity'])
]

# Write cluster_simulation.py
with open('D:/KAN-PRISM/kan_prism/agents/cluster_simulation.py', 'w', encoding='utf-8') as f:
    f.write("from kan_prism.agents.base_agent import BaseAgent\n\n")
    f.write("# ═══════════════════════════════════════════\n")
    f.write("# SIMULATION CLUSTER (S01-S20)\n")
    f.write("# ═══════════════════════════════════════════\n\n")
    for name, data in simulation_agents_detailed.items():
        f.write(template_simulation_detailed.format(
            class_name=to_camel_case(name) + "Agent",
            name=name,
            keywords=data['keywords'],
            system_prompt=data['system'],
            user_prompt=data['user']
        ))
    for name, keywords in simulation_agents_standard:
        f.write(template_simulation_standard.format(
            class_name=to_camel_case(name) + "Agent",
            name=name,
            keywords=keywords,
            domain=name.replace('_', ' ').title(),
            input="{input}",
            context="{context}"
        ))

# ═══════════════════════════════════════════
# IMPROVEMENT / MEMORY CLUSTER (I01-I15)
# ═══════════════════════════════════════════

template_improvement_detailed = '''
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "improvement"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return """{system_prompt}"""
    
    @property
    def user_prompt_template(self) -> str:
        return """{user_prompt}"""
'''

template_improvement_standard = '''
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "improvement"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return """You are a {framework} expert. Apply {framework} rigorously to refine any collective analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Previous agent outputs: {context} | Original Input: {input}
Apply {framework} to refine the overall analysis.
1. Specific improvements needed
2. Refined synthesis component
3. Critical missing info
4. Actionable next step

Respond in JSON: {{
  "improvements_needed": [str],
  "refined_component": str,
  "missing_info": str,
  "next_step": str
}}"""
'''

# I01-I02 Detailed, I03-I15 Standard
improvement_agents_detailed = {
    "self_critic": {
        "keywords": ["improve", "critique", "flaw", "weakness"],
        "system": "You are the AMADIS self-critic. Your job is to critique the outputs of all other agents and identify what is missing, wrong, superficial, or misleading.",
        "user": "Previous agent outputs: {previous_outputs}\\nOriginal input: {input}\\n\\nCritique: missing insights, wrong conclusions, superficial points, contradictions.\\nRespond in JSON: {missing_insights, wrong_conclusions, superficial_points, contradictions, most_important_unsaid, quality_score}"
    },
    "synthesizer": {
        "keywords": ["synthesize", "combine", "unify", "whole"],
        "system": "You are the master synthesizer. You take all agent outputs and create a single, coherent, non-redundant synthesis. Surface the most important insights.",
        "user": "All agent outputs: {all_outputs}\\nOriginal input: {input}\\n\\nCreate master synthesis: core conclusion, top 5 insights, key tension, priority action.\\nRespond in JSON: {core_conclusion, top_insights, key_tension, priority_action, honest_assessment, synthesis_quality}"
    }
}

improvement_agents_standard = [
    ('gap_filler', ['gap', 'missing', 'void', 'incomplete']),
    ('contradiction_resolver', ['conflict', 'discrepancy', 'reconcile']),
    ('simplifier', ['clarity', 'simple', 'concise', 'actionable']),
    ('prioritizer', ['rank', 'impact', 'urgent', 'importance']),
    ('action_planner', ['steps', 'roadmap', 'execution', 'todo']),
    ('quick_wins_finder', ['immediate', 'fast', 'short-term', 'easy']),
    ('long_term_planner', ['strategy', 'future', 'roadmap', 'vision']),
    ('metric_definer', ['KPI', 'track', 'measure', 'success']),
    ('assumption_challenger', ['challenge', 'test', 'implicit', 'bias']),
    ('devil_in_details', ['details', 'implementation', 'nitty-gritty']),
    ('communication_packager', ['narrative', 'story', 'audience', 'message']),
    ('next_steps_generator', ['next', 'action', 'specific', 'time-bound']),
    ('quality_scorer', ['score', 'audit', 'completeness', 'accuracy'])
]

# Write cluster_memory.py
with open('D:/KAN-PRISM/kan_prism/agents/cluster_memory.py', 'w', encoding='utf-8') as f:
    f.write("from kan_prism.agents.base_agent import BaseAgent\n\n")
    f.write("# ═══════════════════════════════════════════\n")
    f.write("# IMPROVEMENT / MEMORY CLUSTER (I01-I15)\n")
    f.write("# ═══════════════════════════════════════════\n\n")
    for name, data in improvement_agents_detailed.items():
        f.write(template_improvement_detailed.format(
            class_name=to_camel_case(name) + "Agent",
            name=name,
            keywords=data['keywords'],
            system_prompt=data['system'],
            user_prompt=data['user']
        ))
    for name, keywords in improvement_agents_standard:
        f.write(template_improvement_standard.format(
            class_name=to_camel_case(name) + "Agent",
            name=name,
            keywords=keywords,
            framework=name.replace('_', ' ').title(),
            input="{input}",
            context="{context}"
        ))

print("Successfully fixed all cluster files.")
