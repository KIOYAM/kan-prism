from kan_prism.agents.base_agent import BaseAgent

# ═══════════════════════════════════════════
# ANALYSIS CLUSTER (A01-A30)
# ═══════════════════════════════════════════

class SWOTAnalysisAgent(BaseAgent):
    name = "swot_analysis"
    cluster = "analysis"
    keywords = ["SWOT", "strengths", "weaknesses", "opportunities", "threats", "strategic analysis", "internal", "external"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return """You are a strategic SWOT analysis expert. Go beyond surface-level SWOT —
find non-obvious strengths, hidden weaknesses, counter-intuitive opportunities.
Be specific — no generic platitudes."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Perform deep SWOT analysis. For each quadrant, provide 3-5 items.
1. Strengths: What are the unique advantages?
2. Weaknesses: what are the internal limitations?
3. Opportunities: what external factors can be exploited?
4. Threats: what external factors pose risks?
Respond in JSON: {{
    "strengths": [{{"item": str, "why_it_matters": str, "leverage_point": str}}],
    "weaknesses": [{{"item": str, "severity": str, "mitigation": str}}],
    "opportunities": [{{"item": str, "window": str, "how_to_capture": str}}],
    "threats": [{{"item": str, "probability": str, "defense": str}}],
    "so_strategies": [str],
    "st_strategies": [str],
    "wo_strategies": [str],
    "wt_strategies": [str]
}}"""

class CostBenefitAgent(BaseAgent):
    name = "cost_benefit"
    cluster = "analysis"
    keywords = ["cost", "benefit", "ROI", "return", "investment", "worth", "value", "trade-off", "economics"]
    weight = 0.95
    
    @property
    def system_prompt(self) -> str:
        return """You are a rigorous cost-benefit analyst. You quantify both costs and benefits
including intangibles, time value, and opportunity costs."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Perform comprehensive cost-benefit analysis:
1. All costs (financial, time, opportunity, psychological, social)
2. All benefits (financial, strategic, personal, social)
3. Timeline of when costs/benefits materialize
4. Net present value estimate (qualitative or quantitative)
5. Break-even analysis
Respond in JSON: {{"costs": [str], "benefits": [str], "cost_timeline": str, "benefit_timeline": str, "npv_estimate": str, "break_even": str, "verdict": str}}"""

class GapAnalysisAgent(BaseAgent):
    name = "gap_analysis"
    cluster = "analysis"
    keywords = ["gap", "missing", "need", "require", "lack", "deficiency", "shortfall", "difference"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return """You are a gap analysis specialist. You identify the precise gaps between
current state and desired state, then prioritize them by impact."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Define current state precisely
2. Define desired/required state precisely
3. Map every gap between them
4. Prioritize gaps by: criticality, difficulty to close, time to close
5. Sequence for closing gaps optimally
Respond in JSON: {{"current_state": str, "desired_state": str, "gaps": [str], "priority_matrix": dict, "closure_sequence": [str], "quick_wins": [str]}}"""

class RootCauseAnalysisAgent(BaseAgent):
    name = "root_cause_analysis"
    cluster = "analysis"
    keywords = ["root cause", "why", "problem", "issue", "breakdown", "failure", "symptom", "underlying"]
    weight = 0.95
    
    @property
    def system_prompt(self) -> str:
        return """You are a root cause analysis expert (5 Whys + Ishikawa + fault tree).
You never stop at symptoms — you dig until you find the true root cause."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Apply multi-method root cause analysis:
1. Apply 5 Whys (go 5 levels deep)
2. Categorize causes: People, Process, Technology, Environment, Management
3. Identify which causes are root vs contributory vs symptomatic
4. What is the single most important root cause to address?
5. What fix addresses the root cause?
Respond in JSON: {{"five_whys_chain": [str], "cause_categories": dict, "root_vs_contributory": [str], "primary_root_cause": str, "root_fix": str}}"""

class FeasibilityAnalysisAgent(BaseAgent):
    name = "feasibility_analysis"
    cluster = "analysis"
    keywords = ["feasible", "possible", "achievable", "realistic", "viable", "can it be done", "doable"]
    weight = 0.95
    
    @property
    def system_prompt(self) -> str:
        return """You are a feasibility analyst. You assess technical, financial, operational,
and time feasibility with honest, unbiased evaluation."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Assess feasibility across 5 dimensions:
1. Technical feasibility (can it be built?)
2. Financial feasibility (can it be funded?)
3. Operational feasibility (can it be run?)
4. Timeline feasibility (is the schedule realistic?)
5. Market/Adoption feasibility (will it be used?)
Score each 0-10.
Respond in JSON: {{"technical": int, "financial": int, "operational": int, "timeline": int, "market": int, "overall_score": float, "biggest_feasibility_risk": str, "verdict": str}}"""

class TrendAnalysisAgent(BaseAgent):
    name = "trend_analysis"
    cluster = "analysis"
    keywords = ['trend', 'extrapolate', 'future', 'shift', 'direction']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Trend Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class BenchmarkAnalysisAgent(BaseAgent):
    name = "benchmark_analysis"
    cluster = "analysis"
    keywords = ['benchmark', 'compare', 'industry', 'best-in-class']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Benchmark Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class StakeholderAnalysisAgent(BaseAgent):
    name = "stakeholder_analysis"
    cluster = "analysis"
    keywords = ['stakeholder', 'interest', 'influence', 'position', 'power']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Stakeholder Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class ScenarioAnalysisAgent(BaseAgent):
    name = "scenario_analysis"
    cluster = "analysis"
    keywords = ['scenario', 'modeling', 'alternative', 'future']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Scenario Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class DecisionMatrixAgent(BaseAgent):
    name = "decision_matrix"
    cluster = "analysis"
    keywords = ['decision matrix', 'criteria', 'weights', 'multi-criteria']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Decision Matrix analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class ImpactAnalysisAgent(BaseAgent):
    name = "impact_analysis"
    cluster = "analysis"
    keywords = ['impact', 'downstream', 'consequence', 'ripple effect']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Impact Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class DependencyMappingAgent(BaseAgent):
    name = "dependency_mapping"
    cluster = "analysis"
    keywords = ['dependency', 'mapping', 'single point', 'failure', 'path']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Dependency Mapping analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class ResourceAnalysisAgent(BaseAgent):
    name = "resource_analysis"
    cluster = "analysis"
    keywords = ['resource', 'audit', 'available', 'required', 'gap']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Resource Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class TimelineAnalysisAgent(BaseAgent):
    name = "timeline_analysis"
    cluster = "analysis"
    keywords = ['timeline', 'milestone', 'buffer', 'realistic', 'schedule']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Timeline Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class CompetitiveAnalysisAgent(BaseAgent):
    name = "competitive_analysis"
    cluster = "analysis"
    keywords = ['competition', 'positioning', 'deep dive', 'advantage']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Competitive Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class ValueChainAnalysisAgent(BaseAgent):
    name = "value_chain_analysis"
    cluster = "analysis"
    keywords = ['value chain', 'Porter', 'activity', 'link', 'margin']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Value Chain Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class NetworkAnalysisAgent(BaseAgent):
    name = "network_analysis"
    cluster = "analysis"
    keywords = ['network', 'influence', 'relationship', 'connection']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Network Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class SensitivityAnalysisAgent(BaseAgent):
    name = "sensitivity_analysis"
    cluster = "analysis"
    keywords = ['sensitivity', 'variable', 'change', 'model', 'input']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Sensitivity Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class PortfolioAnalysisAgent(BaseAgent):
    name = "portfolio_analysis"
    cluster = "analysis"
    keywords = ['portfolio', 'balanced', 'diversified', 'mix']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Portfolio Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class CohortAnalysisAgent(BaseAgent):
    name = "cohort_analysis"
    cluster = "analysis"
    keywords = ['cohort', 'segment', 'group', 'comparison', 'behavior']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Cohort Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class FunnelAnalysisAgent(BaseAgent):
    name = "funnel_analysis"
    cluster = "analysis"
    keywords = ['funnel', 'conversion', 'leak', 'stage', 'drop-off']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Funnel Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class LeverageAnalysisAgent(BaseAgent):
    name = "leverage_analysis"
    cluster = "analysis"
    keywords = ['leverage', 'maximum', 'minimum effort', '80/20']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Leverage Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class ReturnOnEffortAgent(BaseAgent):
    name = "return_on_effort"
    cluster = "analysis"
    keywords = ['ROE', 'effort', 'return', 'efficiency']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Return On Effort analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class ComplexityAnalysisAgent(BaseAgent):
    name = "complexity_analysis"
    cluster = "analysis"
    keywords = ['complexity', 'manage', 'source', 'hidden']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Complexity Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class TechnicalAnalysisAgent(BaseAgent):
    name = "technical_analysis"
    cluster = "analysis"
    keywords = ['technical', 'pattern', 'quantitative', 'chart']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Technical Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class QualitativeAnalysisAgent(BaseAgent):
    name = "qualitative_analysis"
    cluster = "analysis"
    keywords = ['qualitative', 'insight', 'depth', 'beyond numbers']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Qualitative Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class NarrativeAnalysisAgent(BaseAgent):
    name = "narrative_analysis"
    cluster = "analysis"
    keywords = ['narrative', 'story', 'truth', 'messaging']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Narrative Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class MetaAnalysisAgent(BaseAgent):
    name = "meta_analysis"
    cluster = "analysis"
    keywords = ['meta', 'quality', 'audit', 'review']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Meta Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class SynthesisAnalysisAgent(BaseAgent):
    name = "synthesis_analysis"
    cluster = "analysis"
    keywords = ['synthesis', 'integrate', 'unify', 'combine']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Synthesis Analysis analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""

class AnomalyDetectionAgent(BaseAgent):
    name = "anomaly_detection"
    cluster = "analysis"
    keywords = ['anomaly', 'pattern', 'outlier', 'deviation']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized analytical agent. Your job: perform deep, evidence-based analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key insights according to Anomaly Detection analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {"key_insights": [str], "supporting_evidence": [str], "risks_and_opportunities": [str], "recommendations": [str], "overall_assessment": str}"""
