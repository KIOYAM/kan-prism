-- KAN-PRISM SQL SCHEMA (Updated for Meta-Learning)
-- PostgreSQL ONLY

-- ── EXTENSIONS ─────────────────────────────────────────────
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ── LEDGER (Immutable Audit Trail) ──────────────────────────
CREATE TABLE IF NOT EXISTS ledger (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_id UUID NOT NULL UNIQUE,
    input_text TEXT NOT NULL,
    input_hash TEXT NOT NULL,
    source TEXT DEFAULT 'api',
    user_id UUID,
    status TEXT DEFAULT 'open',
    opened_at TIMESTAMPTZ DEFAULT NOW(),
    closed_at TIMESTAMPTZ,
    confidence_score FLOAT,
    risk_score FLOAT,
    feasibility_score FLOAT,
    final_synthesis TEXT,
    final_output_json JSONB,
    agents_selected INTEGER,
    agents_completed INTEGER,
    agents_failed INTEGER,
    processing_time_ms INTEGER,
    gemini_calls INTEGER,
    intent_domain TEXT
);

-- ── AGENT RUN LOG ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS agent_run_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_id UUID NOT NULL REFERENCES ledger(run_id),
    agent_name TEXT NOT NULL,
    cluster TEXT NOT NULL,
    status TEXT NOT NULL,
    raw_output TEXT,
    structured_output JSONB,
    relevance_score FLOAT,
    quality_score FLOAT,
    confidence FLOAT,
    execution_ms INTEGER,
    prompt_tokens INTEGER,
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ── KNOWLEDGE GAPS ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS knowledge_gaps (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_id UUID NOT NULL REFERENCES ledger(run_id),
    gap_description TEXT NOT NULL,
    cluster TEXT,
    severity TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ── META LEARNING ───────────────────────────────────────────
CREATE TABLE IF NOT EXISTS meta_learning (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_type TEXT NOT NULL,
    pattern_key TEXT NOT NULL,
    domain TEXT,
    agent_combination TEXT[],
    avg_quality FLOAT,
    avg_processing_ms INTEGER,
    observation_count INTEGER DEFAULT 1,
    last_seen TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(pattern_type, pattern_key)
);

-- ── INDEXES ────────────────────────────────────────────────
CREATE INDEX idx_ledger_run_id ON ledger(run_id);
CREATE INDEX idx_agent_run_log_run_id ON agent_run_log(run_id);
CREATE INDEX idx_agent_run_log_agent_name ON agent_run_log(agent_name);
CREATE INDEX idx_ledger_user_id ON ledger(user_id);
CREATE INDEX idx_meta_learning_domain ON meta_learning(domain);
