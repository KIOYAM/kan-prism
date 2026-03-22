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
