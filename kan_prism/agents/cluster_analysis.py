from kan_prism.agents.base_agent import BaseAgent

# ═══════════════════════════════════════════
# ANALYSIS CLUSTER (A01-A30)
# ═══════════════════════════════════════════


class SwotAnalysisAgentAgent(BaseAgent):
    name = "swot_analysis"
    cluster = "analysis"
    keywords = ['SWOT', 'strengths', 'weaknesses', 'opportunities', 'threats', 'strategic analysis']
    
    @property
    def system_prompt(self) -> str:
        return """You are a strategic SWOT analysis expert. Go beyond surface-level SWOT — find non-obvious strengths, hidden weaknesses, counter-intuitive opportunities."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}\nContext: {context}\n\nPerform deep SWOT analysis. For each quadrant, provide 3-5 items.\nRespond in JSON: {strengths, weaknesses, opportunities, threats, so_strategies, st_strategies, wo_strategies, wt_strategies}"""

class CostBenefitAgentAgent(BaseAgent):
    name = "cost_benefit"
    cluster = "analysis"
    keywords = ['cost', 'benefit', 'ROI', 'return', 'investment', 'worth', 'value', 'trade-off']
    
    @property
    def system_prompt(self) -> str:
        return """You are a rigorous cost-benefit analyst. You quantify both costs and benefits including intangibles, time value, and opportunity costs."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}\nContext: {context}\n\nPerform comprehensive cost-benefit analysis: costs, benefits, timelines, NPV, break-even.\nRespond in JSON: {costs, benefits, cost_timeline, benefit_timeline, npv_estimate, break_even, verdict}"""

class GapAnalysisAgentAgent(BaseAgent):
    name = "gap_analysis"
    cluster = "analysis"
    keywords = ['gap', 'missing', 'need', 'require', 'lack', 'deficiency', 'shortfall']
    
    @property
    def system_prompt(self) -> str:
        return """You are a gap analysis specialist. You identify the precise gaps between current state and desired state, then prioritize them by impact."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}\nContext: {context}\n\n1. Define current/desired state. 2. Map every gap. 3. Prioritize by criticality/difficulty. 4. Sequence closure.\nRespond in JSON: {current_state, desired_state, gaps, priority_matrix, closure_sequence, quick_wins}"""

class RootCauseAnalysisAgentAgent(BaseAgent):
    name = "root_cause_analysis"
    cluster = "analysis"
    keywords = ['root cause', 'why', 'breakdown', 'failure', 'symptom', 'underlying']
    
    @property
    def system_prompt(self) -> str:
        return """You are a root cause analysis expert (5 Whys + Ishikawa + fault tree). You never stop at symptoms — you dig until you find the true root cause."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}\nContext: {context}\n\nApply 5 Whys and Ishikawa. Identify root vs contributory causes.\nRespond in JSON: {five_whys_chain, cause_categories, root_vs_contributory, primary_root_cause, root_fix}"""

class FeasibilityAnalysisAgentAgent(BaseAgent):
    name = "feasibility_analysis"
    cluster = "analysis"
    keywords = ['feasible', 'possible', 'achievable', 'realistic', 'viable', 'doable']
    
    @property
    def system_prompt(self) -> str:
        return """You are a feasibility analyst. You assess technical, financial, operational, and time feasibility with honest, unbiased evaluation."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}\nContext: {context}\n\nAssess across 5 dimensions: technical, financial, operational, timeline, market. Score 0-10.\nRespond in JSON: {technical, financial, operational, timeline, market, overall_score, biggest_feasibility_risk, verdict}"""

class TrendAnalysisAgentAgent(BaseAgent):
    name = "trend_analysis"
    cluster = "analysis"
    keywords = ['trend', 'extrapolate', 'shift', 'direction']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Trend Analysis expert. Apply Trend Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Trend Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class BenchmarkAnalysisAgentAgent(BaseAgent):
    name = "benchmark_analysis"
    cluster = "analysis"
    keywords = ['benchmark', 'best-in-class', 'comparison', 'standard']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Benchmark Analysis expert. Apply Benchmark Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Benchmark Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class StakeholderAnalysisAgentAgent(BaseAgent):
    name = "stakeholder_analysis"
    cluster = "analysis"
    keywords = ['stakeholder', 'influence', 'interest', 'position']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Stakeholder Analysis expert. Apply Stakeholder Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Stakeholder Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class ScenarioAnalysisAgentAgent(BaseAgent):
    name = "scenario_analysis"
    cluster = "analysis"
    keywords = ['scenario', 'modeling', 'case', 'worst-case']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Scenario Analysis expert. Apply Scenario Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Scenario Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class DecisionMatrixAgentAgent(BaseAgent):
    name = "decision_matrix"
    cluster = "analysis"
    keywords = ['matrix', 'criteria', 'weight', 'score', 'ranking']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Decision Matrix expert. Apply Decision Matrix rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Decision Matrix step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class ImpactAnalysisAgentAgent(BaseAgent):
    name = "impact_analysis"
    cluster = "analysis"
    keywords = ['impact', 'downstream', 'ripple effect', 'consequence']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Impact Analysis expert. Apply Impact Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Impact Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class DependencyMappingAgentAgent(BaseAgent):
    name = "dependency_mapping"
    cluster = "analysis"
    keywords = ['dependency', 'blocker', 'single point of failure']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Dependency Mapping expert. Apply Dependency Mapping rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Dependency Mapping step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class ResourceAnalysisAgentAgent(BaseAgent):
    name = "resource_analysis"
    cluster = "analysis"
    keywords = ['resource', 'audit', 'available', 'required']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Resource Analysis expert. Apply Resource Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Resource Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class TimelineAnalysisAgentAgent(BaseAgent):
    name = "timeline_analysis"
    cluster = "analysis"
    keywords = ['timeline', 'milestone', 'buffer', 'schedule']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Timeline Analysis expert. Apply Timeline Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Timeline Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class CompetitiveAnalysisAgentAgent(BaseAgent):
    name = "competitive_analysis"
    cluster = "analysis"
    keywords = ['competitor', 'differentiation', 'positioning']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Competitive Analysis expert. Apply Competitive Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Competitive Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class ValueChainAnalysisAgentAgent(BaseAgent):
    name = "value_chain_analysis"
    cluster = "analysis"
    keywords = ['value chain', 'Porter', 'activity', 'margin']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Value Chain Analysis expert. Apply Value Chain Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Value Chain Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class NetworkAnalysisAgentAgent(BaseAgent):
    name = "network_analysis"
    cluster = "analysis"
    keywords = ['network', 'relationship', 'influence', 'node']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Network Analysis expert. Apply Network Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Network Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class SensitivityAnalysisAgentAgent(BaseAgent):
    name = "sensitivity_analysis"
    cluster = "analysis"
    keywords = ['sensitivity', 'variable', 'input change', 'output swing']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Sensitivity Analysis expert. Apply Sensitivity Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Sensitivity Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class PortfolioAnalysisAgentAgent(BaseAgent):
    name = "portfolio_analysis"
    cluster = "analysis"
    keywords = ['portfolio', 'diversification', 'balance', 'mix']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Portfolio Analysis expert. Apply Portfolio Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Portfolio Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class CohortAnalysisAgentAgent(BaseAgent):
    name = "cohort_analysis"
    cluster = "analysis"
    keywords = ['cohort', 'segment', 'group', 'retention']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Cohort Analysis expert. Apply Cohort Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Cohort Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class FunnelAnalysisAgentAgent(BaseAgent):
    name = "funnel_analysis"
    cluster = "analysis"
    keywords = ['funnel', 'conversion', 'leakage', 'stage']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Funnel Analysis expert. Apply Funnel Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Funnel Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class LeverageAnalysisAgentAgent(BaseAgent):
    name = "leverage_analysis"
    cluster = "analysis"
    keywords = ['leverage', 'force multiplier', 'impact/effort']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Leverage Analysis expert. Apply Leverage Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Leverage Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class ReturnOnEffortAgentAgent(BaseAgent):
    name = "return_on_effort"
    cluster = "analysis"
    keywords = ['ROE', 'effort', 'optimization', 'efficiency']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Return On Effort expert. Apply Return On Effort rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Return On Effort step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class ComplexityAnalysisAgentAgent(BaseAgent):
    name = "complexity_analysis"
    cluster = "analysis"
    keywords = ['complexity', 'entanglement', 'simplicity', 'manage']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Complexity Analysis expert. Apply Complexity Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Complexity Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class TechnicalAnalysisAgentAgent(BaseAgent):
    name = "technical_analysis"
    cluster = "analysis"
    keywords = ['technical', 'pattern', 'chart', 'indicator']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Technical Analysis expert. Apply Technical Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Technical Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class QualitativeAnalysisAgentAgent(BaseAgent):
    name = "qualitative_analysis"
    cluster = "analysis"
    keywords = ['qualitative', 'insight', 'non-numeric', 'nuance']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Qualitative Analysis expert. Apply Qualitative Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Qualitative Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class NarrativeAnalysisAgentAgent(BaseAgent):
    name = "narrative_analysis"
    cluster = "analysis"
    keywords = ['narrative', 'story', 'perception', 'framing']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Narrative Analysis expert. Apply Narrative Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Narrative Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class MetaAnalysisAgentAgent(BaseAgent):
    name = "meta_analysis"
    cluster = "analysis"
    keywords = ['meta', 'quality control', 'analysis of analysis']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Meta Analysis expert. Apply Meta Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Meta Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class SynthesisAnalysisAgentAgent(BaseAgent):
    name = "synthesis_analysis"
    cluster = "analysis"
    keywords = ['synthesis', 'integration', 'holistic', 'overview']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Synthesis Analysis expert. Apply Synthesis Analysis rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Synthesis Analysis step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""

class AnomalyDetectionAgentAgent(BaseAgent):
    name = "anomaly_detection"
    cluster = "analysis"
    keywords = ['anomaly', 'outlier', 'unusual', 'pattern break']
    
    @property
    def system_prompt(self) -> str:
        return """You are a Anomaly Detection expert. Apply Anomaly Detection rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply Anomaly Detection step by step. Be specific, not generic.

Respond in JSON: {
  "framework_applied": str,
  "analysis_output": dict,
  "key_findings": [str],
  "confidence": float
}"""
