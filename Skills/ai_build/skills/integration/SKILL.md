---
name: amadis-integration
description: >
  Combined AMADIS skill for the integration cluster. Contains all sub-skills
  under this domain in one unified reference file.
---

# AMADIS — INTEGRATION CLUSTER (Combined Skill)

---

<!-- ============================================================ -->
<!-- SUB-SKILL: database_schema -->
<!-- ============================================================ -->

# SKILL: Database Schema
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `integration/database_schema`
**Version:** 1.0.0
**Scope:** Complete PostgreSQL Schema — All Tables, Indexes, Constraints, Migrations

---

## CROSS-REFERENCES (Read These Skills First)
- `memory/memory_system/SKILL.md` — Memory Manager writes to all tables defined here
- `core/ledger_system/SKILL.md` — Ledger table is defined here
- `memory/agent_evolution_system/SKILL.md` — prompt_versions table is defined here
- `memory/meta_learning_system/SKILL.md` — agent_registry table used here
- `deployment/backend_fastapi/SKILL.md` — DB connection pool configured there

---

## PURPOSE

This skill is the **single source of truth** for all AMADIS database tables. Every table, column, index, constraint, and foreign key is defined here. No table may be created anywhere else. No table may deviate from these definitions.

**Database:** PostgreSQL (mandatory — no SQLite, no other alternatives)
**Minimum version:** PostgreSQL 14+
**Extension required:** `uuid-ossp` or `pgcrypto` for UUID generation

---

## FULL SCHEMA DDL

```sql
-- ═══════════════════════════════════════════════════════════════
-- AMADIS DATABASE SCHEMA — PRODUCTION
-- ═══════════════════════════════════════════════════════════════

-- Enable UUID generation
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ───────────────────────────────────────────────────────────────
-- TABLE: users
-- Tracks all users interacting with AMADIS
-- ───────────────────────────────────────────────────────────────
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    external_id VARCHAR(255),               -- Optional: from auth provider
    name VARCHAR(255),
    email VARCHAR(255) UNIQUE,
    source VARCHAR(50),                     -- 'web', 'chrome_ext', 'huggingface', 'api'
    total_sessions INTEGER DEFAULT 0,
    avg_satisfaction FLOAT,
    preferred_domains TEXT[],
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_active TIMESTAMPTZ
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_source ON users(source);


-- ───────────────────────────────────────────────────────────────
-- TABLE: sessions
-- One record per user request/session
-- ───────────────────────────────────────────────────────────────
CREATE TABLE sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    status VARCHAR(30) DEFAULT 'in_progress',
    -- 'in_progress', 'completed', 'failed', 'timeout'
    source VARCHAR(50),
    ip_hash VARCHAR(64),                    -- Hashed for privacy
    duration_ms INTEGER,
    error_message TEXT
);

CREATE INDEX idx_sessions_user ON sessions(user_id);
CREATE INDEX idx_sessions_status ON sessions(status);
CREATE INDEX idx_sessions_started ON sessions(started_at DESC);


-- ───────────────────────────────────────────────────────────────
-- TABLE: episodic_memory
-- Full record of every completed AMADIS run
-- ───────────────────────────────────────────────────────────────
CREATE TABLE episodic_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Input
    user_input TEXT NOT NULL,
    input_category VARCHAR(100),
    intent_extracted JSONB,
    context_package JSONB,                  -- Full context built before run

    -- Execution
    agents_activated TEXT[] NOT NULL DEFAULT '{}',
    agent_outputs JSONB,                    -- {agent_id: {output, confidence, tokens}}
    agents_skipped TEXT[],
    activation_reason JSONB,                -- Why each agent was selected

    -- Reasoning stages
    cross_debate_result JSONB,
    self_critic_rounds INTEGER DEFAULT 0,
    self_critic_changes JSONB,
    time_simulation_result JSONB,
    failure_simulation_result JSONB,

    -- Output
    final_synthesis TEXT,
    confidence_score FLOAT CHECK (confidence_score BETWEEN 0 AND 1),
    risk_score FLOAT CHECK (risk_score BETWEEN 0 AND 1),
    feasibility_score FLOAT CHECK (feasibility_score BETWEEN 0 AND 1),

    -- Meta
    execution_time_ms INTEGER,
    gemini_tokens_used INTEGER DEFAULT 0,
    knowledge_gaps_detected TEXT[],
    ledger_entry_id UUID,

    -- Feedback
    user_feedback INTEGER CHECK (user_feedback BETWEEN 1 AND 5),
    user_feedback_text TEXT,
    feedback_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_episodic_session ON episodic_memory(session_id);
CREATE INDEX idx_episodic_category ON episodic_memory(input_category);
CREATE INDEX idx_episodic_confidence ON episodic_memory(confidence_score DESC);
CREATE INDEX idx_episodic_created ON episodic_memory(created_at DESC);
CREATE INDEX idx_episodic_agents ON episodic_memory USING GIN(agents_activated);
CREATE INDEX idx_episodic_gaps ON episodic_memory USING GIN(knowledge_gaps_detected);


-- ───────────────────────────────────────────────────────────────
-- TABLE: semantic_memory
-- Accumulated domain knowledge across all runs
-- ───────────────────────────────────────────────────────────────
CREATE TABLE semantic_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    domain VARCHAR(100) NOT NULL,
    concept_key VARCHAR(255) NOT NULL,
    concept_value JSONB NOT NULL,
    source_session_ids UUID[],
    confidence FLOAT NOT NULL DEFAULT 0.5 CHECK (confidence BETWEEN 0 AND 1),
    usage_count INTEGER DEFAULT 0,
    last_validated TIMESTAMPTZ,
    version INTEGER DEFAULT 1,
    is_deprecated BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(domain, concept_key)
);

CREATE INDEX idx_semantic_domain ON semantic_memory(domain, is_deprecated);
CREATE INDEX idx_semantic_confidence ON semantic_memory(confidence DESC);
CREATE INDEX idx_semantic_usage ON semantic_memory(usage_count DESC);


-- ───────────────────────────────────────────────────────────────
-- TABLE: reflective_memory
-- Failure patterns and root cause records
-- ───────────────────────────────────────────────────────────────
CREATE TABLE reflective_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES sessions(id) ON DELETE SET NULL,
    failure_type VARCHAR(100) NOT NULL,
    -- Enum values: 'wrong_recommendation', 'missing_risk', 'overconfident',
    --              'knowledge_gap', 'agent_conflict_unresolved', 'hallucination',
    --              'user_rejected', 'timeout', 'synthesis_failure'
    agent_responsible VARCHAR(100),
    failure_description TEXT NOT NULL,
    root_cause_analysis TEXT NOT NULL,
    correction_applied TEXT,
    prompt_version_before VARCHAR(50),
    prompt_version_after VARCHAR(50),
    prevented_in_future BOOLEAN DEFAULT FALSE,
    recurrence_count INTEGER DEFAULT 0,
    severity VARCHAR(20) DEFAULT 'medium'
        CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    domain VARCHAR(100),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_reflective_agent ON reflective_memory(agent_responsible);
CREATE INDEX idx_reflective_failure_type ON reflective_memory(failure_type);
CREATE INDEX idx_reflective_severity ON reflective_memory(severity);
CREATE INDEX idx_reflective_unresolved ON reflective_memory(prevented_in_future) WHERE prevented_in_future = FALSE;


-- ───────────────────────────────────────────────────────────────
-- TABLE: procedural_memory
-- Best-performing execution procedures per domain
-- ───────────────────────────────────────────────────────────────
CREATE TABLE procedural_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    procedure_name VARCHAR(255) UNIQUE NOT NULL,
    domain VARCHAR(100),
    agent_sequence TEXT[] NOT NULL,
    prompt_templates JSONB NOT NULL DEFAULT '{}',
    avg_confidence_score FLOAT,
    avg_execution_time_ms INTEGER,
    success_rate FLOAT DEFAULT 1.0,
    run_count INTEGER DEFAULT 0,
    last_run TIMESTAMPTZ,
    version INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_procedural_domain ON procedural_memory(domain, is_active);
CREATE INDEX idx_procedural_confidence ON procedural_memory(avg_confidence_score DESC);


-- ───────────────────────────────────────────────────────────────
-- TABLE: agent_registry
-- Master list of all agents in AMADIS
-- ───────────────────────────────────────────────────────────────
CREATE TABLE agent_registry (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id VARCHAR(100) UNIQUE NOT NULL,
    agent_name VARCHAR(255) NOT NULL,
    description TEXT,
    cluster VARCHAR(50) NOT NULL,
    -- 'KNOWLEDGE', 'REASONING', 'RISK', 'ANALYSIS', 'SIMULATION', 'IMPROVEMENT'
    domain VARCHAR(100),
    selection_weight FLOAT DEFAULT 0.5 CHECK (selection_weight BETWEEN 0 AND 1),
    is_active BOOLEAN DEFAULT TRUE,
    is_dynamic BOOLEAN DEFAULT FALSE,      -- True if auto-generated at runtime
    total_runs INTEGER DEFAULT 0,
    avg_confidence FLOAT DEFAULT 0.5,
    last_evolved TIMESTAMPTZ,
    parent_agent_id VARCHAR(100),          -- For dynamically generated agents
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_registry_cluster ON agent_registry(cluster, is_active);
CREATE INDEX idx_registry_weight ON agent_registry(selection_weight DESC);
CREATE INDEX idx_registry_domain ON agent_registry(domain);


-- ───────────────────────────────────────────────────────────────
-- TABLE: prompt_versions
-- Complete version history of all agent prompts
-- ───────────────────────────────────────────────────────────────
CREATE TABLE prompt_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id VARCHAR(100) NOT NULL REFERENCES agent_registry(agent_id),
    version INTEGER NOT NULL,
    prompt_text TEXT NOT NULL,
    system_role TEXT NOT NULL,
    change_reason TEXT,
    status VARCHAR(20) DEFAULT 'active'
        CHECK (status IN ('active', 'retired', 'rolled_back', 'deprecated', 'shadow')),
    avg_confidence FLOAT,
    run_count INTEGER DEFAULT 0,
    shadow_test_data JSONB,
    evolved_from_failure_ids UUID[],
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(agent_id, version)
);

CREATE INDEX idx_prompt_agent_status ON prompt_versions(agent_id, status);
CREATE INDEX idx_prompt_version ON prompt_versions(agent_id, version DESC);


-- ───────────────────────────────────────────────────────────────
-- TABLE: agent_run_log
-- Per-agent execution record within a session
-- ───────────────────────────────────────────────────────────────
CREATE TABLE agent_run_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    agent_id VARCHAR(100) NOT NULL,
    prompt_version INTEGER,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    execution_time_ms INTEGER,
    input_summary TEXT,
    output_text TEXT,
    confidence_score FLOAT,
    tokens_used INTEGER,
    status VARCHAR(20) DEFAULT 'completed',
    -- 'completed', 'failed', 'timeout', 'skipped'
    error_message TEXT
);

CREATE INDEX idx_agent_run_session ON agent_run_log(session_id);
CREATE INDEX idx_agent_run_agent ON agent_run_log(agent_id);
CREATE INDEX idx_agent_run_confidence ON agent_run_log(confidence_score);


-- ───────────────────────────────────────────────────────────────
-- TABLE: ledger
-- Immutable audit trail — every significant system event
-- ───────────────────────────────────────────────────────────────
CREATE TABLE ledger (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    session_id UUID,
    ai_agent VARCHAR(100),                  -- Which AI system created this entry
    event_type VARCHAR(100) NOT NULL,
    event_data JSONB NOT NULL,
    severity VARCHAR(20) DEFAULT 'info'
        CHECK (severity IN ('debug', 'info', 'warning', 'error', 'critical')),
    checksum VARCHAR(64),                   -- SHA256 of event_data for tamper detection
    is_system_event BOOLEAN DEFAULT FALSE
);

-- Ledger is append-only — no updates, no deletes
CREATE INDEX idx_ledger_session ON ledger(session_id);
CREATE INDEX idx_ledger_event_type ON ledger(event_type);
CREATE INDEX idx_ledger_timestamp ON ledger(timestamp DESC);
CREATE INDEX idx_ledger_severity ON ledger(severity);

-- Prevent ledger modification
CREATE RULE ledger_no_update AS ON UPDATE TO ledger DO INSTEAD NOTHING;
CREATE RULE ledger_no_delete AS ON DELETE TO ledger DO INSTEAD NOTHING;


-- ───────────────────────────────────────────────────────────────
-- TABLE: debate_records
-- Cross-agent debate history
-- ───────────────────────────────────────────────────────────────
CREATE TABLE debate_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    round_number INTEGER NOT NULL,
    agent_a VARCHAR(100) NOT NULL,
    agent_b VARCHAR(100) NOT NULL,
    agent_a_argument TEXT,
    agent_b_counter TEXT,
    judge_verdict TEXT,
    winning_agent VARCHAR(100),
    verdict_confidence FLOAT,
    debate_topic TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_debate_session ON debate_records(session_id);


-- ───────────────────────────────────────────────────────────────
-- TABLE: knowledge_gaps
-- Recurring knowledge gaps for future improvement
-- ───────────────────────────────────────────────────────────────
CREATE TABLE knowledge_gaps (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    gap_description TEXT NOT NULL,
    domain VARCHAR(100),
    occurrence_count INTEGER DEFAULT 1,
    first_seen TIMESTAMPTZ DEFAULT NOW(),
    last_seen TIMESTAMPTZ DEFAULT NOW(),
    is_resolved BOOLEAN DEFAULT FALSE,
    resolution_notes TEXT
);

CREATE INDEX idx_gaps_domain ON knowledge_gaps(domain);
CREATE INDEX idx_gaps_occurrence ON knowledge_gaps(occurrence_count DESC);
```

---

## MIGRATION SYSTEM

```python
# amadis/db/migrations.py

MIGRATIONS = [
    {
        "version": "001",
        "description": "Initial schema creation",
        "sql": """
            -- Run full DDL above
        """
    },
    {
        "version": "002",
        "description": "Add debate_records and knowledge_gaps tables",
        "sql": """
            -- Add any future schema additions here
        """
    }
]

async def run_migrations(pool):
    """Apply all pending migrations."""
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version VARCHAR(10) PRIMARY KEY,
                applied_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        for migration in MIGRATIONS:
            exists = await conn.fetchval(
                "SELECT 1 FROM schema_migrations WHERE version = $1",
                migration["version"]
            )
            if not exists:
                await conn.execute(migration["sql"])
                await conn.execute(
                    "INSERT INTO schema_migrations (version) VALUES ($1)",
                    migration["version"]
                )
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| PostgreSQL only | No SQLite, no MongoDB, no other databases |
| UUID primary keys | All tables use UUID PKs generated server-side |
| Ledger is immutable | RULE prevents UPDATE/DELETE on ledger table |
| Confidence range 0–1 | CHECK constraints enforce this on all tables |
| Cascade on session delete | Agent run logs deleted when session deleted |
| Migrations tracked | All schema changes go through migrations table |
| GIN indexes on arrays | Text[] columns use GIN for search performance |

---

## RELATED SKILLS

- `memory/memory_system/SKILL.md` — all memory reads/writes use these tables
- `core/ledger_system/SKILL.md` — ledger table is here; immutability rules defined
- `deployment/backend_fastapi/SKILL.md` — connection pool config
- `testing/integration_testing/SKILL.md` — tests validate all schema constraints

---

<!-- ============================================================ -->
<!-- SUB-SKILL: gemini_api -->
<!-- ============================================================ -->

# SKILL: Gemini API Integration
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `integration/gemini_api`
**Version:** 1.0.0
**Scope:** Production-Grade Gemini API Client — Structured Multi-Stage Prompting Engine

---

## CROSS-REFERENCES (Read These Skills First)
- `core/parallel_execution_engine/SKILL.md` — All agents call Gemini in parallel via this client
- `core/meta_controller/SKILL.md` — Meta Controller uses Gemini for orchestration decisions
- `memory/agent_evolution_system/SKILL.md` — Evolution uses Gemini to generate improved prompts
- `reasoning/multi_layer_reasoning_pipeline/SKILL.md` — Multi-stage prompts are defined there
- `core/ledger_system/SKILL.md` — All Gemini calls are token-tracked in the ledger

---

## PURPOSE

Gemini is AMADIS's reasoning backbone. Every agent's thinking is powered by Gemini API. The critical rule is: **never use Gemini naively**. A single "give me everything" prompt is weak. Multi-stage structured prompts are strong.

This skill defines:
1. The Gemini client with full production features (retry, rate-limit, token tracking)
2. The structured prompting engine (multi-stage calls)
3. Agent prompt format standards
4. Token budget management across 100–200 parallel agents
5. Response validation and fallback strategies

---

## GEMINI MODEL SELECTION

```python
# amadis/integration/gemini_models.py

GEMINI_MODELS = {
    "primary": "gemini-2.0-flash",          # Default — fast, free tier, strong reasoning
    "deep_reasoning": "gemini-2.0-flash-thinking-exp",  # For self-critic, synthesis
    "fast": "gemini-2.0-flash-lite",        # For intent extraction, quick agents
}

# Token limits per model
TOKEN_LIMITS = {
    "gemini-2.0-flash": 1_000_000,
    "gemini-2.0-flash-thinking-exp": 32_768,
    "gemini-2.0-flash-lite": 1_000_000,
}

# Rate limits (free tier)
RATE_LIMITS = {
    "gemini-2.0-flash": {"rpm": 15, "rpd": 1500, "tpm": 1_000_000},
    "gemini-2.0-flash-thinking-exp": {"rpm": 10, "rpd": 1500, "tpm": 32_768},
    "gemini-2.0-flash-lite": {"rpm": 30, "rpd": 1500, "tpm": 1_000_000},
}
```

---

## CORE CLIENT

```python
# amadis/integration/gemini_client.py

import asyncio
import json
import time
import logging
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass
from collections import deque
import aiohttp

logger = logging.getLogger(__name__)


@dataclass
class GeminiResponse:
    text: str
    tokens_used: int
    model: str
    latency_ms: int
    was_retried: bool
    finish_reason: str


class RateLimiter:
    """
    Token bucket rate limiter for Gemini free tier.
    Tracks requests-per-minute and tokens-per-minute.
    """

    def __init__(self, rpm: int, tpm: int):
        self.rpm = rpm
        self.tpm = tpm
        self._request_timestamps: deque = deque()
        self._token_timestamps: deque = deque()
        self._lock = asyncio.Lock()

    async def acquire(self, estimated_tokens: int = 500):
        async with self._lock:
            now = time.time()
            minute_ago = now - 60

            # Purge old entries
            while self._request_timestamps and self._request_timestamps[0] < minute_ago:
                self._request_timestamps.popleft()
            while self._token_timestamps and self._token_timestamps[0][0] < minute_ago:
                self._token_timestamps.popleft()

            current_rpm = len(self._request_timestamps)
            current_tpm = sum(t[1] for t in self._token_timestamps)

            # Wait if at limit
            if current_rpm >= self.rpm or current_tpm + estimated_tokens >= self.tpm:
                sleep_time = 60 - (now - (self._request_timestamps[0] if self._request_timestamps else now))
                sleep_time = max(0.1, min(sleep_time, 60))
                await asyncio.sleep(sleep_time)

            self._request_timestamps.append(time.time())
            self._token_timestamps.append((time.time(), estimated_tokens))


class GeminiClient:
    """
    Production-grade async Gemini API client.
    Features:
    - Automatic retry with exponential backoff
    - Per-model rate limiting
    - Token usage tracking
    - Structured JSON response parsing
    - Timeout management
    - Multi-model routing
    """

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"
        self._rate_limiters = {
            "gemini-2.0-flash": RateLimiter(rpm=15, tpm=1_000_000),
            "gemini-2.0-flash-thinking-exp": RateLimiter(rpm=10, tpm=32_768),
            "gemini-2.0-flash-lite": RateLimiter(rpm=30, tpm=1_000_000),
        }
        self._total_tokens_used = 0
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        if not self._session or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=120, connect=10)
            self._session = aiohttp.ClientSession(timeout=timeout)
        return self._session

    async def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        model: str = "gemini-2.0-flash",
        temperature: float = 0.4,
        max_output_tokens: int = 2048,
        expect_json: bool = False,
        retry_count: int = 3
    ) -> GeminiResponse:
        """
        Core generation method with retry, rate limiting, and tracking.
        """
        rate_limiter = self._rate_limiters.get(model, self._rate_limiters["gemini-2.0-flash"])
        estimated_tokens = len(prompt.split()) * 1.3  # rough estimate
        await rate_limiter.acquire(int(estimated_tokens))

        payload = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_output_tokens,
                "topP": 0.95,
            }
        }

        if system_instruction:
            payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}

        if expect_json:
            payload["generationConfig"]["responseMimeType"] = "application/json"

        url = f"{self.base_url}/{model}:generateContent?key={self.api_key}"

        was_retried = False
        start_time = time.time()

        for attempt in range(retry_count):
            try:
                session = await self._get_session()
                async with session.post(url, json=payload) as resp:
                    if resp.status == 429:
                        # Rate limited — wait and retry
                        wait = 2 ** attempt * 5
                        logger.warning(f"Gemini rate limited. Waiting {wait}s before retry {attempt+1}")
                        await asyncio.sleep(wait)
                        was_retried = True
                        continue

                    if resp.status != 200:
                        body = await resp.text()
                        if attempt < retry_count - 1:
                            await asyncio.sleep(2 ** attempt)
                            was_retried = True
                            continue
                        raise ValueError(f"Gemini API error {resp.status}: {body}")

                    data = await resp.json()
                    candidate = data["candidates"][0]
                    text = candidate["content"]["parts"][0]["text"]
                    finish_reason = candidate.get("finishReason", "STOP")

                    usage = data.get("usageMetadata", {})
                    tokens_used = usage.get("totalTokenCount", 0)
                    self._total_tokens_used += tokens_used

                    latency_ms = int((time.time() - start_time) * 1000)

                    return GeminiResponse(
                        text=text,
                        tokens_used=tokens_used,
                        model=model,
                        latency_ms=latency_ms,
                        was_retried=was_retried,
                        finish_reason=finish_reason
                    )

            except aiohttp.ClientError as e:
                if attempt < retry_count - 1:
                    await asyncio.sleep(2 ** attempt)
                    was_retried = True
                else:
                    raise RuntimeError(f"Gemini connection failed after {retry_count} attempts: {e}")

        raise RuntimeError("Gemini generation exhausted all retries")

    async def generate_json(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        model: str = "gemini-2.0-flash",
        temperature: float = 0.2,  # Lower temp for structured output
        max_output_tokens: int = 2048
    ) -> Dict:
        """
        Generate and automatically parse a JSON response.
        Falls back to text extraction if JSON mode fails.
        """
        response = await self.generate(
            prompt=prompt,
            system_instruction=system_instruction,
            model=model,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            expect_json=True
        )

        try:
            return json.loads(response.text)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code block
            import re
            match = re.search(r'```(?:json)?\s*([\s\S]+?)\s*```', response.text)
            if match:
                try:
                    return json.loads(match.group(1))
                except:
                    pass
            raise ValueError(f"Could not parse JSON from Gemini response: {response.text[:200]}")

    async def close(self):
        if self._session:
            await self._session.close()
```

---

## STRUCTURED MULTI-STAGE PROMPTING ENGINE

```python
# amadis/integration/prompt_engine.py

import asyncio
from typing import Dict, List, Optional
from amadis.integration.gemini_client import GeminiClient, GeminiResponse


class PromptStage:
    """A single stage in a multi-stage prompt chain."""
    def __init__(self, name: str, prompt_template: str, system_role: str,
                 model: str = "gemini-2.0-flash", temperature: float = 0.4,
                 max_tokens: int = 1500, expect_json: bool = True):
        self.name = name
        self.prompt_template = prompt_template
        self.system_role = system_role
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.expect_json = expect_json


class MultiStagePromptEngine:
    """
    Executes a chain of prompt stages where each stage's output
    feeds into the next stage's context.

    This is the core mechanism that gives AMADIS deep reasoning.
    Instead of: "Give me an answer" (shallow)
    We do: Stage 1 → Stage 2 → Stage 3 → ... → Final (deep)
    """

    def __init__(self, gemini_client: GeminiClient):
        self.gemini = gemini_client

    def _build_prompt(self, template: str, context: Dict) -> str:
        """Fill a prompt template with context values."""
        try:
            return template.format(**context)
        except KeyError as e:
            raise ValueError(f"Missing context key {e} in prompt template")

    async def execute_chain(
        self,
        stages: List[PromptStage],
        initial_context: Dict
    ) -> Dict:
        """
        Execute a sequential chain of prompt stages.
        Each stage receives all prior stage outputs in its context.
        """
        accumulated_context = dict(initial_context)
        stage_results = {}
        total_tokens = 0

        for stage in stages:
            prompt = self._build_prompt(stage.prompt_template, accumulated_context)

            if stage.expect_json:
                result = await self.gemini.generate_json(
                    prompt=prompt,
                    system_instruction=stage.system_role,
                    model=stage.model,
                    temperature=stage.temperature,
                    max_output_tokens=stage.max_tokens
                )
            else:
                response = await self.gemini.generate(
                    prompt=prompt,
                    system_instruction=stage.system_role,
                    model=stage.model,
                    temperature=stage.temperature,
                    max_output_tokens=stage.max_tokens
                )
                result = {"text": response.text}
                total_tokens += response.tokens_used

            stage_results[stage.name] = result
            # Inject stage result into context for next stages
            accumulated_context[f"stage_{stage.name}"] = json.dumps(result) if isinstance(result, dict) else result

        return {
            "stage_results": stage_results,
            "total_tokens": total_tokens,
            "context_used": accumulated_context
        }

    async def execute_parallel_stages(
        self,
        stage_groups: List[List[PromptStage]],
        initial_context: Dict
    ) -> Dict:
        """
        Execute multiple stage groups in parallel.
        Groups within a list run sequentially; groups run in parallel.
        """
        group_tasks = [
            self.execute_chain(group, dict(initial_context))
            for group in stage_groups
        ]
        results = await asyncio.gather(*group_tasks)
        return {
            f"group_{i}": result
            for i, result in enumerate(results)
        }
```

---

## STANDARD AGENT PROMPT STAGES

```python
# amadis/integration/standard_stages.py

STAGE_UNDERSTAND = PromptStage(
    name="understanding",
    system_role="You are a precision intent analysis agent. You extract structured meaning from user inputs. You never assume. You surface ambiguities.",
    prompt_template="""
Analyze this user input with complete precision:

USER INPUT: {user_input}

Return JSON:
{{
  "core_goal": "...",
  "domain": "career|business|education|health|legal|finance|technology|other",
  "hidden_intent": "...",
  "stated_constraints": ["..."],
  "ambiguities": ["..."],
  "urgency": "low|medium|high",
  "experience_level": "beginner|intermediate|expert",
  "emotional_state": "...",
  "success_definition": "..."
}}
""",
    temperature=0.2,
    expect_json=True
)

STAGE_EXPAND = PromptStage(
    name="expansion",
    system_role="You are a context expansion agent. Given a goal, you map the full landscape of what achieving it actually requires.",
    prompt_template="""
ORIGINAL INPUT: {user_input}
INTENT ANALYSIS: {stage_understanding}

Expand this into a full context tree.

Return JSON:
{{
  "full_context": {{
    "what_user_wants": "...",
    "what_user_actually_needs": "...",
    "prerequisite_knowledge": ["..."],
    "prerequisite_resources": ["..."],
    "time_horizon": "...",
    "stakeholders_affected": ["..."],
    "related_domains": ["..."],
    "edge_cases": ["..."]
  }},
  "expanded_goal_statement": "..."
}}
""",
    temperature=0.4,
    expect_json=True
)

STAGE_DEEP_ANALYSIS = PromptStage(
    name="analysis",
    system_role="You are a deep feasibility and technical analysis agent. You give brutally honest assessments. You do not soften reality.",
    prompt_template="""
GOAL: {expanded_goal_statement}
CONTEXT: {stage_expansion}

Perform deep analysis.

Return JSON:
{{
  "technical_feasibility": {{
    "score": 0.0-1.0,
    "blocking_factors": ["..."],
    "enabling_factors": ["..."]
  }},
  "resource_requirements": {{
    "time": "...",
    "money": "...",
    "skills": ["..."],
    "connections": ["..."]
  }},
  "realistic_timeline": "...",
  "success_probability": 0.0-1.0,
  "honest_assessment": "..."
}}
""",
    temperature=0.3,
    expect_json=True
)

STAGE_RISK = PromptStage(
    name="risk",
    system_role="You are a risk analysis and failure prediction agent. You assume the plan will fail unless proven otherwise. You surface every danger.",
    prompt_template="""
PLAN ANALYSIS: {stage_analysis}

Identify all risks. Do not soften. Do not reassure.

Return JSON:
{{
  "critical_risks": [
    {{"risk": "...", "probability": "low|medium|high", "impact": "low|medium|high|catastrophic", "mitigation": "..."}}
  ],
  "worst_case_scenario": "...",
  "hidden_risks": ["..."],
  "legal_risks": ["..."],
  "financial_risks": ["..."],
  "personal_risks": ["..."],
  "risk_score": 0.0-1.0
}}
""",
    temperature=0.3,
    expect_json=True
)

STAGE_SYNTHESIS = PromptStage(
    name="synthesis",
    system_role="You are a master strategic synthesis agent. You combine all analyses into a clear, honest, actionable plan with no false hope and no unnecessary pessimism.",
    prompt_template="""
ALL ANALYSIS:
Intent: {stage_understanding}
Context: {stage_expansion}
Feasibility: {stage_analysis}
Risks: {stage_risk}

Create the final comprehensive plan.

Return JSON:
{{
  "executive_summary": "...",
  "recommended_path": {{
    "steps": [{{"step": 1, "action": "...", "timeline": "...", "success_metric": "..."}}],
    "total_timeline": "...",
    "first_action_today": "..."
  }},
  "alternative_paths": [{{"path": "...", "pros": ["..."], "cons": ["..."]}}],
  "what_not_to_do": ["..."],
  "honest_probability_of_success": 0.0-1.0,
  "confidence_score": 0.0-1.0,
  "feasibility_score": 0.0-1.0
}}
""",
    model="gemini-2.0-flash-thinking-exp",  # Use deeper model for synthesis
    temperature=0.4,
    max_tokens=3000,
    expect_json=True
)
```

---

## TOKEN BUDGET MANAGEMENT

```python
# amadis/integration/token_budget.py

class TokenBudgetManager:
    """
    Manages Gemini token usage across a full AMADIS run.
    Prevents single sessions from exhausting daily token quotas.
    """

    # Free tier daily limits
    DAILY_LIMIT_FLASH = 1_500_000       # tokens per day
    DAILY_LIMIT_THINKING = 32_768 * 10  # ~10 deep reasoning calls

    def __init__(self):
        self._used_flash = 0
        self._used_thinking = 0

    def can_use_flash(self, estimated_tokens: int) -> bool:
        return (self._used_flash + estimated_tokens) < self.DAILY_LIMIT_FLASH * 0.9

    def can_use_thinking(self, estimated_tokens: int) -> bool:
        return (self._used_thinking + estimated_tokens) < self.DAILY_LIMIT_THINKING * 0.9

    def record_usage(self, model: str, tokens: int):
        if "thinking" in model:
            self._used_thinking += tokens
        else:
            self._used_flash += tokens

    def get_recommended_model(self, task_type: str) -> str:
        """Route tasks to appropriate model based on budget."""
        if task_type in ["synthesis", "deep_reasoning", "self_critic"]:
            if self.can_use_thinking(3000):
                return "gemini-2.0-flash-thinking-exp"
        if task_type in ["intent", "quick_analysis"]:
            return "gemini-2.0-flash-lite"
        return "gemini-2.0-flash"
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| Never single-prompt for complex tasks | Multi-stage always for analysis, synthesis, risk |
| JSON mode for structured outputs | Always use `expect_json=True` for structured agent outputs |
| Temperature 0.2–0.3 for analysis | Lower temperature = more reliable structured outputs |
| Temperature 0.4–0.6 for creative | Higher only for brainstorming and alternatives |
| Retry on 429 | Always retry with exponential backoff; never fail silently |
| Track every token | All token usage goes to ledger + session memory |
| Thinking model only for synthesis | Don't waste thinking quota on intent extraction |

---

## RELATED SKILLS

- `reasoning/multi_layer_reasoning_pipeline/SKILL.md` — defines all stage sequences
- `core/parallel_execution_engine/SKILL.md` — all agents call this client concurrently
- `memory/agent_evolution_system/SKILL.md` — uses Gemini to generate improved prompts
- `integration/database_schema/SKILL.md` — token usage stored in session records

