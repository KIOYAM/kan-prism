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
