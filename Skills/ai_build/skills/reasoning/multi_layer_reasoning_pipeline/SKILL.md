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
