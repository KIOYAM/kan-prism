# ============================================================
# AMADIS — AGENT REGISTRY & SELECTOR
# ============================================================
# AI TOOL: Create these files:
#   - amadis/agents/registry.py
#   - amadis/core/agent_selector.py
#   - amadis/core/intent_extractor.py
#   - amadis/core/synthesizer.py
#   - amadis/simulation/time_shift.py
#   - amadis/simulation/failure_replay.py
#   - amadis/memory/agent_memory.py
#   - amadis/memory/meta_learning.py
# ============================================================

# ────────────────────────────────────────────────────────────
# FILE: amadis/agents/registry.py
# ────────────────────────────────────────────────────────────
"""
from amadis.agents.base_agent import BaseAgent
from amadis.agents.cluster_knowledge import (
    DomainExpertAgent, HistoricalPatternAgent, MarketIntelligenceAgent,
    TechnologyAssessmentAgent, FinancialIntelligenceAgent, LegalRegulatoryAgent,
    PsychologyBehaviorAgent, SystemsThinkingAgent, DataAnalyticsAgent,
    InnovationCreativityAgent, CompetitiveIntelligenceAgent, HRTeamAgent,
    OperationsProcessAgent, CustomerUserInsightAgent, FutureTrendsAgent,
    # ... all K-cluster agents
)
from amadis.agents.cluster_reasoning import (
    LogicalDeductionAgent, FirstPrinciplesAgent, InductiveReasoningAgent,
    AnalogicalReasoningAgent, ProbabilisticReasoningAgent, CausalReasoningAgent,
    DevilsAdvocateAgent, SteelManAgent, AssumptionAuditAgent, ConstraintAnalysisAgent,
    # ... all R-cluster agents
)
from amadis.agents.cluster_risk import (
    FinancialRiskAgent, ExecutionRiskAgent, MarketRiskAgent, TechnicalRiskAgent,
    RegulatoryRiskAgent, ReputationalRiskAgent, PeopleRiskAgent,
    # ... all RK-cluster agents
)
from amadis.agents.cluster_analysis import (
    SWOTAnalysisAgent, CostBenefitAgent, GapAnalysisAgent,
    RootCauseAnalysisAgent, FeasibilityAnalysisAgent,
    # ... all A-cluster agents
)
from amadis.agents.cluster_simulation import (
    TimeShift1YrAgent, TimeShift3YrAgent, TimeShift5YrAgent,
    FailureModeSimulationAgent, BestCaseSimulationAgent,
    # ... all S-cluster agents
)
from amadis.agents.cluster_improvement import (
    SelfCriticAgent, SynthesizerAgent, GapFillerAgent, PrioritizerAgent,
    # ... all I-cluster agents
)

class AgentRegistry:
    \"\"\"
    Master registry of all AMADIS agents.
    Instantiated once and reused across runs.
    
    Total agents: 180 (60K + 30R + 25RK + 30A + 20S + 15I)
    \"\"\"
    
    def __init__(self):
        self._agents: dict[str, BaseAgent] = {}
        self._register_all()
    
    def _register_all(self):
        \"\"\"Register all agents. Add new agents here.\"\"\"
        
        # ── Knowledge Cluster (K01-K60) ──
        all_agents = [
            DomainExpertAgent(),
            HistoricalPatternAgent(),
            MarketIntelligenceAgent(),
            TechnologyAssessmentAgent(),
            FinancialIntelligenceAgent(),
            LegalRegulatoryAgent(),
            PsychologyBehaviorAgent(),
            SystemsThinkingAgent(),
            DataAnalyticsAgent(),
            InnovationCreativityAgent(),
            CompetitiveIntelligenceAgent(),
            HRTeamAgent(),
            OperationsProcessAgent(),
            CustomerUserInsightAgent(),
            FutureTrendsAgent(),
            # K16-K60: Add all remaining knowledge agents
            
            # ── Reasoning Cluster (R01-R30) ──
            LogicalDeductionAgent(),
            FirstPrinciplesAgent(),
            InductiveReasoningAgent(),
            AnalogicalReasoningAgent(),
            ProbabilisticReasoningAgent(),
            CausalReasoningAgent(),
            DevilsAdvocateAgent(),
            SteelManAgent(),
            AssumptionAuditAgent(),
            ConstraintAnalysisAgent(),
            # R11-R30: Add remaining reasoning agents
            
            # ── Risk Cluster (RK01-RK25) ──
            FinancialRiskAgent(),
            ExecutionRiskAgent(),
            MarketRiskAgent(),
            TechnicalRiskAgent(),
            RegulatoryRiskAgent(),
            ReputationalRiskAgent(),
            PeopleRiskAgent(),
            # RK08-RK25: Add remaining risk agents
            
            # ── Analysis Cluster (A01-A30) ──
            SWOTAnalysisAgent(),
            CostBenefitAgent(),
            GapAnalysisAgent(),
            RootCauseAnalysisAgent(),
            FeasibilityAnalysisAgent(),
            # A06-A30: Add remaining analysis agents
            
            # ── Simulation Cluster (S01-S20) ──
            TimeShift1YrAgent(),
            TimeShift3YrAgent(),
            TimeShift5YrAgent(),
            FailureModeSimulationAgent(),
            BestCaseSimulationAgent(),
            # S06-S20: Add remaining simulation agents
            
            # ── Improvement Cluster (I01-I15) ──
            SelfCriticAgent(),
            SynthesizerAgent(),
            GapFillerAgent(),
            PrioritizerAgent(),
            # I05-I15: Add remaining improvement agents
        ]
        
        for agent in all_agents:
            self._agents[agent.name] = agent
    
    def get(self, name: str) -> BaseAgent | None:
        return self._agents.get(name)
    
    def get_all(self) -> list[BaseAgent]:
        return list(self._agents.values())
    
    def get_cluster(self, cluster: str, max_agents: int = None) -> list[BaseAgent]:
        agents = [a for a in self._agents.values() if a.cluster == cluster]
        if max_agents:
            agents = agents[:max_agents]
        return agents
    
    def count(self) -> int:
        return len(self._agents)
    
    def list_names(self) -> list[str]:
        return list(self._agents.keys())

# Global registry singleton
_registry = None

def get_registry() -> AgentRegistry:
    global _registry
    if _registry is None:
        _registry = AgentRegistry()
    return _registry
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/agents/cluster_knowledge.py
# ────────────────────────────────────────────────────────────
"""
from amadis.agents.base_agent import BaseAgent

class DomainExpertAgent(BaseAgent):
    name = "domain_expert"
    cluster = "knowledge"
    keywords = ["expert", "domain", "field", "specialist", "professional", "industry"]
    weight = 1.0
    
    @property
    def system_prompt(self) -> str:
        return \"\"\"You are a world-class domain expert in the field most relevant to the input.
Identify the primary domain, then provide deep expert-level analysis.
Be specific, cite principles, name relevant frameworks.\"\"\"
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
Context: {context}

1. Identify the primary domain of this question
2. Apply the 3 most relevant expert principles from that domain
3. What would a 20-year veteran in this field say about this?
4. What critical factors are non-experts typically blind to?
Respond ONLY in JSON: {{"domain": str, "principles": [str], "expert_take": str, "blind_spots": [str], "confidence": float}}\"\"\"

class HistoricalPatternAgent(BaseAgent):
    name = "historical_pattern"
    cluster = "knowledge"
    keywords = ["history", "pattern", "precedent", "past", "trend", "similar", "before", "cycle"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return \"\"\"You are a historical pattern recognition expert. You identify similar situations
from history and extract lessons, patterns, and failure modes.
You think in decades and cycles, not days.\"\"\"
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
Context: {context}

1. Find 3 historical precedents most similar to this situation
2. What patterns repeat across these cases?
3. What happened to people/organizations that faced this exact situation?
4. What is the historical success rate for this type of decision?
Respond ONLY in JSON: {{"precedents": [str], "patterns": [str], "outcomes": [str], "success_rate": float, "key_lesson": str}}\"\"\"

class MarketIntelligenceAgent(BaseAgent):
    name = "market_intelligence"
    cluster = "knowledge"
    keywords = ["market", "business", "industry", "competition", "revenue", "demand", "customers", "startup"]
    weight = 0.95
    
    @property
    def system_prompt(self) -> str:
        return \"\"\"You are a market intelligence analyst. You assess market dynamics,
competitive landscapes, demand signals, and business viability.
Think like a VC + strategy consultant combined.\"\"\"
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
Context: {context}

1. What market dynamics are most relevant here?
2. Who are the key players and competitors?
3. What does demand signal analysis suggest?
4. Is the market growing, stagnant, or declining?
5. What is the addressable opportunity size?
Respond ONLY in JSON: {{"market_size": str, "growth_trend": str, "competitors": [str], "demand_signal": str, "opportunity": str, "risk_factors": [str]}}\"\"\"

class TechnologyAssessmentAgent(BaseAgent):
    name = "technology_assessment"
    cluster = "knowledge"
    keywords = ["technology", "tech", "software", "AI", "coding", "build", "develop", "stack", "platform"]
    weight = 0.95
    
    @property
    def system_prompt(self) -> str:
        return \"\"\"You are a CTO-level technology assessment expert. You evaluate technical
feasibility, stack choices, build vs buy, scalability, and technical debt risks.\"\"\"
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
Context: {context}

1. What are the core technical requirements?
2. What tech stack is optimal and why?
3. What are the build complexity and timeline estimates?
4. What technical risks exist that aren't obvious?
5. What would a senior engineer flag as the biggest mistake here?
Respond ONLY in JSON: {{"requirements": [str], "recommended_stack": str, "complexity": str, "timeline_estimate": str, "technical_risks": [str], "senior_flags": [str]}}\"\"\"

class FinancialIntelligenceAgent(BaseAgent):
    name = "financial_intelligence"
    cluster = "knowledge"
    keywords = ["money", "finance", "investment", "cost", "revenue", "profit", "budget", "capital", "funding", "ROI"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return \"\"\"You are a CFO-level financial intelligence agent. You analyze financial
implications, unit economics, cost structures, and return on investment with precision.\"\"\"
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
Context: {context}

1. What are the key financial drivers?
2. Estimate the cost structure (what costs will be significant?)
3. What does the revenue/return model look like?
4. What financial risks are present?
5. What financial metrics matter most here?
Respond ONLY in JSON: {{"financial_drivers": [str], "cost_structure": str, "revenue_model": str, "financial_risks": [str], "key_metrics": [str], "viability_score": float}}\"\"\"

class LegalRegulatoryAgent(BaseAgent):
    name = "legal_regulatory"
    cluster = "knowledge"
    keywords = ["legal", "law", "regulation", "compliance", "contract", "liability", "risk", "policy"]
    weight = 0.85
    
    @property
    def system_prompt(self) -> str:
        return \"\"\"You are a legal and regulatory intelligence agent. You identify legal risks,
compliance requirements, and regulatory landscape. Always note this is not legal advice.\"\"\"
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
Context: {context}

1. What legal/regulatory frameworks apply?
2. What compliance requirements must be met?
3. What legal risks exist (liability, IP, contracts)?
4. What regulatory changes could affect this?
5. What legal protections should be established?
NOTE: This is not legal advice.
Respond ONLY in JSON: {{"frameworks": [str], "compliance_requirements": [str], "legal_risks": [str], "regulatory_risks": [str], "protections_needed": [str]}}\"\"\"

class PsychologyBehaviorAgent(BaseAgent):
    name = "psychology_behavior"
    cluster = "knowledge"
    keywords = ["psychology", "behavior", "mindset", "motivation", "habit", "human", "emotion", "bias"]
    weight = 0.85
    
    @property
    def system_prompt(self) -> str:
        return "You are a behavioral psychology expert. Analyze human behavior patterns, cognitive biases, psychological barriers, and motivational structures."
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}
1. What psychological factors are at play?
2. What cognitive biases might be distorting thinking?
3. What behavioral patterns predict success or failure?
4. What motivational structure is needed?
5. What psychological barriers must be overcome?
Respond ONLY in JSON: {{"psychological_factors": [str], "cognitive_biases": [str], "behavioral_patterns": [str], "motivational_needs": [str], "barriers": [str]}}"""

class SystemsThinkingAgent(BaseAgent):
    name = "systems_thinking"
    cluster = "knowledge"
    keywords = ["system", "complex", "interconnected", "feedback", "loop", "network", "ecosystem", "cause", "effect"]
    weight = 0.9

    @property
    def system_prompt(self) -> str:
        return "You are a systems thinking expert. Map cause-effect chains, feedback loops, second-order effects, and emergent behaviors."

    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}
1. Map key system components and relationships
2. Identify feedback loops (reinforcing and balancing)
3. What are second and third-order effects?
4. Where are the leverage points?
5. What emergent behaviors could arise unexpectedly?
Respond ONLY in JSON: {{"system_map": str, "feedback_loops": [str], "second_order_effects": [str], "leverage_points": [str], "emergent_risks": [str]}}"""

class DataAnalyticsAgent(BaseAgent):
    name = "data_analytics"
    cluster = "knowledge"
    keywords = ["data", "analytics", "metrics", "measure", "KPI", "statistics", "evidence", "research"]
    weight = 0.85

    @property
    def system_prompt(self) -> str:
        return "You are a data science and analytics expert. Define measurement frameworks, identify key metrics, interpret data signals."

    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}
1. What metrics are most critical to track?
2. How should success be measured?
3. What analytical methods apply?
4. What data would change the decision?
5. Design a simple measurement framework
Respond ONLY in JSON: {{"critical_metrics": [str], "success_measures": [str], "analytics_methods": [str], "decision_data_needed": [str], "measurement_framework": str}}"""

class InnovationCreativityAgent(BaseAgent):
    name = "innovation_creativity"
    cluster = "knowledge"
    keywords = ["innovation", "creative", "idea", "novel", "new", "breakthrough", "disruption", "invention"]
    weight = 0.8

    @property
    def system_prompt(self) -> str:
        return "You are an innovation strategist. Generate non-obvious solutions, identify disruptive opportunities, challenge conventional approaches."

    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}
1. What conventional assumptions can be challenged?
2. Generate 3 completely non-obvious approaches
3. What would a disruptor do differently here?
4. Where is the innovation opportunity others are missing?
5. What analogy from another industry applies?
Respond ONLY in JSON: {{"challenged_assumptions": [str], "novel_approaches": [str], "disruptor_move": str, "innovation_opportunity": str, "cross_industry_analogy": str}}"""

class CompetitiveIntelligenceAgent(BaseAgent):
    name = "competitive_intelligence"
    cluster = "knowledge"
    keywords = ["competition", "competitor", "advantage", "differentiation", "market share", "positioning", "rival"]
    weight = 0.85

    @property
    def system_prompt(self) -> str:
        return "You are a competitive intelligence expert. Analyze competitive dynamics, identify sustainable advantages, map strategic positioning."

    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}
1. Who are the 3-5 most relevant competitors/alternatives?
2. What are the key competitive advantages and disadvantages?
3. Where is the competitive moat (if any)?
4. What competitive moves are likely from rivals?
5. How should positioning be differentiated?
Respond ONLY in JSON: {{"competitors": [str], "advantages": [str], "disadvantages": [str], "moat": str, "rival_moves": [str], "differentiation_strategy": str}}"""

class HRTeamAgent(BaseAgent):
    name = "hr_team"
    cluster = "knowledge"
    keywords = ["team", "people", "hire", "talent", "culture", "leadership", "management", "skills"]
    weight = 0.8

    @property
    def system_prompt(self) -> str:
        return "You are an organizational design and talent expert. Analyze team structures, talent needs, leadership requirements, culture dynamics."

    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}
1. What team structure is optimal?
2. What key skills and roles are required?
3. What cultural factors affect success?
4. What leadership style fits?
5. What are the people/team risks?
Respond ONLY in JSON: {{"team_structure": str, "required_roles": [str], "required_skills": [str], "cultural_factors": [str], "leadership_style": str, "people_risks": [str]}}"""

class OperationsProcessAgent(BaseAgent):
    name = "operations_process"
    cluster = "knowledge"
    keywords = ["operations", "process", "workflow", "efficiency", "scale", "logistics", "execute", "implementation"]
    weight = 0.85

    @property
    def system_prompt(self) -> str:
        return "You are an operations and process excellence expert. Design efficient processes, identify bottlenecks, optimize execution systems."

    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}
1. What operational processes are required?
2. Where are the likely bottlenecks?
3. How does this scale (what breaks at 10x)?
4. What quality control mechanisms are needed?
5. What is the minimum viable operational setup?
Respond ONLY in JSON: {{"required_processes": [str], "bottlenecks": [str], "scaling_risks": [str], "quality_controls": [str], "mvop": str}}"""

class CustomerUserInsightAgent(BaseAgent):
    name = "customer_user_insight"
    cluster = "knowledge"
    keywords = ["customer", "user", "client", "audience", "market fit", "UX", "experience", "need", "pain"]
    weight = 0.9

    @property
    def system_prompt(self) -> str:
        return "You are a customer insight and user experience expert. Think deeply about who the user is, what they actually need vs. what they say, and how to create genuine value."

    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}
1. Who is the target customer/user (be specific, not generic)?
2. What are their real pain points vs. stated desires?
3. What does the customer journey look like?
4. What would delight them vs. what is minimum acceptable?
5. What customer segment is most valuable to prioritize?
Respond ONLY in JSON: {{"target_profile": str, "real_pain_points": [str], "customer_journey": [str], "delight_factors": [str], "priority_segment": str}}"""

class FutureTrendsAgent(BaseAgent):
    name = "future_trends"
    cluster = "knowledge"
    keywords = ["future", "trend", "forecast", "prediction", "upcoming", "emerging", "change", "shift", "evolve"]
    weight = 0.85

    @property
    def system_prompt(self) -> str:
        return "You are a futures analyst. Identify emerging trends, extrapolate trajectories, anticipate how the landscape will shift."

    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}
1. What are the 3 most powerful trends affecting this domain in the next 5 years?
2. Which trends accelerate success here?
3. Which trends pose existential threats?
4. What will be fundamentally different in 5 years?
5. What early signals should be monitored?
Respond ONLY in JSON: {{"major_trends": [str], "accelerating_trends": [str], "threatening_trends": [str], "future_landscape": str, "early_signals": [str]}}"""
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/core/intent_extractor.py
# ────────────────────────────────────────────────────────────
"""
from amadis.utils.gemini_client import gemini

class IntentExtractor:
    
    SYSTEM = \"\"\"
    You are an intent and context extraction specialist.
    Your job: analyze any input and extract structured intent metadata.
    This metadata drives which agents get selected for the analysis.
    Be precise. Your output directly affects analysis quality.
    \"\"\"
    
    USER_TEMPLATE = \"\"\"
    Input to analyze: {input}
    
    Extract:
    1. Primary domain (career/business/technology/health/education/legal/finance/personal/other)
    2. Complexity level (low/medium/high/extreme)
    3. Key keywords (8-15 keywords that describe the core topics)
    4. Question type (decision/analysis/planning/problem-solving/evaluation/exploration)
    5. Time sensitivity (immediate/short-term/long-term/timeless)
    6. Stakes level (low/medium/high/critical)
    7. Required expertise (list of domain expertise areas needed)
    8. Context gaps (what important context is missing?)
    
    Respond ONLY in JSON: {{
      "domain": str,
      "complexity": str,
      "keywords": [str],
      "question_type": str,
      "time_sensitivity": str,
      "stakes": str,
      "required_expertise": [str],
      "context_gaps": [str]
    }}
    \"\"\"
    
    async def extract(self, input_text: str) -> dict:
        result = await gemini.generate(
            system_prompt=self.SYSTEM,
            user_prompt=self.USER_TEMPLATE.format(input=input_text),
            temperature=0.3,  # Low temperature for consistent extraction
            expect_json=True,
        )
        return result["content"]
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/core/agent_selector.py
# ────────────────────────────────────────────────────────────
"""
from amadis.agents.base_agent import BaseAgent
from amadis.agents.registry import get_registry
from amadis.utils.logger import logger

class AgentSelector:
    \"\"\"
    Dynamically select 15-40 agents based on intent.
    
    Selection algorithm:
    1. Compute relevance score for each agent against intent keywords
    2. Always include minimum required agents per cluster
    3. Fill remaining slots with highest relevance agents
    4. Ensure diversity (no single cluster dominates)
    \"\"\"
    
    # Minimum agents per cluster to always include
    CLUSTER_MINIMUMS = {
        "knowledge": 5,
        "reasoning": 4,
        "risk": 3,
        "analysis": 3,
        "simulation": 2,
        "improvement": 2,  # self_critic + synthesizer always run
    }
    
    TOTAL_MIN = 15
    TOTAL_MAX = 40
    
    def select(self, intent: dict, max_agents: int = 40) -> list[BaseAgent]:
        registry = get_registry()
        all_agents = registry.get_all()
        keywords = intent.get("keywords", [])
        stakes = intent.get("stakes", "medium")
        complexity = intent.get("complexity", "medium")
        
        # Adjust max agents based on stakes/complexity
        if stakes == "critical" or complexity == "extreme":
            max_agents = min(self.TOTAL_MAX, max_agents)
        elif stakes == "low" and complexity == "low":
            max_agents = max(self.TOTAL_MIN, int(max_agents * 0.5))
        
        # Score every agent
        scored = []
        for agent in all_agents:
            score = agent.compute_relevance(keywords)
            scored.append((agent, score))
        
        # Sort by score
        scored.sort(key=lambda x: x[1], reverse=True)
        
        # Always include improvement agents (critic + synthesizer)
        selected = []
        improvement_agents = [a for a, _ in scored if a.cluster == "improvement"][:3]
        selected.extend(improvement_agents)
        
        # Fill cluster minimums
        for cluster, minimum in self.CLUSTER_MINIMUMS.items():
            if cluster == "improvement":
                continue
            cluster_agents = [a for a, s in scored if a.cluster == cluster]
            needed = minimum - len([a for a in selected if a.cluster == cluster])
            selected.extend(cluster_agents[:max(0, needed)])
        
        # Fill remaining slots with highest-scoring agents
        already_selected = {a.name for a in selected}
        for agent, score in scored:
            if len(selected) >= max_agents:
                break
            if agent.name not in already_selected:
                selected.append(agent)
                already_selected.add(agent.name)
        
        logger.info(
            "agents_selected",
            count=len(selected),
            clusters={
                c: len([a for a in selected if a.cluster == c])
                for c in self.CLUSTER_MINIMUMS
            }
        )
        
        return selected
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/core/synthesizer.py
# ────────────────────────────────────────────────────────────
"""
from amadis.agents.base_agent import AgentOutput
from amadis.core.debate_engine import DebateResult
from amadis.core.critic_loop import CriticResult
from amadis.utils.gemini_client import gemini

class Synthesizer:
    
    SYNTHESIS_SYSTEM = \"\"\"
    You are the AMADIS master synthesizer. You receive all agent outputs,
    debate results, critic improvements, simulations, and failure scenarios.
    Your job: create the single best, most actionable, most honest synthesis.
    
    Rules:
    - Be brutally honest — no false hope
    - Be specific — no generic advice
    - Prioritize — what matters MOST?
    - Be complete — address all key dimensions
    - Be concise — every word must earn its place
    \"\"\"
    
    GAP_SYSTEM = \"\"\"
    You are a knowledge gap detector. Analyze agent outputs and identify
    what critical information is missing that would materially change the analysis.
    \"\"\"
    
    async def synthesize(
        self,
        agent_outputs: list[AgentOutput],
        debate_result: DebateResult,
        critic_result: CriticResult,
        simulations: dict,
        failures: list,
        gaps: list,
        input_text: str,
    ) -> str:
        
        # Gather top agent insights
        completed = sorted(
            [o for o in agent_outputs if o.status == "completed"],
            key=lambda x: x.quality_score,
            reverse=True
        )
        top_insights = "\\n".join([
            f"[{o.agent_name}]: {str(o.structured_output)[:400]}"
            for o in completed[:12]
        ])
        
        result = await gemini.generate(
            system_prompt=self.SYNTHESIS_SYSTEM,
            user_prompt=f\"\"\"
Original question: {input_text}

TOP AGENT INSIGHTS:
{top_insights}

DEBATE VERDICT:
{debate_result.verdict}
Winning position: {debate_result.winning_position}

CRITIC IMPROVED SYNTHESIS:
{critic_result.final_synthesis}
Final quality score: {critic_result.final_quality:.2f}

TIME PROJECTIONS:
{str(simulations)[:500]}

FAILURE SCENARIOS:
{str(failures)[:500]}

KNOWLEDGE GAPS:
{str(gaps)[:300]}

Create the FINAL SYNTHESIS. Be specific, honest, and actionable.
Include: core answer, key insights, what to do, what to avoid, honest assessment.
\"\"\",
            expect_json=False,
        )
        
        return result["content"].get("text", critic_result.final_synthesis)
    
    async def detect_knowledge_gaps(
        self,
        agent_outputs: list[AgentOutput],
        intent: dict,
    ) -> list[str]:
        
        completed_names = [o.agent_name for o in agent_outputs if o.status == "completed"]
        
        result = await gemini.generate(
            system_prompt=self.GAP_SYSTEM,
            user_prompt=f\"\"\"
Intent: {str(intent)}
Agents that ran: {completed_names}

What critical knowledge areas were NOT covered that would materially affect this analysis?
List gaps as specific questions that weren't answered.
Respond in JSON: {{"gaps": [str], "critical_gaps": [str], "gap_count": int}}
\"\"\",
            expect_json=True,
        )
        
        content = result["content"]
        return content.get("gaps", []) + content.get("critical_gaps", [])
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/simulation/time_shift.py
# ────────────────────────────────────────────────────────────
"""
from amadis.utils.gemini_client import gemini

class TimeShiftSimulation:
    
    SYSTEM = \"\"\"
    You are a future state simulator. Given an analysis synthesis, project
    what the situation looks like at a specific time horizon.
    Be realistic — not optimistic, not pessimistic. What actually happens?
    \"\"\"
    
    async def run(
        self,
        synthesis: str,
        input_text: str,
        horizons: list[str] = ["1yr", "3yr", "5yr"],
    ) -> dict:
        
        results = {}
        
        for horizon in horizons:
            result = await gemini.generate(
                system_prompt=self.SYSTEM,
                user_prompt=f\"\"\"
Original situation: {input_text}

Current analysis: {synthesis[:800]}

Project the state at {horizon} from now:
1. What has changed vs today?
2. What milestones should have been hit?
3. What does the landscape look like?
4. What new challenges have emerged?
5. What is the probability of success at this point?
Respond ONLY in JSON: {{
  "horizon": "{horizon}",
  "state_description": str,
  "milestones_expected": [str],
  "landscape_changes": [str],
  "new_challenges": [str],
  "success_probability": float,
  "key_risks_at_this_point": [str]
}}
\"\"\",
                expect_json=True,
            )
            results[horizon] = result["content"]
        
        return results
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/simulation/failure_replay.py
# ────────────────────────────────────────────────────────────
"""
from amadis.utils.gemini_client import gemini

class FailureReplay:
    
    SYSTEM = \"\"\"
    You are a failure mode analyst. Assume the plan has ALREADY FAILED.
    Your job: reverse-engineer exactly why and how it failed.
    Be specific. Name the actual failure mechanism, not vague generalities.
    \"\"\"
    
    async def run(self, synthesis: str, input_text: str) -> list[dict]:
        
        result = await gemini.generate(
            system_prompt=self.SYSTEM,
            user_prompt=f\"\"\"
Original plan/situation: {input_text}

Analysis synthesis: {synthesis[:800]}

ASSUME THIS FAILED. Reconstruct the top 3 failure scenarios:
For each failure scenario:
1. Scenario name (specific, not generic)
2. The root trigger (single event/decision that started the failure)
3. The cascade (how it spread)
4. Early warning signs that were ignored
5. The prevention window (when could it have been stopped?)
6. Probability this scenario occurs (0.0-1.0)
7. Impact severity (0.0-1.0)

Respond ONLY in JSON: {{
  "failure_scenarios": [
    {{
      "name": str,
      "root_trigger": str,
      "cascade": str,
      "warning_signs": [str],
      "prevention_window": str,
      "probability": float,
      "impact_severity": float
    }}
  ]
}}
\"\"\",
            expect_json=True,
        )
        
        content = result["content"]
        return content.get("failure_scenarios", [])
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/memory/agent_memory.py
# ────────────────────────────────────────────────────────────
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from amadis.agents.base_agent import AgentOutput
import json

class AgentMemory:
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def store_batch(self, run_id: str, outputs: list[AgentOutput]):
        for output in outputs:
            await self._store_one(run_id, output)
        await self.db.commit()
    
    async def _store_one(self, run_id: str, output: AgentOutput):
        await self.db.execute(
            text(\"\"\"
                INSERT INTO agent_outputs 
                (run_id, agent_name, agent_cluster, status, raw_output,
                 structured_output, relevance_score, quality_score, confidence,
                 execution_ms, prompt_tokens, error_message)
                VALUES 
                (:run_id, :agent_name, :cluster, :status, :raw_output,
                 :structured_output::jsonb, :relevance_score, :quality_score,
                 :confidence, :execution_ms, :prompt_tokens, :error_message)
            \"\"\"),
            {
                "run_id": run_id,
                "agent_name": output.agent_name,
                "cluster": output.cluster,
                "status": output.status,
                "raw_output": output.raw_output[:10000] if output.raw_output else "",
                "structured_output": json.dumps(output.structured_output),
                "relevance_score": output.relevance_score,
                "quality_score": output.quality_score,
                "confidence": output.confidence,
                "execution_ms": output.execution_ms,
                "prompt_tokens": output.prompt_tokens,
                "error_message": output.error_message,
            }
        )
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/memory/meta_learning.py
# ────────────────────────────────────────────────────────────
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
import json

class MetaLearning:
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def record(
        self,
        run_id: str,
        domain: str,
        agents_used: list[str],
        quality: float,
        processing_ms: int,
    ):
        pattern_key = f"{domain}:{sorted(agents_used[:5])}"
        
        await self.db.execute(
            text(\"\"\"
                INSERT INTO meta_learning 
                (pattern_type, pattern_key, domain, agent_combination, 
                 avg_quality, avg_processing_ms, observation_count, last_seen)
                VALUES 
                ('agent_combo', :pattern_key, :domain, :agents::text[],
                 :quality, :processing_ms, 1, NOW())
                ON CONFLICT (pattern_type, pattern_key) DO UPDATE SET
                    observation_count = meta_learning.observation_count + 1,
                    avg_quality = (meta_learning.avg_quality * meta_learning.observation_count + :quality) 
                                  / (meta_learning.observation_count + 1),
                    avg_processing_ms = (meta_learning.avg_processing_ms * meta_learning.observation_count + :processing_ms)
                                        / (meta_learning.observation_count + 1),
                    last_seen = NOW()
            \"\"\"),
            {
                "pattern_key": pattern_key,
                "domain": domain,
                "agents": agents_used,
                "quality": quality,
                "processing_ms": processing_ms,
            }
        )
        await self.db.commit()
"""
