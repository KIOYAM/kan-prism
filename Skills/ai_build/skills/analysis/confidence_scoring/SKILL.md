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
