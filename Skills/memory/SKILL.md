---
name: amadis-memory
description: >
  Combined AMADIS skill for the memory cluster. Contains all sub-skills
  under this domain in one unified reference file.
---

# AMADIS — MEMORY CLUSTER (Combined Skill)

---

<!-- ============================================================ -->
<!-- SUB-SKILL: agent_evolution_system -->
<!-- ============================================================ -->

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

---

<!-- ============================================================ -->
<!-- SUB-SKILL: memory_system -->
<!-- ============================================================ -->

# SKILL: Memory System
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `memory/memory_system`
**Version:** 1.0.0
**Scope:** Production-Grade Multi-Tier Persistent Memory Architecture

---

## CROSS-REFERENCES (Read These Skills First)
- `core/ledger_system/SKILL.md` — Every memory write must generate a ledger entry
- `core/meta_controller/SKILL.md` — Meta Controller reads/writes memory on every run
- `core/parallel_execution_engine/SKILL.md` — Agents write to memory concurrently
- `memory/meta_learning_system/SKILL.md` — Meta-learning reads memory to improve agents
- `memory/agent_evolution_system/SKILL.md` — Evolution reads failure patterns from memory
- `integration/database_schema/SKILL.md` — All tables defined there must match memory writes

---

## PURPOSE

The Memory System is the **persistent intelligence layer** of AMADIS. Without it, every run starts from zero — no improvement, no learning, no adaptation. With it, AMADIS becomes a system that gets smarter with every decision it processes.

Memory is **not a log file**. Memory is a structured, queryable, versioned knowledge store that every agent reads before acting, and writes to after acting. It is the core of the self-improvement loop.

**Three laws of AMADIS Memory:**
1. Every agent output MUST be stored with its confidence score and metadata
2. Every failure pattern MUST be stored with root cause analysis
3. Every successful plan MUST be stored with outcome tracking

---

## MEMORY ARCHITECTURE — FOUR TIERS

### TIER 1: Episodic Memory
**What it is:** Records of individual user sessions — who asked what, what agents ran, what output was produced, what the user rated it.

**Schema:**
```sql
CREATE TABLE episodic_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL,
    user_id UUID,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    user_input TEXT NOT NULL,
    input_category VARCHAR(100),         -- 'career', 'business', 'education', etc.
    intent_extracted JSONB,              -- structured intent object
    agents_activated TEXT[],             -- list of agent IDs that ran
    agent_outputs JSONB,                 -- full output map: {agent_id: output}
    cross_debate_result JSONB,           -- debate round outcomes
    self_critic_rounds INTEGER,          -- how many critique loops ran
    final_synthesis TEXT,
    confidence_score FLOAT,              -- 0.0 to 1.0
    risk_score FLOAT,
    feasibility_score FLOAT,
    user_feedback INTEGER,               -- 1-5 rating if provided
    user_feedback_text TEXT,
    execution_time_ms INTEGER,
    gemini_tokens_used INTEGER,
    knowledge_gaps_detected TEXT[],
    ledger_entry_id UUID,                -- FK to ledger
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Access pattern:** Read by Meta Controller at session start to personalize; written at session end.

---

### TIER 2: Semantic Memory
**What it is:** Domain knowledge accumulated over all runs. Patterns, facts, templates, and successful reasoning paths.

**Schema:**
```sql
CREATE TABLE semantic_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    domain VARCHAR(100) NOT NULL,       -- 'medical', 'business', 'tech', etc.
    concept_key VARCHAR(255) NOT NULL,
    concept_value JSONB NOT NULL,
    source_session_ids UUID[],          -- which sessions contributed
    confidence FLOAT NOT NULL,          -- how reliable this knowledge is
    usage_count INTEGER DEFAULT 0,
    last_validated TIMESTAMPTZ,
    version INTEGER DEFAULT 1,
    is_deprecated BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(domain, concept_key)
);

-- Index for fast domain-based retrieval
CREATE INDEX idx_semantic_domain ON semantic_memory(domain);
CREATE INDEX idx_semantic_confidence ON semantic_memory(confidence DESC);
```

**Example record:**
```json
{
  "domain": "medical_career",
  "concept_key": "neet_preparation_timeline",
  "concept_value": {
    "minimum_months": 12,
    "recommended_months": 18,
    "key_subjects": ["Biology", "Chemistry", "Physics"],
    "success_pattern": "Daily 8hr study + mock tests every 2 weeks",
    "failure_pattern": "Students who skip mock tests consistently underperform"
  },
  "confidence": 0.87
}
```

---

### TIER 3: Reflective Memory
**What it is:** Records of failures, mistakes, wrong predictions, and corrective actions taken. This is the most valuable memory tier for self-improvement.

**Schema:**
```sql
CREATE TABLE reflective_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES episodic_memory(session_id),
    failure_type VARCHAR(100) NOT NULL,
    -- Types: 'wrong_recommendation', 'missing_risk', 'overconfident',
    --        'knowledge_gap', 'agent_conflict_unresolved', 'hallucination'
    agent_responsible VARCHAR(100),
    failure_description TEXT NOT NULL,
    root_cause_analysis TEXT NOT NULL,
    correction_applied TEXT,
    prompt_version_before VARCHAR(50),
    prompt_version_after VARCHAR(50),
    prevented_in_future BOOLEAN DEFAULT FALSE,
    recurrence_count INTEGER DEFAULT 0,
    severity VARCHAR(20) DEFAULT 'medium',  -- low, medium, high, critical
    domain VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**How failures are detected:**
- User gives low rating (1-2 stars) → session flagged for reflective analysis
- Self-Critic Loop finds logical flaws it cannot resolve → flagged
- Confidence score < 0.4 → auto-flagged for review
- Cross-Agent Debate produces unresolved contradiction → flagged

---

### TIER 4: Procedural Memory
**What it is:** Stores the best execution procedures, prompt templates, and agent sequences that have produced high-quality outputs.

**Schema:**
```sql
CREATE TABLE procedural_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    procedure_name VARCHAR(255) UNIQUE NOT NULL,
    domain VARCHAR(100),
    agent_sequence TEXT[] NOT NULL,          -- ordered list of agents
    prompt_templates JSONB NOT NULL,         -- versioned prompt map
    avg_confidence_score FLOAT,
    avg_execution_time_ms INTEGER,
    success_rate FLOAT,
    run_count INTEGER DEFAULT 0,
    last_run TIMESTAMPTZ,
    version INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## MEMORY MANAGER — CORE CLASS

```python
# amadis/memory/memory_manager.py

import asyncio
import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import asyncpg
from dataclasses import dataclass, asdict

@dataclass
class AgentOutputRecord:
    agent_id: str
    output: str
    confidence: float
    execution_time_ms: int
    tokens_used: int

@dataclass
class SessionMemoryPayload:
    session_id: str
    user_input: str
    input_category: str
    intent_extracted: Dict
    agents_activated: List[str]
    agent_outputs: Dict[str, AgentOutputRecord]
    cross_debate_result: Dict
    self_critic_rounds: int
    final_synthesis: str
    confidence_score: float
    risk_score: float
    feasibility_score: float
    execution_time_ms: int
    gemini_tokens_used: int
    knowledge_gaps_detected: List[str]
    ledger_entry_id: str


class MemoryManager:
    """
    Central memory manager for AMADIS.
    Handles all four memory tiers with full async support.
    Production-grade: connection pooling, retry logic, concurrent writes.
    """

    def __init__(self, db_pool: asyncpg.Pool):
        self.pool = db_pool
        self._write_queue = asyncio.Queue()
        self._write_lock = asyncio.Lock()

    # ─────────────────────────────────────────────
    # TIER 1: EPISODIC MEMORY
    # ─────────────────────────────────────────────

    async def write_episodic(self, payload: SessionMemoryPayload) -> str:
        """Write a complete session to episodic memory."""
        agent_outputs_json = {
            k: asdict(v) for k, v in payload.agent_outputs.items()
        }
        async with self.pool.acquire() as conn:
            record_id = await conn.fetchval(
                """
                INSERT INTO episodic_memory (
                    session_id, user_input, input_category, intent_extracted,
                    agents_activated, agent_outputs, cross_debate_result,
                    self_critic_rounds, final_synthesis, confidence_score,
                    risk_score, feasibility_score, execution_time_ms,
                    gemini_tokens_used, knowledge_gaps_detected, ledger_entry_id
                ) VALUES (
                    $1, $2, $3, $4::jsonb, $5, $6::jsonb, $7::jsonb,
                    $8, $9, $10, $11, $12, $13, $14, $15, $16
                ) RETURNING id
                """,
                uuid.UUID(payload.session_id),
                payload.user_input,
                payload.input_category,
                json.dumps(payload.intent_extracted),
                payload.agents_activated,
                json.dumps(agent_outputs_json),
                json.dumps(payload.cross_debate_result),
                payload.self_critic_rounds,
                payload.final_synthesis,
                payload.confidence_score,
                payload.risk_score,
                payload.feasibility_score,
                payload.execution_time_ms,
                payload.gemini_tokens_used,
                payload.knowledge_gaps_detected,
                uuid.UUID(payload.ledger_entry_id)
            )
        return str(record_id)

    async def read_episodic_by_category(
        self,
        category: str,
        limit: int = 10,
        min_confidence: float = 0.6
    ) -> List[Dict]:
        """Read past sessions in a category for context building."""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT session_id, user_input, final_synthesis,
                       confidence_score, agents_activated, knowledge_gaps_detected
                FROM episodic_memory
                WHERE input_category = $1
                  AND confidence_score >= $2
                ORDER BY created_at DESC
                LIMIT $3
                """,
                category, min_confidence, limit
            )
        return [dict(r) for r in rows]

    # ─────────────────────────────────────────────
    # TIER 2: SEMANTIC MEMORY
    # ─────────────────────────────────────────────

    async def upsert_semantic(
        self,
        domain: str,
        concept_key: str,
        concept_value: Dict,
        source_session_id: str,
        confidence: float
    ) -> None:
        """Insert or update a semantic knowledge record."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO semantic_memory (domain, concept_key, concept_value,
                    source_session_ids, confidence)
                VALUES ($1, $2, $3::jsonb, ARRAY[$4::uuid], $5)
                ON CONFLICT (domain, concept_key) DO UPDATE SET
                    concept_value = EXCLUDED.concept_value,
                    source_session_ids = array_append(
                        semantic_memory.source_session_ids, $4::uuid),
                    confidence = (semantic_memory.confidence + EXCLUDED.confidence) / 2,
                    usage_count = semantic_memory.usage_count + 1,
                    updated_at = NOW()
                """,
                domain, concept_key, json.dumps(concept_value),
                uuid.UUID(source_session_id), confidence
            )

    async def query_semantic(
        self,
        domain: str,
        limit: int = 20,
        min_confidence: float = 0.5
    ) -> List[Dict]:
        """Retrieve semantic knowledge for a domain."""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT concept_key, concept_value, confidence, usage_count
                FROM semantic_memory
                WHERE domain = $1
                  AND confidence >= $2
                  AND is_deprecated = FALSE
                ORDER BY confidence DESC, usage_count DESC
                LIMIT $3
                """,
                domain, min_confidence, limit
            )
        return [dict(r) for r in rows]

    # ─────────────────────────────────────────────
    # TIER 3: REFLECTIVE MEMORY
    # ─────────────────────────────────────────────

    async def record_failure(
        self,
        session_id: str,
        failure_type: str,
        agent_responsible: str,
        description: str,
        root_cause: str,
        severity: str = "medium",
        domain: str = None
    ) -> None:
        """Record a failure pattern for future avoidance."""
        async with self.pool.acquire() as conn:
            # Check if similar failure exists — increment recurrence
            existing = await conn.fetchrow(
                """
                SELECT id, recurrence_count FROM reflective_memory
                WHERE failure_type = $1 AND agent_responsible = $2
                  AND root_cause_analysis = $3
                LIMIT 1
                """,
                failure_type, agent_responsible, root_cause
            )
            if existing:
                await conn.execute(
                    "UPDATE reflective_memory SET recurrence_count = recurrence_count + 1 WHERE id = $1",
                    existing['id']
                )
            else:
                await conn.execute(
                    """
                    INSERT INTO reflective_memory (
                        session_id, failure_type, agent_responsible,
                        failure_description, root_cause_analysis, severity, domain
                    ) VALUES ($1::uuid, $2, $3, $4, $5, $6, $7)
                    """,
                    uuid.UUID(session_id), failure_type, agent_responsible,
                    description, root_cause, severity, domain
                )

    async def get_failure_patterns(
        self,
        domain: str = None,
        agent_id: str = None,
        limit: int = 20
    ) -> List[Dict]:
        """Retrieve recurring failure patterns to inform agent evolution."""
        query = """
            SELECT failure_type, agent_responsible, failure_description,
                   root_cause_analysis, recurrence_count, severity, correction_applied
            FROM reflective_memory
            WHERE prevented_in_future = FALSE
        """
        params = []
        if domain:
            query += f" AND domain = ${len(params)+1}"
            params.append(domain)
        if agent_id:
            query += f" AND agent_responsible = ${len(params)+1}"
            params.append(agent_id)
        query += f" ORDER BY recurrence_count DESC, severity DESC LIMIT ${len(params)+1}"
        params.append(limit)

        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, *params)
        return [dict(r) for r in rows]

    # ─────────────────────────────────────────────
    # TIER 4: PROCEDURAL MEMORY
    # ─────────────────────────────────────────────

    async def store_procedure(
        self,
        name: str,
        domain: str,
        agent_sequence: List[str],
        prompt_templates: Dict,
        confidence: float,
        execution_time_ms: int
    ) -> None:
        """Store a successful execution procedure."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO procedural_memory (
                    procedure_name, domain, agent_sequence, prompt_templates,
                    avg_confidence_score, avg_execution_time_ms, success_rate, run_count
                ) VALUES ($1, $2, $3, $4::jsonb, $5, $6, $7, 1)
                ON CONFLICT (procedure_name) DO UPDATE SET
                    avg_confidence_score = (
                        procedural_memory.avg_confidence_score + EXCLUDED.avg_confidence_score) / 2,
                    avg_execution_time_ms = (
                        procedural_memory.avg_execution_time_ms + EXCLUDED.avg_execution_time_ms) / 2,
                    run_count = procedural_memory.run_count + 1,
                    last_run = NOW()
                """,
                name, domain, agent_sequence,
                json.dumps(prompt_templates),
                confidence, execution_time_ms, 1.0
            )

    async def get_best_procedure(self, domain: str) -> Optional[Dict]:
        """Get the highest performing procedure for a domain."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT procedure_name, agent_sequence, prompt_templates,
                       avg_confidence_score, success_rate
                FROM procedural_memory
                WHERE domain = $1 AND is_active = TRUE
                ORDER BY avg_confidence_score DESC, success_rate DESC
                LIMIT 1
                """,
                domain
            )
        return dict(row) if row else None

    # ─────────────────────────────────────────────
    # CROSS-TIER INTELLIGENCE QUERY
    # ─────────────────────────────────────────────

    async def build_context_package(
        self,
        domain: str,
        session_id: str
    ) -> Dict:
        """
        Build a full context package by querying all memory tiers.
        This is what Meta Controller calls before every run.
        Returns a structured context object for all agents.
        """
        results = await asyncio.gather(
            self.read_episodic_by_category(domain, limit=5),
            self.query_semantic(domain, limit=15),
            self.get_failure_patterns(domain=domain, limit=10),
            self.get_best_procedure(domain)
        )

        episodic, semantic, failures, procedure = results

        return {
            "domain": domain,
            "session_id": session_id,
            "past_sessions": episodic,
            "domain_knowledge": semantic,
            "known_failure_patterns": failures,
            "recommended_procedure": procedure,
            "context_built_at": datetime.now(timezone.utc).isoformat()
        }
```

---

## MEMORY WRITE STRATEGY FOR PARALLEL AGENTS

When 15–40 agents run in parallel, all trying to write to memory simultaneously, naive writes will cause:
- Race conditions
- Duplicate records
- Lock contention

**Solution: Batch Write with Queue**

```python
# amadis/memory/write_queue.py

import asyncio
from typing import Dict, List
from collections import defaultdict

class MemoryWriteQueue:
    """
    Collects all agent outputs during a parallel execution run.
    Writes them in a single batch transaction after all agents complete.
    Prevents lock contention from 40 simultaneous DB writes.
    """

    def __init__(self, memory_manager):
        self.memory = memory_manager
        self._pending_semantic: List[Dict] = []
        self._pending_failures: List[Dict] = []

    def queue_semantic(self, domain, key, value, session_id, confidence):
        self._pending_semantic.append({
            "domain": domain, "key": key, "value": value,
            "session_id": session_id, "confidence": confidence
        })

    def queue_failure(self, session_id, failure_type, agent_id, desc, cause, severity, domain):
        self._pending_failures.append({
            "session_id": session_id, "failure_type": failure_type,
            "agent_id": agent_id, "desc": desc, "cause": cause,
            "severity": severity, "domain": domain
        })

    async def flush(self):
        """Write all queued records in parallel batches."""
        tasks = []

        for s in self._pending_semantic:
            tasks.append(
                self.memory.upsert_semantic(
                    s["domain"], s["key"], s["value"],
                    s["session_id"], s["confidence"]
                )
            )

        for f in self._pending_failures:
            tasks.append(
                self.memory.record_failure(
                    f["session_id"], f["failure_type"], f["agent_id"],
                    f["desc"], f["cause"], f["severity"], f["domain"]
                )
            )

        if tasks:
            await asyncio.gather(*tasks)

        self._pending_semantic.clear()
        self._pending_failures.clear()
```

---

## MEMORY INITIALIZATION (Startup)

```python
# amadis/memory/init_memory.py

import asyncpg
from amadis.memory.memory_manager import MemoryManager

async def initialize_memory_system(database_url: str) -> MemoryManager:
    """
    Called once at application startup.
    Creates DB pool with production-grade settings.
    """
    pool = await asyncpg.create_pool(
        database_url,
        min_size=5,
        max_size=20,
        command_timeout=30,
        max_inactive_connection_lifetime=300
    )

    # Verify tables exist
    async with pool.acquire() as conn:
        await conn.execute("SELECT 1 FROM episodic_memory LIMIT 1")

    return MemoryManager(pool)
```

---

## MEMORY HEALTH CHECKS

```python
# amadis/memory/health.py

async def memory_health_check(memory: MemoryManager) -> Dict:
    """Returns memory system health metrics."""
    async with memory.pool.acquire() as conn:
        episodic_count = await conn.fetchval("SELECT COUNT(*) FROM episodic_memory")
        semantic_count = await conn.fetchval("SELECT COUNT(*) FROM semantic_memory")
        failure_count = await conn.fetchval("SELECT COUNT(*) FROM reflective_memory WHERE prevented_in_future = FALSE")
        avg_confidence = await conn.fetchval("SELECT AVG(confidence_score) FROM episodic_memory WHERE created_at > NOW() - INTERVAL '7 days'")

    return {
        "status": "healthy",
        "episodic_records": episodic_count,
        "semantic_records": semantic_count,
        "unresolved_failures": failure_count,
        "avg_confidence_7d": round(float(avg_confidence or 0), 3),
        "pool_size": memory.pool.get_size(),
        "pool_free": memory.pool.get_idle_size()
    }
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| PostgreSQL only | SQLite is forbidden — concurrent writes require PostgreSQL |
| Write after every run | No run exits without writing to episodic memory |
| Failure threshold | Confidence < 0.4 → auto-writes to reflective memory |
| No memory reads in hot path | Pre-fetch context before agent activation; never mid-run |
| Batch writes | All parallel agent writes go through MemoryWriteQueue |
| Session isolation | Each session gets its own UUID; no cross-session mutation |

---

## RELATED SKILLS

- `memory/agent_evolution_system/SKILL.md` — reads reflective memory to improve agents
- `memory/meta_learning_system/SKILL.md` — reads all tiers to learn system-level patterns
- `core/ledger_system/SKILL.md` — ledger entries link to episodic memory records
- `integration/database_schema/SKILL.md` — full SQL DDL for all memory tables

---

<!-- ============================================================ -->
<!-- SUB-SKILL: meta_learning_system -->
<!-- ============================================================ -->

# SKILL: Meta-Learning System
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `memory/meta_learning_system`
**Version:** 1.0.0
**Scope:** System-Level Intelligence: Learning Which Agents, Flows, and Strategies Win

---

## CROSS-REFERENCES (Read These Skills First)
- `memory/memory_system/SKILL.md` — Meta-learning reads all four memory tiers
- `memory/agent_evolution_system/SKILL.md` — Meta-learning triggers evolution cycles
- `core/meta_controller/SKILL.md` — Meta-learning informs Meta Controller's decisions
- `core/parallel_execution_engine/SKILL.md` — Learning which agent sets produce best results
- `reasoning/cross_agent_debate/SKILL.md` — Learning which debate configurations are most productive
- `core/ledger_system/SKILL.md` — Every meta-learning decision is ledger-recorded

---

## PURPOSE

Individual agents improving via evolution is micro-level improvement. Meta-learning is **macro-level improvement** — it learns which combinations of agents, debate configurations, reasoning depths, and execution flows produce the highest quality decisions across the entire system.

Where agent evolution says "this agent's prompt is wrong," meta-learning says "this entire agent cluster is wrong for this type of problem."

**Three core questions meta-learning answers:**
1. Which agents are truly useful (vs. theoretically useful but empirically useless)?
2. Which execution flows produce the best outcomes for each domain?
3. What system-level adjustments should be made based on aggregate performance data?

---

## WHAT META-LEARNING TRACKS

### Agent-Level Metrics
```python
@dataclass
class AgentMetrics:
    agent_id: str
    domain: str
    total_runs: int
    avg_confidence_contributed: float    # How much this agent's output lifted final score
    debate_win_rate: float               # % of debates where this agent's position was adopted
    self_critic_survival_rate: float     # % of outputs that survived self-critic without major revision
    knowledge_gap_rate: float            # % of runs where agent reported knowledge gap
    avg_token_cost: int                  # Average Gemini tokens consumed
    avg_execution_time_ms: int
    user_feedback_correlation: float     # Does user rating correlate with this agent running?
```

### Flow-Level Metrics
```python
@dataclass
class FlowMetrics:
    flow_id: str                         # Hash of agent sequence used
    domain: str
    agent_sequence: List[str]
    avg_final_confidence: float
    avg_debate_rounds_needed: int
    avg_critic_loops_needed: int
    avg_execution_time_ms: int
    user_satisfaction_rate: float
    failure_rate: float
    run_count: int
```

---

## CORE CLASS

```python
# amadis/meta_learning/meta_learning_system.py

import asyncio
import json
import hashlib
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict

class MetaLearningSystem:
    """
    Operates on aggregate data from all memory tiers.
    Produces system-level intelligence: which agents work,
    which flows win, and what the system should change next.
    """

    def __init__(self, memory_manager, evolution_system, meta_controller, ledger, pool):
        self.memory = memory_manager
        self.evolution = evolution_system
        self.meta_controller = meta_controller
        self.ledger = ledger
        self.pool = pool

    # ─────────────────────────────────────────────
    # AGENT UTILITY SCORING
    # ─────────────────────────────────────────────

    async def score_agent_utility(
        self,
        agent_id: str,
        domain: str,
        lookback_days: int = 30
    ) -> Dict:
        """
        Compute a composite utility score for an agent in a domain.
        This is the core signal for whether an agent is worth activating.
        """
        async with self.pool.acquire() as conn:
            cutoff = datetime.now(timezone.utc) - timedelta(days=lookback_days)

            # Confidence contribution
            conf_data = await conn.fetchrow(
                """
                SELECT
                    AVG((agent_outputs->$1->>'confidence')::float) as avg_conf,
                    COUNT(*) as run_count
                FROM episodic_memory
                WHERE agent_outputs ? $1
                  AND input_category = $2
                  AND created_at > $3
                """,
                agent_id, domain, cutoff
            )

            # Failure contribution
            failure_count = await conn.fetchval(
                """
                SELECT COUNT(*) FROM reflective_memory
                WHERE agent_responsible = $1
                  AND domain = $2
                  AND created_at > $3
                """,
                agent_id, domain, cutoff
            )

            # Token efficiency
            token_data = await conn.fetchrow(
                """
                SELECT AVG((agent_outputs->$1->>'tokens_used')::int) as avg_tokens
                FROM episodic_memory
                WHERE agent_outputs ? $1 AND input_category = $2 AND created_at > $3
                """,
                agent_id, domain, cutoff
            )

        run_count = int(conf_data['run_count'] or 0)
        if run_count < 3:
            return {"agent_id": agent_id, "utility_score": 0.5, "confidence": "low", "runs": run_count}

        avg_conf = float(conf_data['avg_conf'] or 0.5)
        failure_rate = int(failure_count) / max(run_count, 1)
        avg_tokens = float(token_data['avg_tokens'] or 500)

        # Composite utility score:
        # High confidence + low failures + low token cost = high utility
        token_efficiency = max(0, 1.0 - (avg_tokens / 2000))  # normalize against 2k token max
        utility = (avg_conf * 0.5) + ((1 - failure_rate) * 0.35) + (token_efficiency * 0.15)

        return {
            "agent_id": agent_id,
            "domain": domain,
            "utility_score": round(utility, 4),
            "avg_confidence": round(avg_conf, 3),
            "failure_rate": round(failure_rate, 3),
            "token_efficiency": round(token_efficiency, 3),
            "run_count": run_count,
            "confidence_in_score": "high" if run_count > 20 else "medium" if run_count > 5 else "low"
        }

    # ─────────────────────────────────────────────
    # FLOW OPTIMIZATION
    # ─────────────────────────────────────────────

    async def find_best_flow(self, domain: str) -> Optional[Dict]:
        """
        Identify the agent execution sequence that has historically
        produced the highest quality output for a domain.
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT
                    agents_activated,
                    AVG(confidence_score) as avg_conf,
                    AVG(execution_time_ms) as avg_time,
                    AVG(CASE WHEN user_feedback IS NOT NULL THEN user_feedback ELSE 3 END) as avg_feedback,
                    COUNT(*) as run_count
                FROM episodic_memory
                WHERE input_category = $1
                  AND confidence_score > 0.5
                GROUP BY agents_activated
                HAVING COUNT(*) >= 3
                ORDER BY avg_conf DESC, avg_feedback DESC
                LIMIT 10
                """,
                domain
            )

        if not rows:
            return None

        best = dict(rows[0])
        return {
            "domain": domain,
            "recommended_agent_sequence": best["agents_activated"],
            "avg_confidence": round(float(best["avg_conf"]), 3),
            "avg_execution_time_ms": int(best["avg_time"]),
            "avg_user_feedback": round(float(best["avg_feedback"]), 2),
            "run_count": best["run_count"]
        }

    # ─────────────────────────────────────────────
    # SYSTEM-LEVEL PATTERN DETECTION
    # ─────────────────────────────────────────────

    async def detect_system_patterns(self) -> Dict:
        """
        High-level analysis of system-wide trends.
        Returns actionable intelligence for Meta Controller.
        """
        async with self.pool.acquire() as conn:
            # Overall confidence trend (last 7 days vs prior 7 days)
            now = datetime.now(timezone.utc)
            week_ago = now - timedelta(days=7)
            two_weeks_ago = now - timedelta(days=14)

            recent_conf = await conn.fetchval(
                "SELECT AVG(confidence_score) FROM episodic_memory WHERE created_at > $1",
                week_ago
            )
            prior_conf = await conn.fetchval(
                "SELECT AVG(confidence_score) FROM episodic_memory WHERE created_at BETWEEN $1 AND $2",
                two_weeks_ago, week_ago
            )

            # Most active domains
            top_domains = await conn.fetch(
                """
                SELECT input_category, COUNT(*) as count, AVG(confidence_score) as avg_conf
                FROM episodic_memory
                WHERE created_at > $1
                GROUP BY input_category
                ORDER BY count DESC LIMIT 5
                """,
                week_ago
            )

            # Agents with deteriorating performance
            struggling_agents = await conn.fetch(
                """
                SELECT agent_responsible, COUNT(*) as failure_count, MAX(severity) as max_severity
                FROM reflective_memory
                WHERE created_at > $1 AND prevented_in_future = FALSE
                GROUP BY agent_responsible
                HAVING COUNT(*) >= 2
                ORDER BY failure_count DESC LIMIT 10
                """,
                week_ago
            )

            # Knowledge gap patterns
            gap_patterns = await conn.fetch(
                """
                SELECT unnest(knowledge_gaps_detected) as gap, COUNT(*) as frequency
                FROM episodic_memory
                WHERE created_at > $1 AND array_length(knowledge_gaps_detected, 1) > 0
                GROUP BY gap
                ORDER BY frequency DESC LIMIT 10
                """,
                week_ago
            )

        recent = float(recent_conf or 0)
        prior = float(prior_conf or 0)
        confidence_trend = "improving" if recent > prior + 0.02 else \
                          "declining" if recent < prior - 0.02 else "stable"

        return {
            "confidence_trend": confidence_trend,
            "recent_avg_confidence": round(recent, 3),
            "prior_avg_confidence": round(prior, 3),
            "top_active_domains": [dict(d) for d in top_domains],
            "agents_needing_evolution": [dict(a) for a in struggling_agents],
            "recurring_knowledge_gaps": [dict(g) for g in gap_patterns],
            "analysis_timestamp": now.isoformat()
        }

    # ─────────────────────────────────────────────
    # META-LEARNING CYCLE (FULL RUN)
    # ─────────────────────────────────────────────

    async def run_meta_learning_cycle(self) -> Dict:
        """
        Full meta-learning cycle. Should run periodically (e.g., every 50 sessions
        or every 24 hours, whichever comes first).

        Steps:
        1. Detect system patterns
        2. Score all agent utilities
        3. Trigger evolution for underperformers
        4. Update Meta Controller's agent selection weights
        5. Update procedural memory with best flows
        6. Write ledger entry
        """
        cycle_id = f"meta_cycle_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
        results = {"cycle_id": cycle_id, "actions_taken": []}

        # Step 1: System patterns
        patterns = await self.detect_system_patterns()
        results["system_patterns"] = patterns

        # Step 2: Score all known agents
        async with self.pool.acquire() as conn:
            known_agents = await conn.fetch(
                "SELECT DISTINCT agent_id, domain FROM agent_registry WHERE is_active = TRUE"
            )

        agent_scores = await asyncio.gather(*[
            self.score_agent_utility(row['agent_id'], row['domain'])
            for row in known_agents
        ])

        # Step 3: Trigger evolution for underperformers
        evolution_targets = [
            a for a in agent_scores
            if a['utility_score'] < 0.45 and a.get('run_count', 0) >= 5
        ]

        evolution_results = []
        for target in evolution_targets[:5]:  # Max 5 evolutions per cycle
            # Get representative test inputs for this domain
            test_inputs = await self._get_test_inputs_for_domain(target.get('domain', 'general'))
            result = await self.evolution.run_evolution_cycle(target['agent_id'], test_inputs)
            evolution_results.append(result)
            results["actions_taken"].append(f"EVOLVED: {target['agent_id']}")

        results["evolutions_triggered"] = len(evolution_results)
        results["evolution_results"] = evolution_results

        # Step 4: Update selection weights in Meta Controller
        weight_updates = {
            a['agent_id']: a['utility_score']
            for a in agent_scores
            if a.get('run_count', 0) >= 3
        }
        await self.meta_controller.update_agent_weights(weight_updates)
        results["actions_taken"].append(f"UPDATED_WEIGHTS: {len(weight_updates)} agents")

        # Step 5: Update procedural memory with best flows per domain
        domains = list(set(row['domain'] for row in known_agents))
        for domain in domains:
            best_flow = await self.find_best_flow(domain)
            if best_flow:
                await self.memory.store_procedure(
                    name=f"best_flow_{domain}",
                    domain=domain,
                    agent_sequence=best_flow["recommended_agent_sequence"],
                    prompt_templates={},
                    confidence=best_flow["avg_confidence"],
                    execution_time_ms=best_flow["avg_execution_time_ms"]
                )
        results["actions_taken"].append(f"UPDATED_FLOWS: {len(domains)} domains")

        # Step 6: Ledger entry
        await self.ledger.write({
            "event": "META_LEARNING_CYCLE_COMPLETE",
            "cycle_id": cycle_id,
            "agents_scored": len(agent_scores),
            "evolutions_triggered": len(evolution_results),
            "confidence_trend": patterns["confidence_trend"],
            "actions_taken": results["actions_taken"]
        })

        return results

    # ─────────────────────────────────────────────
    # HELPER
    # ─────────────────────────────────────────────

    async def _get_test_inputs_for_domain(self, domain: str) -> List[str]:
        """Pull representative past inputs to use as evolution test cases."""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT user_input FROM episodic_memory
                WHERE input_category = $1 AND confidence_score BETWEEN 0.4 AND 0.7
                ORDER BY RANDOM() LIMIT 5
                """,
                domain
            )
        inputs = [r['user_input'] for r in rows]
        if len(inputs) < 3:
            inputs += [
                f"I need advice on {domain} strategy",
                f"What are the risks in {domain}?",
                f"Give me a detailed plan for {domain}"
            ]
        return inputs[:5]
```

---

## META-LEARNING SCHEDULE

```python
# amadis/meta_learning/scheduler.py

import asyncio
from amadis.meta_learning.meta_learning_system import MetaLearningSystem

class MetaLearningScheduler:
    """
    Manages when meta-learning cycles run.
    Triggers: every 50 sessions OR every 24 hours, whichever first.
    """

    def __init__(self, meta_learning: MetaLearningSystem, pool):
        self.meta_learning = meta_learning
        self.pool = pool
        self._session_counter = 0
        self._last_cycle = None

    async def on_session_complete(self):
        self._session_counter += 1
        should_run = self._session_counter >= 50
        if self._last_cycle:
            hours_since = (datetime.now(timezone.utc) - self._last_cycle).total_seconds() / 3600
            should_run = should_run or hours_since >= 24

        if should_run:
            self._session_counter = 0
            self._last_cycle = datetime.now(timezone.utc)
            asyncio.create_task(self.meta_learning.run_meta_learning_cycle())

    async def force_run(self):
        """Force a meta-learning cycle immediately."""
        return await self.meta_learning.run_meta_learning_cycle()
```

---

## AGENT REGISTRY TABLE

```sql
CREATE TABLE agent_registry (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id VARCHAR(100) UNIQUE NOT NULL,
    agent_name VARCHAR(255) NOT NULL,
    cluster VARCHAR(50) NOT NULL,          -- KNOWLEDGE, REASONING, RISK, ANALYSIS, etc.
    domain VARCHAR(100),
    selection_weight FLOAT DEFAULT 0.5,    -- Updated by meta-learning
    is_active BOOLEAN DEFAULT TRUE,
    total_runs INTEGER DEFAULT 0,
    avg_confidence FLOAT DEFAULT 0.5,
    last_evolved TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_registry_cluster ON agent_registry(cluster, is_active);
CREATE INDEX idx_registry_weight ON agent_registry(selection_weight DESC);
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| Minimum 3 runs before scoring | Never score an agent's utility with fewer than 3 data points |
| No live system changes mid-session | Meta-learning runs between sessions, never during |
| Evolution cap per cycle | Maximum 5 agents evolved per cycle to prevent cascading instability |
| Rollback safety | If 2+ agents evolved in same cycle all regress, halt further evolutions |
| Ledger every cycle | Every meta-learning cycle writes a complete ledger entry |

---

## RELATED SKILLS

- `memory/memory_system/SKILL.md` — source of all performance data
- `memory/agent_evolution_system/SKILL.md` — triggered by meta-learning for underperformers
- `core/meta_controller/SKILL.md` — receives weight updates from meta-learning
- `core/ledger_system/SKILL.md` — all meta-learning cycles must be ledger-recorded

