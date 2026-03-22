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
