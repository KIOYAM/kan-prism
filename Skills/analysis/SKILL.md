---
name: amadis-analysis
description: >
  Combined AMADIS skill for the analysis cluster. Contains all sub-skills
  under this domain in one unified reference file.
---

# AMADIS — ANALYSIS CLUSTER (Combined Skill)

---

<!-- ============================================================ -->
<!-- SUB-SKILL: confidence_scoring -->
<!-- ============================================================ -->

---
name: confidence-scoring
description: >
  Attaches Confidence %, Risk %, and Feasibility % scores to every AMADIS output.
  Read this skill when implementing the scoring layer that quantifies
  output reliability. These scores are MANDATORY on every response.
  Always read MASTER_SKILL.md first.
---

# Confidence Scoring
## Skill: analysis/confidence_scoring

**Prerequisites:** `MASTER_SKILL.md`
**Used by:** `core/meta_controller` (final step), `reasoning/self_critic_loop`
**References:** `integration/gemini_api`

---

## 1. THREE MANDATORY SCORES

Every AMADIS output MUST include exactly these three scores:

| Score | Meaning | Formula |
|-------|---------|---------|
| `confidence_score` | How reliable is this analysis? | Based on data completeness + agent agreement |
| `risk_score` | How risky is this plan? | Weighted aggregate of all risk agent outputs |
| `feasibility_score` | How achievable is this goal? | Based on resource fit + timeline + skill gap |

---

## 2. SCORING ENGINE

```python
class ConfidenceScoringEngine:
    """
    Calculates three core scores for every AMADIS output.
    All scores are 0.0-1.0 with explicit component breakdown.
    """
    
    async def score(
        self,
        agent_outputs: list[AgentOutput],
        reasoning_result: ReasoningResult,
        critic_loop_result: CriticLoopResult,
        intent: ExtractedIntent
    ) -> ScoredOutput:
        """
        Calculate all three scores and attach to final output.
        """
        
        confidence = self._calculate_confidence(
            agent_outputs, reasoning_result, critic_loop_result
        )
        
        risk = self._calculate_risk(agent_outputs, reasoning_result)
        
        feasibility = await self._calculate_feasibility(
            reasoning_result, intent
        )
        
        return ScoredOutput(
            content=reasoning_result,
            confidence_score=confidence.overall,
            risk_score=risk.overall,
            feasibility_score=feasibility.overall,
            score_breakdown=ScoreBreakdown(
                confidence=confidence,
                risk=risk,
                feasibility=feasibility
            ),
            score_explanation=self._explain_scores(confidence, risk, feasibility)
        )
    
    def _calculate_confidence(
        self,
        agent_outputs: list[AgentOutput],
        reasoning_result: ReasoningResult,
        critic_result: CriticLoopResult
    ) -> ConfidenceScore:
        """
        Confidence = how much we trust this analysis.
        
        Components:
        - Agent agreement: How much do agents agree with each other?
        - Data completeness: How many knowledge gaps were flagged?
        - Critic score: What did the self-critic give it?
        - Agent count: More agents = more reliable (up to ~20)
        """
        
        # Component 1: Agent agreement (0-1)
        confidence_scores = [o.confidence_score for o in agent_outputs if o.confidence_score > 0]
        mean_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.5
        confidence_variance = self._variance(confidence_scores)
        agreement_score = mean_confidence * (1 - min(confidence_variance * 2, 0.5))
        
        # Component 2: Data completeness (0-1)
        total_gaps = sum(len(o.data_gaps) for o in agent_outputs)
        completeness_score = max(0.0, 1.0 - (total_gaps * 0.05))
        
        # Component 3: Critic quality score (0-1)
        critic_score = critic_result.iterations[-1].quality_score if critic_result.iterations else 0.5
        
        # Component 4: Agent count factor (0-1)
        agent_count_factor = min(len(agent_outputs) / 15.0, 1.0)
        
        # Weighted average
        weights = {
            "agreement": 0.35,
            "completeness": 0.25,
            "critic": 0.30,
            "agent_count": 0.10
        }
        
        overall = (
            agreement_score * weights["agreement"] +
            completeness_score * weights["completeness"] +
            critic_score * weights["critic"] +
            agent_count_factor * weights["agent_count"]
        )
        
        return ConfidenceScore(
            overall=round(overall, 3),
            agent_agreement=round(agreement_score, 3),
            data_completeness=round(completeness_score, 3),
            critic_quality=round(critic_score, 3),
            agent_count_factor=round(agent_count_factor, 3),
            total_data_gaps=total_gaps
        )
    
    def _calculate_risk(
        self,
        agent_outputs: list[AgentOutput],
        reasoning_result: ReasoningResult
    ) -> RiskScore:
        """
        Risk = aggregate of all identified risk factors.
        Higher score = MORE risky.
        
        Components:
        - Risk count: How many distinct risks were found?
        - Severity distribution: What proportion are HIGH/CRITICAL?
        - Mitigation coverage: What % of risks have mitigations?
        - Failure probability: From failure replay engine
        """
        
        risk_outputs = [o for o in agent_outputs if o.agent_cluster == "RISK"]
        all_risks = []
        for output in risk_outputs:
            all_risks.extend(output.risks_identified)
        
        # Component 1: Risk count factor
        risk_count_factor = min(len(all_risks) / 20.0, 1.0)
        
        # Component 2: Severity factor (requires severity in risk data)
        high_severity_count = sum(
            1 for r in all_risks
            if any(word in str(r).lower() for word in ["critical", "high", "severe", "major"])
        )
        severity_factor = min(high_severity_count / max(len(all_risks), 1) * 1.5, 1.0)
        
        # Component 3: Mitigation coverage
        mitigations = reasoning_result.key_risks_with_mitigations
        coverage = len(mitigations) / max(len(all_risks), 1)
        mitigation_coverage = min(coverage, 1.0)
        
        # Higher mitigation coverage REDUCES risk score
        mitigation_reduction = mitigation_coverage * 0.3
        
        raw_risk = (
            risk_count_factor * 0.3 +
            severity_factor * 0.5 +
            (1 - mitigation_coverage) * 0.2
        )
        
        overall = max(0.0, min(raw_risk, 1.0))
        
        return RiskScore(
            overall=round(overall, 3),
            risk_count=len(all_risks),
            high_severity_count=high_severity_count,
            mitigation_coverage=round(mitigation_coverage, 3),
            risk_categories=self._categorize_risks(all_risks)
        )
    
    async def _calculate_feasibility(
        self,
        reasoning_result: ReasoningResult,
        intent: ExtractedIntent
    ) -> FeasibilityScore:
        """
        Feasibility = can this person actually achieve this goal?
        
        This requires Gemini to assess resource fit.
        """
        
        prompt = f"""You are a feasibility scoring agent.

USER PROFILE: {str(intent.user_profile)}
RECOMMENDED PLAN: {reasoning_result.recommended_path}
CRITICAL REQUIREMENTS: {str(reasoning_result.critical_requirements)}

Score feasibility on 4 dimensions (0.0-1.0 each):

1. RESOURCE FIT: Do they have or can they acquire needed resources?
   (money, time, skills, network, infrastructure)
   
2. TIMELINE REALISM: Is the timeline achievable given the requirements?

3. SKILL GAP BRIDGEABILITY: Can they develop the required skills in time?

4. EXTERNAL DEPENDENCY RISK: How much depends on factors outside their control?

Return JSON:
{{
  "resource_fit": 0.0-1.0,
  "timeline_realism": 0.0-1.0,
  "skill_gap_bridgeability": 0.0-1.0,
  "external_independence": 0.0-1.0,
  "overall_feasibility": 0.0-1.0,
  "feasibility_blockers": ["what specifically blocks feasibility"],
  "feasibility_boosters": ["what specifically helps feasibility"]
}}"""
        
        response = await self.gemini.call("feasibility_scoring", prompt)
        
        return FeasibilityScore(
            overall=float(response.get("overall_feasibility", 0.5)),
            resource_fit=float(response.get("resource_fit", 0.5)),
            timeline_realism=float(response.get("timeline_realism", 0.5)),
            skill_gap_bridgeability=float(response.get("skill_gap_bridgeability", 0.5)),
            external_independence=float(response.get("external_independence", 0.5)),
            feasibility_blockers=response.get("feasibility_blockers", []),
            feasibility_boosters=response.get("feasibility_boosters", [])
        )
    
    def _explain_scores(
        self, 
        confidence: ConfidenceScore,
        risk: RiskScore,
        feasibility: FeasibilityScore
    ) -> str:
        """Generate human-readable score explanation"""
        
        return f"""📊 ANALYSIS SCORES:

Confidence: {confidence.overall:.0%} — {"HIGH" if confidence.overall > 0.75 else "MODERATE" if confidence.overall > 0.5 else "LOW"}
  Based on: {confidence.agent_count_factor:.0%} agent coverage, {confidence.data_completeness:.0%} data completeness
  {f"Note: {confidence.total_data_gaps} data gaps flagged" if confidence.total_data_gaps > 0 else ""}

Risk Level: {risk.overall:.0%} — {"VERY HIGH" if risk.overall > 0.75 else "HIGH" if risk.overall > 0.5 else "MODERATE" if risk.overall > 0.25 else "LOW"}
  {risk.risk_count} risks identified, {risk.high_severity_count} high-severity
  Mitigation coverage: {risk.mitigation_coverage:.0%}

Feasibility: {feasibility.overall:.0%} — {"HIGHLY FEASIBLE" if feasibility.overall > 0.75 else "FEASIBLE" if feasibility.overall > 0.5 else "CHALLENGING" if feasibility.overall > 0.25 else "VERY DIFFICULT"}
  Resource fit: {feasibility.resource_fit:.0%} | Timeline: {feasibility.timeline_realism:.0%}
  {f"Key blockers: {feasibility.feasibility_blockers[0]}" if feasibility.feasibility_blockers else ""}"""
```

---

## 3. CROSS-REFERENCES

- Scores attached to → every output (CONSTRAINT-005)
- Critic loop uses confidence → `reasoning/self_critic_loop`
- Scores stored in → `memory/memory_system`
- Memory uses for agent evolution → `memory/agent_evolution_system`

---

<!-- ============================================================ -->
<!-- SUB-SKILL: knowledge_gap_detection -->
<!-- ============================================================ -->

---
name: knowledge-gap-detection
description: >
  Detects when AMADIS lacks sufficient information to give confident advice and
  prevents hallucinated answers. Read this skill when implementing the system
  that identifies data gaps and explicitly flags them to users.
  Always read MASTER_SKILL.md first.
---

# Knowledge Gap Detection
## Skill: analysis/knowledge_gap_detection

**Prerequisites:** `MASTER_SKILL.md`
**References:** `integration/gemini_api`, `analysis/confidence_scoring`

---

## 1. PURPOSE

AMADIS must NEVER fabricate data when it doesn't have reliable information.
The Knowledge Gap Detector identifies what the system doesn't know and prevents
false confidence from being communicated to users.

Types of knowledge gaps:
1. **User data gaps** — Information about the user that wasn't provided
2. **Domain data gaps** — Domain knowledge that agents don't have
3. **Current data gaps** — Information that changes rapidly (market conditions, pricing)
4. **Contextual gaps** — Situational factors that affect recommendations

---

## 2. GAP DETECTOR

```python
class KnowledgeGapDetector:
    """
    Identifies knowledge gaps across all agent outputs and synthesized analysis.
    
    CRITICAL RULE: Any uncertainty above threshold MUST be communicated
    to the user. Confident answers with gaps are worse than uncertain ones.
    """
    
    GAP_CONFIDENCE_THRESHOLD = 0.6  # Below this = must flag gap
    
    async def detect_all_gaps(
        self,
        agent_outputs: list[AgentOutput],
        intent: ExtractedIntent,
        reasoning_result: ReasoningResult
    ) -> GapReport:
        """
        Comprehensive gap detection across all analysis layers.
        """
        
        # Collect all data gaps from individual agents
        agent_gaps = self._collect_agent_gaps(agent_outputs)
        
        # Detect gaps in the synthesis itself
        synthesis_gaps = await self._detect_synthesis_gaps(reasoning_result, intent)
        
        # Detect critical user information gaps
        user_gaps = self._detect_user_info_gaps(intent)
        
        # Detect domain knowledge limitations
        domain_gaps = await self._detect_domain_limitations(intent, agent_outputs)
        
        all_gaps = agent_gaps + synthesis_gaps + user_gaps + domain_gaps
        
        # Score each gap by criticality
        scored_gaps = self._score_gaps(all_gaps, intent)
        
        # Determine impact on answer reliability
        reliability_impact = self._calculate_reliability_impact(scored_gaps)
        
        return GapReport(
            all_gaps=scored_gaps,
            critical_gaps=[g for g in scored_gaps if g.criticality == "CRITICAL"],
            high_gaps=[g for g in scored_gaps if g.criticality == "HIGH"],
            total_gap_count=len(all_gaps),
            reliability_impact=reliability_impact,
            questions_to_ask_user=self._generate_clarifying_questions(scored_gaps, intent),
            gaps_in_final_output=self._format_gaps_for_output(scored_gaps)
        )
    
    def _collect_agent_gaps(
        self, 
        outputs: list[AgentOutput]
    ) -> list[KnowledgeGap]:
        """Aggregate gaps flagged by individual agents"""
        
        gaps = []
        for output in outputs:
            for gap_text in output.data_gaps:
                gaps.append(KnowledgeGap(
                    source=f"agent_{output.agent_id}",
                    gap_type="agent_reported",
                    description=gap_text,
                    affects_domains=[output.agent_cluster],
                    criticality=self._assess_criticality(gap_text)
                ))
        return gaps
    
    async def _detect_synthesis_gaps(
        self,
        result: ReasoningResult,
        intent: ExtractedIntent
    ) -> list[KnowledgeGap]:
        """Find gaps in the synthesized output"""
        
        prompt = f"""You are a knowledge gap auditor.

ANALYSIS DOMAIN: {intent.domain}
CORE GOAL: {intent.core_goal}

SYNTHESIZED ANALYSIS:
{result.markdown_response[:3000]}

Identify what this analysis assumes but doesn't know for certain:

1. FACTUAL ASSUMPTIONS: Where are factual claims made without sourcing?
2. NUMERICAL UNCERTAINTY: Where are figures used that may not be accurate for this person?
3. REGIONAL/CONTEXTUAL GAPS: What varies by location/context that's treated as universal?
4. TEMPORAL GAPS: What data might be outdated?
5. INDIVIDUAL-SPECIFIC GAPS: What do we not know about this specific person that matters?

For each gap found, rate criticality:
- CRITICAL: If wrong, the core recommendation changes
- HIGH: If wrong, significant adjustments needed
- MEDIUM: Notable but doesn't change main thrust
- LOW: Minor, easily addressed

Return JSON:
{{
  "gaps": [
    {{
      "description": "what is assumed without knowing",
      "location_in_analysis": "where in the output",
      "gap_type": "factual|numerical|contextual|temporal|individual",
      "criticality": "CRITICAL|HIGH|MEDIUM|LOW",
      "what_would_change": "how recommendation changes if wrong",
      "how_to_fill_gap": "what information would resolve this"
    }}
  ]
}}"""
        
        response = await self.gemini.call("gap_detection", prompt)
        return [KnowledgeGap(**g) for g in response.get("gaps", [])]
    
    def _generate_clarifying_questions(
        self,
        gaps: list,
        intent: ExtractedIntent
    ) -> list[str]:
        """
        Generate questions the system should ask to fill critical gaps.
        These are presented to the user as follow-up questions.
        """
        
        critical_and_high = [g for g in gaps if g.criticality in ("CRITICAL", "HIGH")]
        
        questions = []
        for gap in critical_and_high[:5]:  # Top 5 most important questions
            question = f"To improve this analysis: {gap.how_to_fill_gap}"
            questions.append(question)
        
        return questions
    
    def _format_gaps_for_output(self, gaps: list) -> str:
        """Format gaps for inclusion in final output"""
        
        critical = [g for g in gaps if g.criticality == "CRITICAL"]
        
        if not critical:
            return ""
        
        lines = ["\n⚠️ INFORMATION GAPS AFFECTING THIS ANALYSIS:"]
        for gap in critical[:3]:
            lines.append(f"  • {gap.description}")
            lines.append(f"    Impact: {gap.what_would_change}")
        
        if len(critical) > 3:
            lines.append(f"  + {len(critical) - 3} more gaps (see full report)")
        
        return "\n".join(lines)


@dataclass
class KnowledgeGap:
    source: str
    gap_type: str
    description: str
    affects_domains: list[str]
    criticality: str  # CRITICAL, HIGH, MEDIUM, LOW
    what_would_change: str = ""
    how_to_fill_gap: str = ""
```

---

## 3. CROSS-REFERENCES

- Gap scores reduce → `analysis/confidence_scoring`
- Gaps flagged in → every final output
- User gap questions → fed back into `core/intent_context_extraction`

---

<!-- ============================================================ -->
<!-- SUB-SKILL: risk_analysis_agent -->
<!-- ============================================================ -->

---
name: risk-analysis-agent
description: >
  Comprehensive risk analysis agent covering financial, execution, market, legal,
  psychological, and domain-specific risks. Read this skill when implementing the
  risk analysis layer. Risk analysis is NEVER skipped in AMADIS.
  Always read MASTER_SKILL.md first.
---

# Risk Analysis Agent
## Skill: analysis/risk_analysis_agent

**Prerequisites:** `MASTER_SKILL.md`
**References:** `simulation/failure_replay_engine`, `analysis/confidence_scoring`, `integration/gemini_api`

---

## 1. RISK FRAMEWORK

AMADIS identifies risks across 7 categories, each with its own depth of analysis:

```python
RISK_CATEGORIES = {
    "financial": {
        "subcategories": ["capital_requirements", "cash_flow", "debt_risk", "return_timeline", "funding_risk"],
        "weight": 0.20,
        "always_analyze": True
    },
    "execution": {
        "subcategories": ["implementation_complexity", "timeline_risk", "resource_constraints", "skill_gaps"],
        "weight": 0.20,
        "always_analyze": True
    },
    "market": {
        "subcategories": ["demand_risk", "competition", "timing", "regulatory_change", "technology_disruption"],
        "weight": 0.15,
        "always_analyze": True
    },
    "legal_regulatory": {
        "subcategories": ["compliance", "licensing", "liability", "intellectual_property"],
        "weight": 0.15,
        "always_analyze": True
    },
    "psychological_behavioral": {
        "subcategories": ["motivation_collapse", "cognitive_biases", "unrealistic_expectations", "burnout"],
        "weight": 0.15,
        "always_analyze": True
    },
    "external_dependencies": {
        "subcategories": ["third_party_risks", "economic_conditions", "political_factors"],
        "weight": 0.10,
        "always_analyze": False  # Context-dependent
    },
    "domain_specific": {
        "subcategories": ["varies by domain"],
        "weight": 0.05,
        "always_analyze": True
    }
}
```

---

## 2. RISK ANALYSIS ENGINE

```python
class RiskAnalysisAgent:
    """
    Comprehensive risk analyst. Never softens risk assessments.
    Must identify a minimum of 3 risks per category.
    """
    
    MINIMUM_RISKS_PER_CATEGORY = 3
    
    async def analyze(
        self,
        plan: dict,
        intent: ExtractedIntent,
        agent_outputs: list[AgentOutput]
    ) -> RiskReport:
        """
        Run all risk categories in parallel.
        """
        
        risk_tasks = [
            self._analyze_category(category, config, plan, intent)
            for category, config in RISK_CATEGORIES.items()
            if config["always_analyze"] or self._category_relevant(category, intent)
        ]
        
        category_results = await asyncio.gather(*risk_tasks)
        
        # Synthesize across all categories
        synthesis = await self._synthesize_risks(category_results, intent)
        
        return RiskReport(
            categories=dict(zip([c for c in RISK_CATEGORIES if RISK_CATEGORIES[c]["always_analyze"]], category_results)),
            overall_risk_level=synthesis["overall_level"],
            top_5_risks=synthesis["top_5"],
            risk_interactions=synthesis["interactions"],
            must_address_before_starting=synthesis["blockers"],
            risk_mitigation_plan=synthesis["mitigations"]
        )
    
    async def _analyze_category(
        self,
        category: str,
        config: dict,
        plan: dict,
        intent: ExtractedIntent
    ) -> CategoryRisk:
        """Analyze one risk category deeply"""
        
        prompt = f"""You are a {category.replace("_", " ")} risk specialist.

PLAN: {str(plan)[:2000]}
USER PROFILE: {str(intent.user_profile)}
GOAL: {intent.core_goal}

Analyze ALL {category.replace("_", " ")} risks in this plan.

For each risk you identify:
1. RISK NAME: Clear, specific name
2. PROBABILITY: What % chance does this risk materialize? (0-100%)
3. IMPACT: If it does materialize, how bad on scale 1-5?
4. TIMELINE: When is this risk most likely to occur?
5. TRIGGERS: What specific conditions would cause this risk?
6. EARLY WARNINGS: What signals would appear BEFORE this risk materializes?
7. MITIGATION: Specific, actionable steps to reduce probability or impact

RULES:
- Minimum {self.MINIMUM_RISKS_PER_CATEGORY} risks identified
- No risk may be described as "low" unless you have specific evidence
- Each mitigation must be concrete, not generic
- Include risks that are commonly overlooked

Return JSON:
{{
  "category": "{category}",
  "risks": [
    {{
      "name": "specific risk name",
      "description": "what this risk means in practice",
      "probability_percent": 0-100,
      "impact_level": 1-5,
      "risk_score": probability * impact / 100,
      "timeline": "when most likely",
      "triggers": ["trigger 1", "trigger 2"],
      "early_warnings": ["warning sign 1", "warning sign 2"],
      "mitigation": {{
        "preventive_actions": ["action 1", "action 2"],
        "contingency_plan": "what to do if it happens",
        "mitigation_effectiveness": 0.0-1.0
      }}
    }}
  ],
  "category_risk_summary": "one paragraph summary",
  "category_risk_level": "LOW|MEDIUM|HIGH|CRITICAL"
}}"""
        
        response = await self.gemini.call(f"risk_{category}", prompt)
        return CategoryRisk(**response)
```

---

## 3. RISK INTERACTION ANALYSIS

```python
async def _analyze_risk_interactions(
    self,
    categories: list[CategoryRisk]
) -> list[RiskInteraction]:
    """
    Find risks that compound each other.
    A+B together is worse than A or B individually.
    """
    
    all_risks = []
    for cat in categories:
        all_risks.extend(cat.risks)
    
    prompt = f"""You are a risk interaction analyst.

ALL IDENTIFIED RISKS:
{chr(10).join([f"- {r.name}: {r.description}" for r in all_risks[:30]])}

Find risk INTERACTIONS — pairs or groups of risks that together
are worse than any individual risk alone.

Examples:
- "Cash flow risk" + "key employee departure" = company collapses
- "Market timing risk" + "regulatory change" = product becomes illegal when ready
- "Skill gap" + "timeline pressure" = forced shortcuts that create technical debt

Return JSON:
{{
  "interactions": [
    {{
      "risks_involved": ["risk_a", "risk_b"],
      "compounding_effect": "how they make each other worse",
      "combined_severity": "LOW|MEDIUM|HIGH|CATASTROPHIC",
      "prevention": "what specifically prevents this combination"
    }}
  ]
}}"""
    
    response = await self.gemini.call("risk_interactions", prompt)
    return [RiskInteraction(**i) for i in response.get("interactions", [])]
```

---

## 4. CROSS-REFERENCES

- Risk scores flow to → `analysis/confidence_scoring`
- Risk agents defined in → `core/agent_cluster_architecture` (RISK cluster)
- Pre-mortem analysis → `simulation/failure_replay_engine`
- Risk output to synthesis → `reasoning/multi_layer_reasoning_pipeline`

