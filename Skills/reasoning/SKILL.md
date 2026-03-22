---
name: amadis-reasoning
description: >
  Combined AMADIS skill for the reasoning cluster. Contains all sub-skills
  under this domain in one unified reference file.
---

# AMADIS — REASONING CLUSTER (Combined Skill)

---

<!-- ============================================================ -->
<!-- SUB-SKILL: context_expansion_engine -->
<!-- ============================================================ -->

---
name: context-expansion-engine
description: >
  Expands small or vague user inputs into rich, full-context representations
  that downstream agents can work with. Read this skill when implementing the
  context enrichment layer that prevents agents from working with incomplete
  information. Always read MASTER_SKILL.md first.
---

# Context Expansion Engine
## Skill: reasoning/context_expansion_engine

**Prerequisites:** `MASTER_SKILL.md`
**Used by:** `core/intent_context_extraction`
**References:** `integration/gemini_api`

---

## 1. PURPOSE

Users often provide minimal context: "I want to be a doctor."
This lacks: current educational level, location, financial situation, timeline, motivation, etc.

The Context Expansion Engine:
1. Identifies what information is implicit in the query
2. Makes reasonable inferences (explicitly labeled as inferences)
3. Flags what information is genuinely unknown
4. Builds a comprehensive context object for downstream agents

---

## 2. EXPANSION ENGINE

```python
class ContextExpansionEngine:
    """
    Transforms minimal user input into rich analytical context.
    
    Key principle: Never fabricate — distinguish between:
    - STATED: User explicitly said this
    - INFERRED: Reasonably implied by context
    - ASSUMED: Necessary assumption (explicitly labeled)
    - UNKNOWN: Cannot be determined (must be flagged)
    """
    
    async def expand(self, parsed_intent: dict) -> str:
        """
        Main expansion pipeline.
        Returns rich context string for agent consumption.
        """
        
        # Stage A: Identify what's known
        knowledge_map = await self._map_knowledge(parsed_intent)
        
        # Stage B: Fill gaps with labeled inferences
        enriched = await self._enrich_with_inferences(knowledge_map, parsed_intent)
        
        # Stage C: Domain-specific context injection
        domain_context = await self._inject_domain_context(enriched, parsed_intent)
        
        # Stage D: Build final context string
        return self._build_context_string(domain_context)
    
    async def _map_knowledge(self, intent: dict) -> KnowledgeMap:
        """Classify what we know vs don't know"""
        
        prompt = f"""You are a knowledge state analyzer.

USER INPUT: {intent.get("raw_input")}
EXTRACTED DATA: {json.dumps(intent, indent=2)}

Map the knowledge state for this analysis:

For each important dimension, classify as:
- STATED: User explicitly provided this
- INFERRED: Can be reasonably derived from what was said
- ASSUMED: Must assume something to proceed (label it clearly)
- UNKNOWN: Cannot determine, needs to be asked or flagged

Dimensions to map:
- Current education/experience level
- Financial situation
- Geographic location/constraints
- Timeline/urgency
- Motivation/why they want this
- Prior attempts at this goal
- Support system/network
- Risk tolerance
- Alternative options they've considered
- Specific obstacles they've identified

Return JSON with each dimension classified."""
        
        response = await self.gemini.call("knowledge_mapping", prompt)
        return KnowledgeMap(**response)
    
    async def _enrich_with_inferences(
        self, 
        knowledge_map: KnowledgeMap,
        original_intent: dict
    ) -> EnrichedContext:
        """Fill knowledge gaps with clearly labeled inferences"""
        
        gaps = knowledge_map.get_gaps()  # INFERRED + ASSUMED + UNKNOWN items
        
        if not gaps:
            return EnrichedContext(base=knowledge_map, inferences={})
        
        prompt = f"""You are a contextual inference engine.

KNOWN FACTS: {json.dumps(knowledge_map.stated_facts, indent=2)}
QUERY: {original_intent.get("raw_input")}
DOMAIN: {original_intent.get("domain")}

For each gap, make the most reasonable inference based on:
1. What the user said (stated facts)
2. Statistical norms for this domain/situation
3. Logical necessity

GAPS TO FILL:
{json.dumps(gaps, indent=2)}

For each gap, provide:
- Your inferred value
- Confidence in inference (0.0-1.0)
- Reasoning for inference
- What would change if this inference is wrong

Return JSON. Mark every inference explicitly as INFERRED or ASSUMED.
NEVER present an inference as a stated fact."""
        
        response = await self.gemini.call("gap_inference", prompt)
        return EnrichedContext(base=knowledge_map, inferences=response)
    
    async def _inject_domain_context(
        self,
        enriched: EnrichedContext,
        intent: dict
    ) -> dict:
        """Add domain-specific background knowledge"""
        
        domain = intent.get("domain", "general")
        
        domain_knowledge = DOMAIN_CONTEXT_LIBRARY.get(domain, {})
        
        prompt = f"""You are a domain context injector.

USER SITUATION: {enriched.to_summary()}
DOMAIN: {domain}
DOMAIN BACKGROUND: {json.dumps(domain_knowledge, indent=2)}

Add relevant domain context that will help agents analyze this situation:

1. INDUSTRY NORMS: Standard benchmarks, typical paths, common timelines
2. CURRENT LANDSCAPE: Market conditions, competition, opportunities
3. CRITICAL THRESHOLDS: Key milestones or minimum requirements
4. COMMON PITFALLS: What people in this situation commonly get wrong
5. SUCCESS FACTORS: What distinguishes successful outcomes

Return JSON with enriched context."""
        
        response = await self.gemini.call("domain_context_injection", prompt)
        return response
    
    def _build_context_string(self, full_context: dict) -> str:
        """Format context for agent consumption"""
        
        sections = []
        
        if full_context.get("stated_facts"):
            sections.append("=== STATED FACTS ===")
            for fact in full_context["stated_facts"]:
                sections.append(f"  • {fact}")
        
        if full_context.get("inferences"):
            sections.append("\n=== INFERENCES (labeled) ===")
            for item in full_context["inferences"]:
                sections.append(
                    f"  [INFERRED, confidence={item['confidence']:.0%}] {item['value']}"
                )
        
        if full_context.get("unknowns"):
            sections.append("\n=== INFORMATION GAPS (flag in output) ===")
            for gap in full_context["unknowns"]:
                sections.append(f"  [UNKNOWN] {gap}")
        
        if full_context.get("domain_context"):
            sections.append("\n=== DOMAIN CONTEXT ===")
            for key, val in full_context["domain_context"].items():
                sections.append(f"  {key}: {val}")
        
        return "\n".join(sections)
```

---

## 3. CROSS-REFERENCES

- Called by → `core/intent_context_extraction`
- Output used by → all agent prompts (injected as context)
- Gemini patterns → `integration/gemini_api`

---

<!-- ============================================================ -->
<!-- SUB-SKILL: cross_agent_debate -->
<!-- ============================================================ -->

---
name: cross-agent-debate
description: >
  The AMADIS cross-agent debate system — where agents argue, counter-argue,
  and a judge produces a verdict. Read this skill when implementing the debate
  protocol between agents with conflicting analyses. This creates deep,
  battle-tested intelligence. Always read MASTER_SKILL.md first.
---

# Cross-Agent Debate
## Skill: reasoning/cross_agent_debate

**Prerequisites:** `MASTER_SKILL.md`
**Used by:** `core/meta_controller`, `reasoning/multi_layer_reasoning_pipeline`
**References:** `integration/gemini_api`, `memory/memory_system`

---

## 1. DEBATE ARCHITECTURE

The Cross-Agent Debate is a 3-round structured argumentation system:

```
Round 1: OPENING ARGUMENTS
  → Each conflicting agent presents its position
  → Must include evidence and reasoning, not just assertions

Round 2: COUNTER-ARGUMENTS
  → Each agent responds to the other's Round 1 argument
  → Must directly address specific claims made

Round 3: FINAL STATEMENTS + JUDGE VERDICT
  → Agents summarize strongest points
  → Judge Agent weighs evidence and renders decision
  → Judge can also reach "both are partially correct" verdict
```

---

## 2. DEBATE ENGINE

```python
class CrossAgentDebateEngine:
    """
    Conducts structured 3-round debates between conflicting agent outputs.
    The debate produces a judge-verified synthesis that is more reliable
    than simple averaging or taking the highest-confidence output.
    """
    
    DEBATE_ROUNDS = 3
    
    async def conduct_debate(
        self,
        conflict: ConflictGroup,
        all_agent_outputs: list[AgentOutput],
        intent: ExtractedIntent
    ) -> DebateOutcome:
        """
        Full 3-round debate execution.
        Returns a judge-verified resolution.
        """
        
        debate_record = DebateRecord(
            topic=conflict.topic,
            conflict_type=conflict.conflict_type,
            agents_debating=[a.agent_id for a in conflict.conflicting_agents],
            rounds=[]
        )
        
        # Round 1: Opening arguments
        round_1 = await self._round_1_opening_arguments(conflict, intent)
        debate_record.rounds.append(round_1)
        
        # Round 2: Counter-arguments
        round_2 = await self._round_2_counter_arguments(conflict, round_1, intent)
        debate_record.rounds.append(round_2)
        
        # Round 3: Final statements
        round_3 = await self._round_3_final_statements(conflict, round_1, round_2, intent)
        debate_record.rounds.append(round_3)
        
        # Judge verdict
        verdict = await self._judge_verdict(debate_record, intent)
        
        return DebateOutcome(
            topic=conflict.topic,
            verdict=verdict,
            winning_position=verdict.winning_position,
            confidence=verdict.confidence,
            key_insights=verdict.key_insights,
            debate_record=debate_record
        )
    
    async def _round_1_opening_arguments(
        self,
        conflict: ConflictGroup,
        intent: ExtractedIntent
    ) -> DebateRound:
        """Each agent presents its case"""
        
        argument_tasks = []
        for agent_claim in conflict.conflicting_agents:
            prompt = f"""You are presenting an opening argument in an AI debate.

TOPIC: {conflict.topic}
YOUR POSITION: {agent_claim.analysis}
YOUR AGENT ROLE: {agent_claim.agent_id}
CONTEXT: {intent.core_goal}

Present your opening argument. Requirements:
1. State your core position clearly
2. Provide 3-5 pieces of evidence supporting your position
3. Explain the implications if your position is correct
4. Acknowledge any genuine weaknesses in your position
5. NO rhetorical tricks — pure evidence-based argument

Return JSON:
{{
  "agent_id": "{agent_claim.agent_id}",
  "round": 1,
  "core_position": "clear statement of your position",
  "evidence": ["evidence 1", "evidence 2", "evidence 3"],
  "implications": "what happens if this position is correct",
  "acknowledged_weaknesses": ["weakness 1", "weakness 2"],
  "confidence": 0.0-1.0
}}"""
            
            argument_tasks.append(
                self.gemini.call(f"debate_r1_{agent_claim.agent_id}", prompt)
            )
        
        # All agents argue simultaneously
        arguments = await asyncio.gather(*argument_tasks)
        
        return DebateRound(
            round_number=1,
            round_type="opening_arguments",
            positions=[DebatePosition(**arg) for arg in arguments]
        )
    
    async def _round_2_counter_arguments(
        self,
        conflict: ConflictGroup,
        round_1: DebateRound,
        intent: ExtractedIntent
    ) -> DebateRound:
        """Each agent responds to the other's Round 1 argument"""
        
        counter_tasks = []
        
        for i, agent_claim in enumerate(conflict.conflicting_agents):
            # Get opponents' Round 1 arguments
            opponent_args = [
                pos for pos in round_1.positions
                if pos.agent_id != agent_claim.agent_id
            ]
            
            prompt = f"""You are delivering a counter-argument in Round 2 of an AI debate.

TOPIC: {conflict.topic}
YOUR POSITION FROM ROUND 1: {round_1.positions[i].core_position}

OPPONENT ARGUMENTS TO COUNTER:
{chr(10).join([f"[{arg.agent_id}]: {arg.core_position}" for arg in opponent_args])}

OPPONENT EVIDENCE:
{chr(10).join([str(arg.evidence) for arg in opponent_args])}

Deliver your counter-argument. Requirements:
1. Directly address specific claims made by opponents — don't ignore them
2. Point out logical flaws, missing data, or incorrect assumptions
3. Strengthen your original position with new evidence
4. If an opponent made a valid point you agree with, acknowledge it honestly
5. No strawmanning — engage with their actual argument

Return JSON:
{{
  "agent_id": "{agent_claim.agent_id}",
  "round": 2,
  "direct_rebuttals": [
    {{"opponent_claim": "...", "rebuttal": "...", "rebuttal_strength": "strong|moderate|weak"}}
  ],
  "acknowledged_opponent_points": ["valid point 1 you concede"],
  "strengthened_evidence": ["new evidence 1", "new evidence 2"],
  "updated_confidence": 0.0-1.0
}}"""
            
            counter_tasks.append(
                self.gemini.call(f"debate_r2_{agent_claim.agent_id}", prompt)
            )
        
        counters = await asyncio.gather(*counter_tasks)
        
        return DebateRound(
            round_number=2,
            round_type="counter_arguments",
            positions=[CounterPosition(**c) for c in counters]
        )
    
    async def _judge_verdict(
        self, 
        debate_record: DebateRecord,
        intent: ExtractedIntent
    ) -> JudgeVerdict:
        """
        Independent judge evaluates all arguments and renders a verdict.
        The judge has no prior allegiance to any position.
        """
        
        debate_summary = self._format_debate_for_judge(debate_record)
        
        prompt = f"""You are an impartial judge evaluating an AI agent debate.

DEBATE TOPIC: {debate_record.topic}
CONTEXT (user goal): {intent.core_goal}

COMPLETE DEBATE RECORD:
{debate_summary}

Render your verdict based ONLY on:
1. Quality of evidence provided
2. Logical consistency of arguments
3. Direct engagement with opposing arguments
4. Relevance to the actual user situation

Verdict options:
- POSITION_A_WINS: Position A is better supported
- POSITION_B_WINS: Position B is better supported
- BOTH_PARTIALLY_CORRECT: Both have merit in different aspects
- NEITHER_ADEQUATE: Both positions are flawed (must explain why)

Return JSON:
{{
  "verdict": "POSITION_A_WINS|POSITION_B_WINS|BOTH_PARTIALLY_CORRECT|NEITHER_ADEQUATE",
  "winning_position": "summary of the winning/best view",
  "confidence": 0.0-1.0,
  "reasoning": "why this verdict was reached",
  "key_insights": ["insight 1 from the debate", "insight 2", "insight 3"],
  "what_both_sides_missed": ["gap 1", "gap 2"],
  "synthesis": "integrated view that takes the best from all sides",
  "implications_for_user": "what this means for the user's situation"
}}

RULE: The winning position must be justified with specific reference to the evidence provided,
not just general statements."""
        
        response = await self.gemini.call("judge_verdict", prompt)
        return JudgeVerdict(**response)
    
    async def run_global_debate(
        self,
        all_outputs: list[AgentOutput],
        intent: ExtractedIntent
    ) -> list[DebateOutcome]:
        """
        Conducts debates on ALL major conflict points simultaneously.
        Returns list of debate outcomes for the synthesis stage.
        """
        
        # Find all significant conflicts
        conflicts = self.conflict_detector.find_all_conflicts(all_outputs)
        
        if not conflicts:
            return []
        
        # Run all debates in parallel (each debate is internally sequential)
        debate_tasks = [
            self.conduct_debate(conflict, all_outputs, intent)
            for conflict in conflicts
        ]
        
        outcomes = await asyncio.gather(*debate_tasks, return_exceptions=True)
        
        valid_outcomes = [o for o in outcomes if isinstance(o, DebateOutcome)]
        
        return valid_outcomes
```

---

## 3. DEBATE RECORD FORMAT (for ledger/memory)

```python
@dataclass
class DebateRecord:
    topic: str
    conflict_type: str
    agents_debating: list[str]
    rounds: list[DebateRound]
    verdict: JudgeVerdict | None = None
    debate_duration_ms: int = 0

@dataclass
class DebateOutcome:
    topic: str
    verdict: JudgeVerdict
    winning_position: str
    confidence: float
    key_insights: list[str]
    debate_record: DebateRecord
```

---

## 4. CROSS-REFERENCES

- Debate conflicts come from → `core/meta_controller` (ConflictResolver)
- Debate feeds into → `reasoning/multi_layer_reasoning_pipeline` (Stage 5-6)
- Debate results stored in → `memory/memory_system`
- Gemini call patterns → `integration/gemini_api`

---

<!-- ============================================================ -->
<!-- SUB-SKILL: multi_layer_reasoning_pipeline -->
<!-- ============================================================ -->

---
name: multi-layer-reasoning-pipeline
description: >
  The 6-stage multi-layer reasoning pipeline that transforms raw agent outputs into
  deep, structured intelligence. Read this skill when implementing the reasoning
  chain that takes parallel agent results and synthesizes them into a final, 
  validated, multi-perspective output. Always read MASTER_SKILL.md first.
---

# Multi-Layer Reasoning Pipeline
## Skill: reasoning/multi_layer_reasoning_pipeline

**Prerequisites:** `MASTER_SKILL.md`, `core/meta_controller`
**References:** `reasoning/cross_agent_debate`, `reasoning/self_critic_loop`, `reasoning/multi_perspective_engine`, `analysis/confidence_scoring`, `integration/gemini_api`

---

## 1. PIPELINE OVERVIEW

Single-prompt reasoning = shallow output. Multi-layer reasoning = deep intelligence.

The 6-stage pipeline ensures every response goes through increasing levels of analytical depth:

```
Stage 1: UNDERSTANDING    → What is actually being asked?
Stage 2: EXPANSION        → All possible interpretations and angles
Stage 3: DEEP ANALYSIS    → Technical, practical, resource analysis
Stage 4: RISK EVALUATION  → What can go wrong and how badly
Stage 5: CONTRADICTION CHECK → Where do agent outputs conflict?
Stage 6: FINAL SYNTHESIS  → Unified, honest, actionable output
```

---

## 2. PIPELINE IMPLEMENTATION

```python
class ReasoningPipeline:
    """
    Orchestrates the 6-stage reasoning process.
    Each stage builds on the previous stage's output.
    Stages 1-3 can run in parallel when inputs are available.
    Stages 4-6 require sequential execution.
    """
    
    def __init__(self, gemini_client, memory_system):
        self.gemini = gemini_client
        self.memory = memory_system
        self.stages = self._init_stages()
    
    async def run(
        self, 
        agent_outputs: list[AgentOutput],
        intent: ExtractedIntent,
        run_id: str
    ) -> ReasoningResult:
        """
        Execute all 6 stages and return synthesized output.
        """
        
        context = ReasoningContext(
            agent_outputs=agent_outputs,
            intent=intent,
            run_id=run_id,
            stage_results={}
        )
        
        # Stages 1-3 can be parallelized (they work on raw agent outputs)
        stage_1_3_results = await asyncio.gather(
            self.stages[1].run(context),
            self.stages[2].run(context),
            self.stages[3].run(context)
        )
        
        context.stage_results[1] = stage_1_3_results[0]
        context.stage_results[2] = stage_1_3_results[1]
        context.stage_results[3] = stage_1_3_results[2]
        
        # Stages 4-6 require prior stages
        for stage_num in [4, 5, 6]:
            result = await self.stages[stage_num].run(context)
            context.stage_results[stage_num] = result
        
        return self._build_final_result(context)


# ── STAGE 1: UNDERSTANDING ─────────────────────────────────────────────────
class Stage1Understanding:
    """
    Re-examines the user's request in light of all agent findings.
    Ensures the pipeline is answering the right question.
    """
    
    PROMPT = """You are a deep understanding agent.

USER'S ORIGINAL REQUEST: {raw_input}
USER'S CORE GOAL: {core_goal}
HIDDEN INTENT DETECTED: {hidden_intent}

AGENT FINDINGS SUMMARY:
{agent_findings_summary}

Re-examine what the user is REALLY asking for.
Consider:
1. Is the stated goal the real goal? (often it's not)
2. What underlying fear or desire drives this request?
3. What would "success" actually look like for them?
4. What are they NOT asking but should be?
5. What dangerous assumptions are embedded in their request?

Return JSON:
{{
  "true_question": "the real question being asked",
  "stated_vs_actual_goal_delta": "difference between what they said and what they need",
  "success_definition": "what success actually looks like",
  "unasked_questions": ["question they should have asked 1", "question 2"],
  "dangerous_assumptions": ["assumption 1", "assumption 2"],
  "reframed_query": "cleaner version of the question that captures the real need"
}}"""
    
    async def run(self, context: ReasoningContext) -> Stage1Result:
        agent_summary = self._summarize_agent_outputs(context.agent_outputs)
        
        response = await context.gemini.call(
            "stage_1_understanding",
            self.PROMPT.format(
                raw_input=context.intent.raw_input,
                core_goal=context.intent.core_goal,
                hidden_intent=context.intent.hidden_intent,
                agent_findings_summary=agent_summary
            )
        )
        
        return Stage1Result(**response)


# ── STAGE 2: EXPANSION ────────────────────────────────────────────────────
class Stage2Expansion:
    """
    Expands the problem space — finds all directions, alternatives, edge cases.
    """
    
    PROMPT = """You are an idea expansion and problem space agent.

CORE PROBLEM: {reframed_query}
ORIGINAL CONTEXT: {expanded_context}

Expand the problem space fully:

1. ALTERNATIVE PATHS: What are ALL possible ways to achieve this goal?
2. UNCONVENTIONAL APPROACHES: What non-obvious approaches exist?
3. PREREQUISITE GOALS: What smaller goals must be achieved first?
4. PARALLEL GOALS: What other goals should be pursued simultaneously?
5. CONFLICTING GOALS: What within this request conflicts with itself?
6. EDGE CASES: Unusual situations that could dramatically affect the plan
7. ADJACENT OPPORTUNITIES: What related opportunities does this open up?
8. TIMELINE VARIANTS: How do options differ if timeline changes?

Return JSON:
{{
  "alternative_paths": [
    {{"path": "description", "pros": ["p1"], "cons": ["c1"], "likelihood_of_success": 0.0-1.0}}
  ],
  "unconventional_approaches": ["approach1", "approach2"],
  "prerequisite_goals": ["goal1", "goal2"],
  "conflicting_elements": ["conflict1", "conflict2"],
  "edge_cases": ["edge case 1", "edge case 2"],
  "adjacent_opportunities": ["opportunity 1", "opportunity 2"],
  "recommended_primary_path": "which path the data best supports and why"
}}"""
    
    async def run(self, context: ReasoningContext) -> Stage2Result:
        response = await context.gemini.call(
            "stage_2_expansion",
            self.PROMPT.format(
                reframed_query=context.stage_results.get(1, {}).get("reframed_query", context.intent.core_goal),
                expanded_context=context.intent.expanded_context
            )
        )
        return Stage2Result(**response)


# ── STAGE 3: DEEP ANALYSIS ────────────────────────────────────────────────
class Stage3DeepAnalysis:
    """
    Technical, practical, and resource feasibility analysis.
    Brutal honesty required — no softening.
    """
    
    PROMPT = """You are a critical feasibility and resource analysis agent.

GOAL: {core_goal}
AGENT ANALYSIS DATA:
{agent_analysis_data}

Perform ruthlessly honest analysis across all dimensions:

1. TECHNICAL FEASIBILITY (0.0-1.0): Can this actually be done?
   - What technical barriers exist?
   - What specialized knowledge/skills are required?
   - What tools/infrastructure are needed?
   - What has failed historically in similar attempts?

2. PRACTICAL FEASIBILITY (0.0-1.0): Can this person actually do it?
   - Given their current resources
   - Given their timeline
   - Given their experience level
   - Given their constraints

3. RESOURCE REQUIREMENTS:
   - Time: Realistic hours/months/years
   - Money: Minimum viable capital required
   - Skills: Gap analysis vs. what's needed
   - Network: Who do they need to know?
   - Infrastructure: What systems/tools needed?

4. COMPLEXITY FACTORS:
   - Dependencies (what must happen before this can happen)
   - Coordination requirements
   - External factors outside their control

5. REALISTIC OUTCOME RANGE:
   - Best case (10th percentile luck + effort)
   - Expected case (median outcome)
   - Worst case (90th percentile difficulty)

Be brutally honest. If it's extremely difficult, say so with evidence.

Return JSON with all analysis dimensions."""
    
    async def run(self, context: ReasoningContext) -> Stage3Result:
        analysis_data = self._aggregate_agent_analysis(context.agent_outputs)
        
        response = await context.gemini.call(
            "stage_3_deep_analysis",
            self.PROMPT.format(
                core_goal=context.intent.core_goal,
                agent_analysis_data=analysis_data
            )
        )
        return Stage3Result(**response)


# ── STAGE 4: RISK EVALUATION ──────────────────────────────────────────────
class Stage4RiskEvaluation:
    """
    Comprehensive risk analysis from all risk agents + meta-risk synthesis.
    Safety-first: risk is NEVER underweighted.
    """
    
    PROMPT = """You are a comprehensive risk synthesis agent.

GOAL: {core_goal}
ANALYSIS SO FAR: {prior_analysis}
RISK AGENT OUTPUTS: {risk_agent_outputs}

Synthesize ALL risk dimensions into a unified risk picture:

1. CRITICAL RISKS (P(failure) > 30%):
   For each: Probability, Impact, Detection time, Mitigation options

2. MODERATE RISKS (P(failure) 10-30%):
   For each: Probability, Impact, Early warning signs

3. LOW PROBABILITY BUT HIGH IMPACT RISKS:
   For each: Trigger conditions, Impact if triggered

4. HIDDEN RISKS (not obvious but real):
   Risks that are commonly overlooked in this type of situation

5. RISK INTERDEPENDENCIES:
   How risks compound each other

6. RISK MITIGATION STRATEGIES:
   Concrete actions to reduce top 3 risks

7. OVERALL RISK PROFILE:
   Conservative rating: LOW / MEDIUM / HIGH / VERY HIGH
   With evidence-based justification

RULE: Do NOT soften risk assessments. If risk is HIGH, say HIGH.

Return JSON with complete risk analysis."""
    
    async def run(self, context: ReasoningContext) -> Stage4Result:
        risk_outputs = [o for o in context.agent_outputs 
                       if o.agent_cluster == "RISK"]
        
        response = await context.gemini.call(
            "stage_4_risk_evaluation",
            self.PROMPT.format(
                core_goal=context.intent.core_goal,
                prior_analysis=json.dumps(context.stage_results.get(3, {}), indent=2),
                risk_agent_outputs=self._format_risk_outputs(risk_outputs)
            )
        )
        return Stage4Result(**response)


# ── STAGE 5: CONTRADICTION CHECK ──────────────────────────────────────────
class Stage5ContradictionCheck:
    """
    Finds and resolves contradictions between agent outputs.
    Ensures the final synthesis is internally consistent.
    """
    
    PROMPT = """You are a contradiction detection and resolution agent.

AGENT OUTPUTS SUMMARY: {all_agent_outputs}
STAGE 1-4 ANALYSIS: {stages_summary}

Find ALL contradictions:

1. FACTUAL CONTRADICTIONS: Where agents state conflicting facts
2. RISK CONTRADICTIONS: Where risk assessments conflict
3. TIMELINE CONTRADICTIONS: Where time estimates conflict
4. FEASIBILITY CONTRADICTIONS: Where agents disagree on what's possible
5. RECOMMENDATION CONTRADICTIONS: Where advice conflicts

For each contradiction:
- Identify both positions
- Assess which position has stronger evidence
- Resolve with evidence-based reasoning
- OR explicitly state it's unresolvable and present both views

Return JSON:
{{
  "contradictions_found": [
    {{
      "type": "factual|risk|timeline|feasibility|recommendation",
      "position_a": "first view",
      "position_b": "second view",
      "resolution": "which is correct and why",
      "confidence_in_resolution": 0.0-1.0,
      "unresolvable": true|false
    }}
  ],
  "resolved_consensus": "unified view after resolving contradictions",
  "remaining_uncertainties": ["uncertainty 1", "uncertainty 2"]
}}"""
    
    async def run(self, context: ReasoningContext) -> Stage5Result:
        response = await context.gemini.call(
            "stage_5_contradiction_check",
            self.PROMPT.format(
                all_agent_outputs=self._summarize_all_outputs(context.agent_outputs),
                stages_summary=self._summarize_stages(context.stage_results)
            )
        )
        return Stage5Result(**response)


# ── STAGE 6: FINAL SYNTHESIS ──────────────────────────────────────────────
class Stage6Synthesis:
    """
    Produces the final, actionable output combining all prior stages.
    This is what the user receives.
    """
    
    PROMPT = """You are the master synthesis agent for AMADIS.

You have access to 6 stages of deep analysis. Synthesize into a final, actionable response.

USER'S REAL QUESTION: {true_question}
USER PROFILE: {user_profile}

STAGE 1 — Understanding: {stage_1}
STAGE 2 — Expansion: {stage_2}
STAGE 3 — Deep Analysis: {stage_3}
STAGE 4 — Risk Evaluation: {stage_4}
STAGE 5 — Contradiction Resolution: {stage_5}

CROSS-AGENT DEBATE OUTCOME: {debate_outcome}
SELF-CRITIC FEEDBACK: {critic_feedback}

Synthesize into the final response following this structure:

1. REALITY CHECK (be honest about difficulty level)
2. RECOMMENDED PATH (with reasoning)
3. CRITICAL REQUIREMENTS (what must be true for this to work)
4. STEP-BY-STEP PLAN (concrete, timeline-specific)
5. KEY RISKS + MITIGATIONS (top 5, with specific responses)
6. ALTERNATIVES (if primary path fails)
7. WHAT TO DO IN THE NEXT 30 DAYS (immediate actions)
8. HONEST ASSESSMENT (overall likelihood of success with evidence)

RULES:
- No false motivation
- No vague advice ("work hard", "stay focused")
- Every recommendation must be specific and actionable
- Every risk must have a mitigation strategy
- If something is unlikely to succeed, say so clearly with evidence

Return structured JSON and a human-readable markdown version."""
    
    async def run(self, context: ReasoningContext) -> Stage6Result:
        response = await context.gemini.call(
            "stage_6_synthesis",
            self.PROMPT.format(
                true_question=context.stage_results.get(1, {}).get("true_question", context.intent.core_goal),
                user_profile=str(context.intent.user_profile),
                stage_1=json.dumps(context.stage_results.get(1, {}), indent=2)[:2000],
                stage_2=json.dumps(context.stage_results.get(2, {}), indent=2)[:2000],
                stage_3=json.dumps(context.stage_results.get(3, {}), indent=2)[:2000],
                stage_4=json.dumps(context.stage_results.get(4, {}), indent=2)[:2000],
                stage_5=json.dumps(context.stage_results.get(5, {}), indent=2)[:2000],
                debate_outcome=context.debate_outcome or "Not yet completed",
                critic_feedback=context.critic_feedback or "Not yet completed"
            )
        )
        return Stage6Result(**response)
```

---

## 3. OUTPUT STRUCTURE

The final pipeline output always follows this schema:

```python
@dataclass
class ReasoningResult:
    # Core output
    true_question: str
    recommended_path: str
    critical_requirements: list[str]
    step_by_step_plan: list[PlanStep]
    key_risks_with_mitigations: list[RiskMitigation]
    alternatives: list[str]
    immediate_actions_30_days: list[str]
    honest_assessment: str
    
    # Scores
    feasibility_score: float        # 0.0-1.0
    risk_score: float               # 0.0-1.0
    confidence_score: float         # 0.0-1.0
    
    # Metadata
    stages_completed: list[int]
    contradictions_resolved: int
    agents_contributed: list[str]
    
    # Formatted output
    markdown_response: str          # Human-readable version
```

---

## 4. CROSS-REFERENCES

- For debate between stages → `reasoning/cross_agent_debate`
- For iterating on output quality → `reasoning/self_critic_loop`
- For multiple viewpoints → `reasoning/multi_perspective_engine`
- For confidence scores → `analysis/confidence_scoring`
- For Gemini prompt patterns → `integration/gemini_api`

---

<!-- ============================================================ -->
<!-- SUB-SKILL: multi_perspective_engine -->
<!-- ============================================================ -->

---
name: multi-perspective-engine
description: >
  Analyzes every situation from 5 distinct cognitive perspectives: Optimist,
  Pessimist, Realist, Expert, and Contrarian. Read this skill when implementing
  the perspective simulation that prevents single-viewpoint bias in AMADIS outputs.
  Always read MASTER_SKILL.md first.
---

# Multi-Perspective Engine
## Skill: reasoning/multi_perspective_engine

**Prerequisites:** `MASTER_SKILL.md`
**References:** `integration/gemini_api`, `reasoning/cross_agent_debate`

---

## 1. FIVE PERSPECTIVES

```python
PERSPECTIVE_DEFINITIONS = {
    "optimist": {
        "role": "Best-case scenario analyst",
        "bias": "Looks for ways it CAN work",
        "value": "Identifies genuine opportunities and strengths",
        "warning": "Prone to overlooking obstacles",
        "weight": 0.15  # Lowest weight — optimism is most biased
    },
    "pessimist": {
        "role": "Worst-case scenario analyst",
        "bias": "Looks for ways it WILL fail",
        "value": "Surfaces risks that optimists miss",
        "warning": "May recommend paralysis",
        "weight": 0.20
    },
    "realist": {
        "role": "Most-likely scenario analyst",
        "bias": "Looks for the PROBABLE outcome",
        "value": "Calibrated probability estimates",
        "warning": "May be too conservative about outliers",
        "weight": 0.35  # Highest weight
    },
    "expert": {
        "role": "Domain authority",
        "bias": "Applies deep domain knowledge",
        "value": "What someone who has done this many times would say",
        "warning": "May not apply to unusual contexts",
        "weight": 0.25
    },
    "contrarian": {
        "role": "Conventional wisdom challenger",
        "bias": "Looks for where consensus is WRONG",
        "value": "Finds non-obvious opportunities and overlooked paths",
        "warning": "May be contrarian for its own sake",
        "weight": 0.05  # Lowest weight — contrarianism is exploratory
    }
}
```

---

## 2. PERSPECTIVE ENGINE

```python
class MultiPerspectiveEngine:
    """
    Generates analysis from 5 distinct cognitive perspectives simultaneously.
    Produces a balanced, bias-corrected synthesis.
    """
    
    async def analyze(
        self,
        context: str,
        intent: ExtractedIntent,
        prior_analysis: dict
    ) -> PerspectiveAnalysis:
        """
        Run all 5 perspectives in parallel, then synthesize.
        """
        
        # All perspectives run simultaneously
        perspective_tasks = [
            self._run_perspective(perspective_name, definition, context, intent, prior_analysis)
            for perspective_name, definition in PERSPECTIVE_DEFINITIONS.items()
        ]
        
        perspective_outputs = await asyncio.gather(*perspective_tasks)
        
        # Build perspective map
        perspectives = {
            output.perspective: output
            for output in perspective_outputs
        }
        
        # Synthesize with weighted combination
        synthesis = await self._synthesize(perspectives, intent)
        
        return PerspectiveAnalysis(
            perspectives=perspectives,
            synthesis=synthesis,
            dominant_perspective=self._find_dominant(perspectives),
            consensus_points=self._find_consensus(perspectives),
            divergence_points=self._find_divergence(perspectives)
        )
    
    async def _run_perspective(
        self,
        perspective_name: str,
        definition: dict,
        context: str,
        intent: ExtractedIntent,
        prior_analysis: dict
    ) -> PerspectiveOutput:
        """Run one perspective analysis"""
        
        prompt = f"""You are the {definition["role"]} for AMADIS.

YOUR ANALYTICAL LENS: {definition["bias"]}
YOUR VALUE: {definition["value"]}
YOUR KNOWN WEAKNESS: {definition["warning"]}

USER'S SITUATION: {context}
CORE GOAL: {intent.core_goal}
PRIOR ANALYSIS AVAILABLE:
{json.dumps(prior_analysis, indent=2)[:2000]}

Analyze EXCLUSIVELY from your {perspective_name.upper()} perspective.
Do not try to be balanced — be authentically {perspective_name}.

Provide:
1. YOUR CORE VIEW: What does this situation look like from your perspective?
2. KEY SIGNALS YOU SEE: What patterns/indicators support your view?
3. WHAT OTHERS MISS: What do other perspectives fail to see?
4. SPECIFIC PREDICTION: What outcome do you predict and why?
5. RECOMMENDED ACTION: What would you advise from your perspective?
6. CONFIDENCE: How confident are you in this view? (0.0-1.0)

Return JSON:
{{
  "perspective": "{perspective_name}",
  "core_view": "your main take",
  "key_signals": ["signal 1", "signal 2", "signal 3"],
  "what_others_miss": ["blind spot 1", "blind spot 2"],
  "prediction": "specific prediction with timeframe",
  "recommended_action": "what you would advise",
  "confidence": 0.0-1.0,
  "strongest_point": "the single most important insight from your perspective"
}}"""
        
        response = await self.gemini.call(f"perspective_{perspective_name}", prompt)
        return PerspectiveOutput(**response)
    
    async def _synthesize(
        self,
        perspectives: dict[str, PerspectiveOutput],
        intent: ExtractedIntent
    ) -> str:
        """
        Weighted synthesis of all perspectives.
        Realist gets most weight; Optimist gets least.
        """
        
        perspectives_text = "

".join([
            f"[{name.upper()}] (weight: {PERSPECTIVE_DEFINITIONS[name]['weight']:.0%})
"
            f"View: {output.core_view}
"
            f"Strongest point: {output.strongest_point}
"
            f"Confidence: {output.confidence}"
            for name, output in perspectives.items()
        ])
        
        prompt = f"""You are a perspective synthesis agent.

GOAL: {intent.core_goal}

FIVE PERSPECTIVES (with weights):
{perspectives_text}

Synthesize these into ONE balanced assessment:
1. Give higher weight to REALIST (35%) and EXPERT (25%) perspectives
2. Give lower weight to OPTIMIST (15%) and CONTRARIAN (5%)
3. PESSIMIST (20%) should be balanced — not dismissed
4. Where perspectives AGREE, treat that as strong signal
5. Where perspectives DISAGREE, investigate why and resolve

Return a 3-5 paragraph synthesis that represents the most accurate
picture achievable from all 5 viewpoints combined."""
        
        return await self.gemini.call_text("perspective_synthesis", prompt)
```

---

## 3. CROSS-REFERENCES

- Perspectives input from → `reasoning/multi_layer_reasoning_pipeline` Stage 2
- Perspective conflicts → `reasoning/cross_agent_debate`
- Results scored by → `analysis/confidence_scoring`

---

<!-- ============================================================ -->
<!-- SUB-SKILL: self_critic_loop -->
<!-- ============================================================ -->

---
name: self-critic-loop
description: >
  The AMADIS self-improvement loop that runs the synthesized output through
  2-3 rounds of AI critique and revision before presenting to the user.
  Read this skill when implementing the post-synthesis quality improvement
  cycle. Always read MASTER_SKILL.md first.
---

# Self-Critic Loop
## Skill: reasoning/self_critic_loop

**Prerequisites:** `MASTER_SKILL.md`
**Used by:** `core/meta_controller`, `reasoning/multi_layer_reasoning_pipeline`
**References:** `integration/gemini_api`, `analysis/confidence_scoring`

---

## 1. PURPOSE

The Self-Critic Loop forces the system to challenge its own output before delivery.
Each iteration: Output → Critique → Improve → Critique again

Minimum 2 rounds per CONSTRAINT-008. Stop when score > 0.85 or 3 rounds complete.

---

## 2. CRITIC LOOP ENGINE

```python
class SelfCriticLoop:
    """
    Recursive improvement loop for AMADIS outputs.
    Implements the Output → Evaluate → Score → Improve cycle.
    """
    
    MAX_ITERATIONS = 3
    QUALITY_THRESHOLD = 0.85  # Stop early if quality exceeds this
    
    async def run(
        self,
        initial_output: ReasoningResult,
        intent: ExtractedIntent
    ) -> CriticLoopResult:
        """
        Run the critic loop on the synthesized output.
        Returns improved output + improvement history.
        """
        
        current_output = initial_output
        iterations = []
        
        for iteration in range(self.MAX_ITERATIONS):
            # Critique current output
            critique = await self._critique(current_output, intent, iteration + 1)
            
            # Score the current output
            score = self._score_output(critique)
            
            iterations.append(CriticIteration(
                iteration=iteration + 1,
                output_before=current_output,
                critique=critique,
                quality_score=score
            ))
            
            # Early stopping if quality is high enough
            if score >= self.QUALITY_THRESHOLD and iteration >= 1:
                break
            
            # Improve based on critique
            current_output = await self._improve(current_output, critique, intent)
        
        final_score = self._score_output(
            await self._critique(current_output, intent, "final")
        )
        
        return CriticLoopResult(
            final_output=current_output,
            iterations=iterations,
            improvement_score=final_score - self._score_output(iterations[0].critique),
            iterations_completed=len(iterations)
        )
    
    async def _critique(
        self,
        output: ReasoningResult,
        intent: ExtractedIntent,
        iteration: int | str
    ) -> Critique:
        """
        Critique the current output from 5 dimensions.
        """
        
        prompt = f"""You are a rigorous quality critic for AI decision intelligence systems.

ITERATION: {iteration}
USER'S REAL NEED: {intent.core_goal}
USER PROFILE: {str(intent.user_profile)}

OUTPUT TO CRITIQUE:
{output.markdown_response}

Critique from 5 dimensions. Be harsh — mediocre outputs help no one.

1. COMPLETENESS (0-10): Are all critical aspects covered?
   - Missing topics?
   - Unexplored risks?
   - Unaddressed constraints?

2. SPECIFICITY (0-10): Is the advice actually actionable?
   - Vague recommendations ("work hard") score 0
   - Specific steps with timelines score 10
   - Grade every major recommendation

3. HONESTY (0-10): Is it truthful about difficulty and risks?
   - False positivity scores 0
   - Balanced honest assessment scores 10
   - Are risks adequately weighted?

4. RELEVANCE (0-10): Does it answer the REAL question?
   - Generic advice that ignores their specific situation scores 0
   - Personalized to their exact context scores 10

5. INTERNAL CONSISTENCY (0-10): Does the output contradict itself?
   - Find any logical contradictions
   - Check if risks and recommendations align

Return JSON:
{{
  "scores": {{
    "completeness": 0-10,
    "specificity": 0-10,
    "honesty": 0-10,
    "relevance": 0-10,
    "consistency": 0-10
  }},
  "overall_score": 0-10,
  "critical_flaws": ["flaw 1", "flaw 2"],
  "missing_elements": ["missing 1", "missing 2"],
  "vague_sections": ["section with vague advice 1"],
  "false_positivity_examples": ["example of softened truth"],
  "specific_improvements_required": [
    {{"section": "name", "issue": "problem", "required_change": "what must change"}}
  ],
  "what_is_good": ["genuinely good aspect 1", "aspect 2"]
}}"""
        
        response = await self.gemini.call(f"critic_iteration_{iteration}", prompt)
        return Critique(**response)
    
    async def _improve(
        self,
        output: ReasoningResult,
        critique: Critique,
        intent: ExtractedIntent
    ) -> ReasoningResult:
        """
        Revise the output based on critique findings.
        """
        
        improvements_list = "
".join([
            f"- Section [{imp['section']}]: {imp['required_change']}"
            for imp in critique.specific_improvements_required
        ])
        
        prompt = f"""You are a revision agent. Improve this output based on specific critique.

ORIGINAL OUTPUT:
{output.markdown_response}

CRITIQUE SCORES:
Completeness: {critique.scores.get("completeness")}/10
Specificity: {critique.scores.get("specificity")}/10
Honesty: {critique.scores.get("honesty")}/10
Relevance: {critique.scores.get("relevance")}/10
Consistency: {critique.scores.get("consistency")}/10

REQUIRED IMPROVEMENTS:
{improvements_list}

MISSING ELEMENTS TO ADD:
{chr(10).join(critique.missing_elements)}

VAGUE SECTIONS TO MAKE SPECIFIC:
{chr(10).join(critique.vague_sections)}

FALSE POSITIVITY TO CORRECT:
{chr(10).join(critique.false_positivity_examples)}

USER CONTEXT: {intent.core_goal}

Produce an improved version that:
1. Addresses EVERY specific improvement required
2. Adds all missing elements
3. Makes vague advice specific (include numbers, timelines, names)
4. Corrects any false positivity with honest assessments
5. Maintains all genuinely good aspects

Return the complete improved response in the same JSON structure as the original."""
        
        response = await self.gemini.call("output_improvement", prompt)
        
        # Rebuild ReasoningResult from improved response
        return self._rebuild_reasoning_result(response, output)
    
    def _score_output(self, critique: Critique) -> float:
        """Convert critique scores to 0.0-1.0 quality score"""
        scores = critique.scores
        weights = {
            "completeness": 0.20,
            "specificity": 0.30,
            "honesty": 0.25,
            "relevance": 0.15,
            "consistency": 0.10
        }
        
        weighted_sum = sum(
            scores.get(dim, 5) * weight
            for dim, weight in weights.items()
        )
        
        return weighted_sum / 10.0  # Convert from 0-10 to 0.0-1.0


@dataclass
class CriticIteration:
    iteration: int
    output_before: ReasoningResult
    critique: Critique
    quality_score: float

@dataclass
class CriticLoopResult:
    final_output: ReasoningResult
    iterations: list[CriticIteration]
    improvement_score: float   # Delta from first to last score
    iterations_completed: int
```

---

## 3. CROSS-REFERENCES

- Critic loop input from → `reasoning/multi_layer_reasoning_pipeline` (Stage 6)
- Critic scores feed → `analysis/confidence_scoring`
- Iteration history stored → `memory/memory_system`
- Prompt patterns → `integration/gemini_api`

