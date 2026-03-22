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
