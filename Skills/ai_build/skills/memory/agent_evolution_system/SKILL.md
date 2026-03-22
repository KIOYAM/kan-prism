# SKILL: Agent Evolution System
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `memory/agent_evolution_system`
**Version:** 1.0.0
**Scope:** Production-Grade Prompt Evolution & Agent Self-Improvement Engine

---

## CROSS-REFERENCES (Read These Skills First)
- `memory/memory_system/SKILL.md` — Evolution reads reflective + episodic memory
- `memory/meta_learning_system/SKILL.md` — Meta-learning triggers evolution cycles
- `core/ledger_system/SKILL.md` — All evolution actions are ledger-recorded
- `core/meta_controller/SKILL.md` — Meta Controller decides when to trigger evolution
- `reasoning/self_critic_loop/SKILL.md` — Critic loop failures trigger evolution
- `integration/gemini_api/SKILL.md` — Gemini is used to generate improved prompts

---

## PURPOSE

Agents that never change are agents that never improve. The Agent Evolution System is the mechanism by which AMADIS's agents become progressively more accurate, more honest, and more capable through automated prompt refinement driven by real performance data.

This is **not** random prompt mutation. It is **evidence-based prompt surgery** — every change is traceable to a specific failure pattern, with before/after versions stored, and effectiveness measured over subsequent runs.

**Core principle:** An agent's prompt is a living document. It has a version history. It can be improved, rolled back, and compared. Dead prompts (consistently low performers) are deprecated. High-performing prompts are promoted as templates.

---

## EVOLUTION TRIGGERS

Evolution is triggered when any of the following thresholds are breached:

| Trigger | Threshold | Source |
|---------|-----------|--------|
| Low confidence output | Agent confidence < 0.45 in 3+ consecutive runs | episodic_memory |
| Repeated failure pattern | Same failure_type for same agent ≥ 3 times | reflective_memory |
| User rejection | User rates output 1–2 stars, agent implicated in synthesis | episodic_memory |
| Self-Critic flags agent | Self-critic loop marks agent output as logically flawed | self_critic_loop |
| Knowledge gap unresolved | Agent claims knowledge it repeatedly cannot provide | reflective_memory |
| Cross-debate loss | Agent loses debate in 5+ consecutive debates | cross_agent_debate |

---

## EVOLUTION PIPELINE

```
Trigger Detected
      ↓
Performance Forensics (read all relevant memory)
      ↓
Failure Pattern Classification
      ↓
Prompt Surgery (Gemini generates improved version)
      ↓
Shadow Testing (run old + new in parallel)
      ↓
Statistical Comparison
      ↓
Promote or Rollback
      ↓
Ledger Entry
```

---

## CORE CLASSES

```python
# amadis/evolution/agent_evolution.py

import asyncio
import json
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

class EvolutionStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    PROMOTED = "promoted"
    ROLLED_BACK = "rolled_back"
    DEPRECATED = "deprecated"


@dataclass
class PromptVersion:
    agent_id: str
    version: int
    prompt_text: str
    system_role: str
    change_reason: str
    avg_confidence: float
    run_count: int
    created_at: str
    status: str


class AgentEvolutionSystem:
    """
    Manages the full lifecycle of agent prompt evolution.
    Reads failure data, generates improvements, tests them,
    and promotes or rolls back based on measured performance.
    """

    def __init__(self, memory_manager, gemini_client, ledger, db_pool):
        self.memory = memory_manager
        self.gemini = gemini_client
        self.ledger = ledger
        self.pool = db_pool

    # ─────────────────────────────────────────────
    # STEP 1: PERFORMANCE FORENSICS
    # ─────────────────────────────────────────────

    async def analyze_agent_performance(self, agent_id: str) -> Dict:
        """
        Deep analysis of an agent's historical performance.
        Returns a forensics report used to guide prompt improvement.
        """
        async with self.pool.acquire() as conn:
            # Get average confidence over last 20 runs
            avg_conf = await conn.fetchval(
                """
                SELECT AVG((agent_outputs->$1->>'confidence')::float)
                FROM episodic_memory
                WHERE agent_outputs ? $1
                ORDER BY created_at DESC LIMIT 20
                """,
                agent_id
            )

            # Get failure patterns
            failures = await conn.fetch(
                """
                SELECT failure_type, failure_description, root_cause_analysis,
                       recurrence_count, severity
                FROM reflective_memory
                WHERE agent_responsible = $1 AND prevented_in_future = FALSE
                ORDER BY recurrence_count DESC
                """,
                agent_id
            )

            # Get domains where agent underperforms
            domain_perf = await conn.fetch(
                """
                SELECT input_category,
                       AVG((agent_outputs->$1->>'confidence')::float) as avg_conf,
                       COUNT(*) as runs
                FROM episodic_memory
                WHERE agent_outputs ? $1
                GROUP BY input_category
                ORDER BY avg_conf ASC
                LIMIT 5
                """,
                agent_id
            )

            # Get current prompt version
            current_prompt = await conn.fetchrow(
                """
                SELECT version, prompt_text, system_role, avg_confidence, run_count
                FROM prompt_versions
                WHERE agent_id = $1 AND status = 'active'
                ORDER BY version DESC LIMIT 1
                """,
                agent_id
            )

        return {
            "agent_id": agent_id,
            "avg_confidence_last_20": float(avg_conf or 0),
            "failure_patterns": [dict(f) for f in failures],
            "weak_domains": [dict(d) for d in domain_perf],
            "current_prompt_version": dict(current_prompt) if current_prompt else None,
            "analyzed_at": datetime.now(timezone.utc).isoformat()
        }

    # ─────────────────────────────────────────────
    # STEP 2: FAILURE CLASSIFICATION
    # ─────────────────────────────────────────────

    def classify_failures(self, forensics: Dict) -> List[str]:
        """
        Classify what types of improvements are needed.
        Returns a list of improvement directives.
        """
        directives = []
        failures = forensics["failure_patterns"]
        failure_types = [f["failure_type"] for f in failures]

        if "wrong_recommendation" in failure_types:
            directives.append("INCREASE_SPECIFICITY: Agent must ask for more context before recommending")

        if "overconfident" in failure_types:
            directives.append("CALIBRATE_CONFIDENCE: Agent must hedge claims when data is incomplete")

        if "knowledge_gap" in failure_types:
            directives.append("ADD_UNCERTAINTY_SIGNAL: Agent must explicitly state when knowledge is insufficient")

        if "hallucination" in failure_types:
            directives.append("GROUND_TO_FACTS: Agent must only state verifiable conclusions")

        if "missing_risk" in failure_types:
            directives.append("ENHANCE_RISK_AWARENESS: Agent must proactively surface risks even when not asked")

        if forensics["avg_confidence_last_20"] < 0.5:
            directives.append("DEPTH_ENHANCEMENT: Agent reasoning is too shallow; increase analytical depth")

        return directives

    # ─────────────────────────────────────────────
    # STEP 3: PROMPT SURGERY VIA GEMINI
    # ─────────────────────────────────────────────

    async def generate_improved_prompt(
        self,
        agent_id: str,
        current_prompt: str,
        system_role: str,
        directives: List[str],
        failure_examples: List[Dict]
    ) -> Dict:
        """
        Uses Gemini to generate an improved version of the agent prompt
        based on forensics data and improvement directives.
        """
        failure_summary = "\n".join([
            f"- [{f['failure_type']}] {f['failure_description']} (occurred {f['recurrence_count']} times)"
            for f in failure_examples[:5]
        ])

        directive_text = "\n".join([f"- {d}" for d in directives])

        evolution_prompt = f"""
You are an expert AI prompt engineer specializing in multi-agent system optimization.

You are improving the prompt for agent: {agent_id}

CURRENT SYSTEM ROLE:
{system_role}

CURRENT PROMPT:
{current_prompt}

OBSERVED FAILURE PATTERNS:
{failure_summary}

REQUIRED IMPROVEMENTS:
{directive_text}

TASK:
Generate an improved version of this agent's prompt that:
1. Fixes all identified failure patterns
2. Implements all required improvements
3. Maintains the core purpose and role of the agent
4. Uses structured reasoning stages
5. Forces the agent to be more honest about uncertainty
6. Explicitly prohibits the failure behaviors observed

Return JSON only:
{{
  "improved_system_role": "...",
  "improved_prompt": "...",
  "change_summary": "...",
  "expected_improvements": ["...", "..."],
  "risk_of_regression": "low|medium|high"
}}
"""
        response = await self.gemini.generate(evolution_prompt)
        return json.loads(response)

    # ─────────────────────────────────────────────
    # STEP 4: SHADOW TESTING
    # ─────────────────────────────────────────────

    async def shadow_test(
        self,
        agent_id: str,
        old_prompt: str,
        new_prompt: str,
        test_inputs: List[str]
    ) -> Dict:
        """
        Run both old and new prompts in parallel on test cases.
        Compare confidence, completeness, and risk detection.
        """
        async def run_single(prompt: str, test_input: str) -> Dict:
            full_prompt = f"{prompt}\n\nUSER INPUT: {test_input}\n\nRespond with JSON: {{\"output\": \"...\", \"confidence\": 0.0-1.0, \"risks_identified\": [\"...\"], \"reasoning_depth\": 1-5}}"
            result = await self.gemini.generate(full_prompt)
            try:
                return json.loads(result)
            except:
                return {"output": result, "confidence": 0.3, "risks_identified": [], "reasoning_depth": 1}

        old_tasks = [run_single(old_prompt, inp) for inp in test_inputs]
        new_tasks = [run_single(new_prompt, inp) for inp in test_inputs]

        old_results, new_results = await asyncio.gather(
            asyncio.gather(*old_tasks),
            asyncio.gather(*new_tasks)
        )

        old_avg_conf = sum(r.get("confidence", 0) for r in old_results) / len(old_results)
        new_avg_conf = sum(r.get("confidence", 0) for r in new_results) / len(new_results)
        old_avg_depth = sum(r.get("reasoning_depth", 1) for r in old_results) / len(old_results)
        new_avg_depth = sum(r.get("reasoning_depth", 1) for r in new_results) / len(new_results)
        old_risk_count = sum(len(r.get("risks_identified", [])) for r in old_results)
        new_risk_count = sum(len(r.get("risks_identified", [])) for r in new_results)

        return {
            "old_avg_confidence": round(old_avg_conf, 3),
            "new_avg_confidence": round(new_avg_conf, 3),
            "old_avg_reasoning_depth": round(old_avg_depth, 2),
            "new_avg_reasoning_depth": round(new_avg_depth, 2),
            "old_total_risks_found": old_risk_count,
            "new_total_risks_found": new_risk_count,
            "improvement_in_confidence": round(new_avg_conf - old_avg_conf, 3),
            "improvement_in_depth": round(new_avg_depth - old_avg_depth, 2),
            "improvement_in_risk_detection": new_risk_count - old_risk_count,
            "should_promote": new_avg_conf > old_avg_conf and new_avg_depth >= old_avg_depth
        }

    # ─────────────────────────────────────────────
    # STEP 5: PROMOTE OR ROLLBACK
    # ─────────────────────────────────────────────

    async def promote_prompt(
        self,
        agent_id: str,
        new_prompt: str,
        new_system_role: str,
        change_reason: str,
        shadow_test_results: Dict
    ) -> str:
        """Promote a new prompt version as active."""
        async with self.pool.acquire() as conn:
            # Deactivate current version
            await conn.execute(
                "UPDATE prompt_versions SET status = 'retired' WHERE agent_id = $1 AND status = 'active'",
                agent_id
            )
            # Get next version number
            current_max = await conn.fetchval(
                "SELECT COALESCE(MAX(version), 0) FROM prompt_versions WHERE agent_id = $1",
                agent_id
            )
            new_version = current_max + 1

            # Insert new version
            record_id = await conn.fetchval(
                """
                INSERT INTO prompt_versions (
                    agent_id, version, prompt_text, system_role,
                    change_reason, status, avg_confidence, shadow_test_data
                ) VALUES ($1, $2, $3, $4, $5, 'active', $6, $7::jsonb)
                RETURNING id
                """,
                agent_id, new_version, new_prompt, new_system_role,
                change_reason,
                shadow_test_results["new_avg_confidence"],
                json.dumps(shadow_test_results)
            )

        await self.ledger.write({
            "event": "AGENT_PROMPT_EVOLVED",
            "agent_id": agent_id,
            "old_version": new_version - 1,
            "new_version": new_version,
            "change_reason": change_reason,
            "confidence_delta": shadow_test_results["improvement_in_confidence"]
        })

        return str(record_id)

    async def rollback_prompt(self, agent_id: str, reason: str) -> None:
        """Roll back to the previous prompt version."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE prompt_versions SET status = 'rolled_back' WHERE agent_id = $1 AND status = 'active'",
                agent_id
            )
            await conn.execute(
                """
                UPDATE prompt_versions SET status = 'active'
                WHERE agent_id = $1 AND status = 'retired'
                ORDER BY version DESC LIMIT 1
                """,
                agent_id
            )

        await self.ledger.write({
            "event": "AGENT_PROMPT_ROLLED_BACK",
            "agent_id": agent_id,
            "reason": reason
        })

    # ─────────────────────────────────────────────
    # FULL EVOLUTION CYCLE ORCHESTRATOR
    # ─────────────────────────────────────────────

    async def run_evolution_cycle(
        self,
        agent_id: str,
        test_inputs: List[str]
    ) -> Dict:
        """
        Full automated evolution cycle for a single agent.
        Called by Meta Controller or Meta-Learning System.
        """
        # Step 1: Forensics
        forensics = await self.analyze_agent_performance(agent_id)

        if forensics["avg_confidence_last_20"] > 0.75 and not forensics["failure_patterns"]:
            return {"status": "no_evolution_needed", "agent_id": agent_id}

        # Step 2: Classify failures
        directives = self.classify_failures(forensics)

        # Step 3: Generate improved prompt
        current = forensics["current_prompt_version"]
        if not current:
            return {"status": "error", "reason": "No active prompt found"}

        improved = await self.generate_improved_prompt(
            agent_id,
            current["prompt_text"],
            current["system_role"],
            directives,
            forensics["failure_patterns"]
        )

        # Step 4: Shadow test
        test_results = await self.shadow_test(
            agent_id,
            current["prompt_text"],
            improved["improved_prompt"],
            test_inputs
        )

        # Step 5: Decide
        if test_results["should_promote"]:
            record_id = await self.promote_prompt(
                agent_id,
                improved["improved_prompt"],
                improved["improved_system_role"],
                improved["change_summary"],
                test_results
            )
            return {
                "status": "evolved",
                "agent_id": agent_id,
                "record_id": record_id,
                "confidence_delta": test_results["improvement_in_confidence"],
                "directives_applied": directives
            }
        else:
            return {
                "status": "evolution_declined",
                "reason": "New prompt did not outperform old prompt in shadow tests",
                "test_results": test_results
            }
```

---

## PROMPT VERSIONS TABLE

```sql
CREATE TABLE prompt_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id VARCHAR(100) NOT NULL,
    version INTEGER NOT NULL,
    prompt_text TEXT NOT NULL,
    system_role TEXT NOT NULL,
    change_reason TEXT,
    status VARCHAR(20) DEFAULT 'active',
    -- 'active', 'retired', 'rolled_back', 'deprecated', 'shadow'
    avg_confidence FLOAT,
    run_count INTEGER DEFAULT 0,
    shadow_test_data JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(agent_id, version)
);

CREATE INDEX idx_prompt_versions_agent ON prompt_versions(agent_id, status);
```

---

## AGENT DEPRECATION LOGIC

When an agent consistently underperforms despite multiple evolution cycles, it must be deprecated:

```python
async def check_for_deprecation(self, agent_id: str) -> bool:
    """
    Deprecate an agent if it has been evolved 3+ times with no improvement.
    Returns True if deprecated.
    """
    async with self.pool.acquire() as conn:
        version_count = await conn.fetchval(
            "SELECT COUNT(*) FROM prompt_versions WHERE agent_id = $1",
            agent_id
        )
        avg_conf = await conn.fetchval(
            "SELECT AVG(avg_confidence) FROM prompt_versions WHERE agent_id = $1 AND status != 'deprecated'",
            agent_id
        )

    if version_count >= 4 and float(avg_conf or 0) < 0.4:
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE prompt_versions SET status = 'deprecated' WHERE agent_id = $1",
                agent_id
            )
        await self.ledger.write({
            "event": "AGENT_DEPRECATED",
            "agent_id": agent_id,
            "reason": "Persistent underperformance after 4 evolution cycles",
            "final_avg_confidence": float(avg_conf)
        })
        return True
    return False
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| Shadow test required | Never promote a new prompt without shadow testing |
| Ledger every change | Every promotion and rollback writes to ledger |
| Version history kept | Never delete old prompt versions — they are rollback targets |
| 3+ test inputs | Shadow test must use at least 3 diverse test inputs |
| Forensics before surgery | Never generate new prompts without reading failure data first |
| Rollback threshold | If new prompt scores < 0.05 better, rollback automatically |

---

## RELATED SKILLS

- `memory/memory_system/SKILL.md` — source of all failure and performance data
- `memory/meta_learning_system/SKILL.md` — triggers evolution cycles based on patterns
- `core/ledger_system/SKILL.md` — all evolution events must be ledger-recorded
- `integration/gemini_api/SKILL.md` — Gemini is the engine for prompt improvement
