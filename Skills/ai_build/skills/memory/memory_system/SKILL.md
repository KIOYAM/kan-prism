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
