-- ============================================================
-- AMADIS — COMPLETE PostgreSQL DATABASE SCHEMA
-- ============================================================
-- AI TOOL: Run this entire file on your PostgreSQL instance.
-- Command: psql -U postgres -d amadis -f schema.sql
-- ============================================================

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "btree_gin";

-- ─────────────────────────────────────────────────────────────
-- 1. LEDGER TABLE — Immutable audit trail for every run
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS ledger (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_id              UUID NOT NULL UNIQUE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    closed_at           TIMESTAMPTZ,
    status              VARCHAR(20) NOT NULL DEFAULT 'open'
                            CHECK (status IN ('open', 'completed', 'failed', 'cancelled')),
    input_text          TEXT NOT NULL,
    input_hash          VARCHAR(64) NOT NULL,          -- SHA256 of input for dedup
    intent_domain       VARCHAR(100),
    intent_complexity   VARCHAR(20),                    -- low/medium/high/extreme
    intent_keywords     TEXT[],
    
    -- Agent execution metadata
    agents_selected     INTEGER NOT NULL DEFAULT 0,
    agents_completed    INTEGER NOT NULL DEFAULT 0,
    agents_failed       INTEGER NOT NULL DEFAULT 0,
    
    -- Scores (all 0.0 to 1.0)
    confidence_score    DECIMAL(4,3) CHECK (confidence_score BETWEEN 0 AND 1),
    risk_score          DECIMAL(4,3) CHECK (risk_score BETWEEN 0 AND 1),
    feasibility_score   DECIMAL(4,3) CHECK (feasibility_score BETWEEN 0 AND 1),
    quality_score       DECIMAL(4,3) CHECK (quality_score BETWEEN 0 AND 1),
    
    -- Performance
    processing_time_ms  INTEGER,
    token_count_input   INTEGER,
    token_count_output  INTEGER,
    gemini_calls        INTEGER DEFAULT 0,
    
    -- Final output
    final_synthesis     TEXT,
    final_output_json   JSONB,
    
    -- Metadata
    user_id             VARCHAR(255),                  -- optional, for multi-user
    session_id          UUID,
    source              VARCHAR(50) DEFAULT 'api',     -- api/webapp/extension/huggingface
    version             VARCHAR(10) DEFAULT '1.0.0',
    
    -- Prevent any deletion (enforced at DB level)
    CONSTRAINT ledger_no_delete CHECK (true)
);

CREATE INDEX idx_ledger_run_id ON ledger(run_id);
CREATE INDEX idx_ledger_created_at ON ledger(created_at DESC);
CREATE INDEX idx_ledger_status ON ledger(status);
CREATE INDEX idx_ledger_domain ON ledger(intent_domain);
CREATE INDEX idx_ledger_user ON ledger(user_id);
CREATE INDEX idx_ledger_input_hash ON ledger(input_hash);
CREATE INDEX idx_ledger_scores ON ledger(confidence_score, risk_score);

-- Prevent DELETE on ledger (immutable audit trail)
CREATE RULE ledger_no_delete AS ON DELETE TO ledger DO INSTEAD NOTHING;

-- ─────────────────────────────────────────────────────────────
-- 2. AGENT OUTPUTS — Individual agent results per run
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS agent_outputs (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_id              UUID NOT NULL REFERENCES ledger(run_id) ON DELETE RESTRICT,
    agent_name          VARCHAR(100) NOT NULL,
    agent_cluster       VARCHAR(50) NOT NULL
                            CHECK (agent_cluster IN ('knowledge','reasoning','risk','analysis','simulation','improvement')),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    -- Execution
    started_at          TIMESTAMPTZ,
    completed_at        TIMESTAMPTZ,
    execution_ms        INTEGER,
    status              VARCHAR(20) DEFAULT 'completed'
                            CHECK (status IN ('completed', 'failed', 'timeout', 'skipped')),
    
    -- Output
    raw_output          TEXT,
    structured_output   JSONB,
    
    -- Quality
    relevance_score     DECIMAL(4,3) CHECK (relevance_score BETWEEN 0 AND 1),
    quality_score       DECIMAL(4,3) CHECK (quality_score BETWEEN 0 AND 1),
    confidence          DECIMAL(4,3) CHECK (confidence BETWEEN 0 AND 1),
    
    -- Gemini API
    prompt_tokens       INTEGER,
    completion_tokens   INTEGER,
    model_used          VARCHAR(50),
    
    error_message       TEXT
);

CREATE INDEX idx_agent_outputs_run_id ON agent_outputs(run_id);
CREATE INDEX idx_agent_outputs_agent_name ON agent_outputs(agent_name);
CREATE INDEX idx_agent_outputs_cluster ON agent_outputs(agent_cluster);
CREATE INDEX idx_agent_outputs_quality ON agent_outputs(quality_score DESC);
CREATE INDEX idx_agent_outputs_gin ON agent_outputs USING GIN(structured_output);

-- ─────────────────────────────────────────────────────────────
-- 3. DEBATE LOG — Cross-agent debate rounds
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS debate_log (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_id              UUID NOT NULL REFERENCES ledger(run_id),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    round_number        INTEGER NOT NULL CHECK (round_number BETWEEN 1 AND 10),
    debate_type         VARCHAR(30) DEFAULT 'argument'
                            CHECK (debate_type IN ('argument', 'counter', 'verdict', 'synthesis')),
    
    position            TEXT NOT NULL,
    supporting_agents   TEXT[],
    opposing_agents     TEXT[],
    
    argument_text       TEXT NOT NULL,
    counter_text        TEXT,
    verdict_text        TEXT,
    
    winning_position    VARCHAR(20) CHECK (winning_position IN ('argument', 'counter', 'draw', 'synthesis')),
    verdict_confidence  DECIMAL(4,3)
);

CREATE INDEX idx_debate_run_id ON debate_log(run_id);
CREATE INDEX idx_debate_round ON debate_log(run_id, round_number);

-- ─────────────────────────────────────────────────────────────
-- 4. CRITIC ITERATIONS — Self-critic loop tracking
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS critic_iterations (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_id              UUID NOT NULL REFERENCES ledger(run_id),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    iteration_number    INTEGER NOT NULL CHECK (iteration_number >= 1),
    
    input_synthesis     TEXT NOT NULL,         -- what the critic received
    critique_output     TEXT NOT NULL,         -- what the critic said
    improvements_made   TEXT[],               -- list of specific improvements
    quality_before      DECIMAL(4,3),
    quality_after       DECIMAL(4,3),
    improvement_delta   DECIMAL(4,3),
    
    is_final_iteration  BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_critic_run_id ON critic_iterations(run_id);

-- ─────────────────────────────────────────────────────────────
-- 5. TIME SIMULATIONS — Time-shift projections
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS time_simulations (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_id              UUID NOT NULL REFERENCES ledger(run_id),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    horizon             VARCHAR(10) NOT NULL CHECK (horizon IN ('1yr', '3yr', '5yr', '10yr')),
    
    projected_state     TEXT NOT NULL,
    key_milestones      JSONB,
    landscape_changes   TEXT[],
    new_challenges      TEXT[],
    success_probability DECIMAL(4,3),
    
    full_simulation     JSONB
);

CREATE INDEX idx_simulations_run_id ON time_simulations(run_id);

-- ─────────────────────────────────────────────────────────────
-- 6. FAILURE SCENARIOS — Pre-mortem failure analysis
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS failure_scenarios (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_id              UUID NOT NULL REFERENCES ledger(run_id),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    scenario_name       VARCHAR(200) NOT NULL,
    scenario_type       VARCHAR(50),           -- financial, execution, market, etc.
    
    description         TEXT NOT NULL,
    root_trigger        TEXT NOT NULL,
    warning_signs       TEXT[],
    prevention_window   VARCHAR(100),
    minimum_intervention TEXT,
    
    probability         DECIMAL(4,3) CHECK (probability BETWEEN 0 AND 1),
    impact_severity     DECIMAL(4,3) CHECK (impact_severity BETWEEN 0 AND 1),
    risk_score          DECIMAL(4,3) GENERATED ALWAYS AS (probability * impact_severity) STORED
);

CREATE INDEX idx_failures_run_id ON failure_scenarios(run_id);
CREATE INDEX idx_failures_risk_score ON failure_scenarios(risk_score DESC);

-- ─────────────────────────────────────────────────────────────
-- 7. KNOWLEDGE GAPS — Identified knowledge gaps
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS knowledge_gaps (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_id              UUID NOT NULL REFERENCES ledger(run_id),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    gap_description     TEXT NOT NULL,
    gap_category        VARCHAR(50),
    criticality         VARCHAR(10) CHECK (criticality IN ('low', 'medium', 'high', 'critical')),
    
    why_it_matters      TEXT,
    how_to_fill         TEXT,
    estimated_fill_time VARCHAR(50)
);

CREATE INDEX idx_gaps_run_id ON knowledge_gaps(run_id);

-- ─────────────────────────────────────────────────────────────
-- 8. AGENT REGISTRY — Master agent definitions + evolution
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS agent_registry (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_name          VARCHAR(100) NOT NULL UNIQUE,
    cluster             VARCHAR(50) NOT NULL,
    version             INTEGER NOT NULL DEFAULT 1,
    
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    is_active           BOOLEAN DEFAULT TRUE,
    
    -- Prompt content
    system_prompt       TEXT NOT NULL,
    user_prompt_template TEXT NOT NULL,
    keywords            TEXT[] NOT NULL,
    base_weight         DECIMAL(4,3) DEFAULT 1.0,
    
    -- Evolution tracking
    total_runs          INTEGER DEFAULT 0,
    successful_runs     INTEGER DEFAULT 0,
    avg_quality_score   DECIMAL(4,3),
    avg_relevance_score DECIMAL(4,3),
    evolution_generation INTEGER DEFAULT 0,
    
    -- Metadata
    description         TEXT,
    parent_agent        VARCHAR(100),          -- if evolved from another agent
    retired_at          TIMESTAMPTZ            -- soft delete
);

CREATE INDEX idx_registry_cluster ON agent_registry(cluster);
CREATE INDEX idx_registry_active ON agent_registry(is_active);
CREATE INDEX idx_registry_quality ON agent_registry(avg_quality_score DESC);

-- ─────────────────────────────────────────────────────────────
-- 9. AGENT EVOLUTION — Prompt mutations and improvements
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS agent_evolution (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_name          VARCHAR(100) NOT NULL REFERENCES agent_registry(agent_name),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    from_version        INTEGER NOT NULL,
    to_version          INTEGER NOT NULL,
    
    old_system_prompt   TEXT,
    new_system_prompt   TEXT,
    old_user_template   TEXT,
    new_user_template   TEXT,
    
    mutation_reason     TEXT,                 -- why was it changed?
    mutation_type       VARCHAR(30),          -- prompt_tweak, full_rewrite, keyword_update
    
    quality_before      DECIMAL(4,3),
    quality_after       DECIMAL(4,3),
    improvement         DECIMAL(4,3) GENERATED ALWAYS AS (quality_after - quality_before) STORED,
    
    runs_evaluated      INTEGER,              -- how many runs used to evaluate
    approved            BOOLEAN DEFAULT FALSE,
    approved_at         TIMESTAMPTZ
);

CREATE INDEX idx_evolution_agent ON agent_evolution(agent_name);
CREATE INDEX idx_evolution_improvement ON agent_evolution(improvement DESC);

-- ─────────────────────────────────────────────────────────────
-- 10. META LEARNING — Which patterns work best
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS meta_learning (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    pattern_type        VARCHAR(50) NOT NULL,  -- agent_combo, domain_flow, debate_outcome
    pattern_key         VARCHAR(255) NOT NULL, -- unique identifier for pattern
    
    domain              VARCHAR(100),
    agent_combination   TEXT[],               -- which agents together work well
    
    observation_count   INTEGER DEFAULT 1,
    avg_quality         DECIMAL(4,3),
    avg_confidence      DECIMAL(4,3),
    avg_processing_ms   INTEGER,
    
    last_seen           TIMESTAMPTZ DEFAULT NOW(),
    
    UNIQUE(pattern_type, pattern_key)
);

CREATE INDEX idx_meta_pattern ON meta_learning(pattern_type, pattern_key);
CREATE INDEX idx_meta_domain ON meta_learning(domain);
CREATE INDEX idx_meta_quality ON meta_learning(avg_quality DESC);

-- ─────────────────────────────────────────────────────────────
-- 11. SESSIONS — User session tracking
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS sessions (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id          UUID NOT NULL UNIQUE DEFAULT uuid_generate_v4(),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_active         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    user_id             VARCHAR(255),
    source              VARCHAR(50),
    ip_hash             VARCHAR(64),           -- hashed IP for privacy
    
    total_runs          INTEGER DEFAULT 0,
    total_tokens_used   INTEGER DEFAULT 0
);

-- ─────────────────────────────────────────────────────────────
-- 12. API KEYS — For public API platform
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS api_keys (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    key_hash            VARCHAR(64) NOT NULL UNIQUE, -- bcrypt hash of actual key
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at          TIMESTAMPTZ,
    
    user_id             VARCHAR(255),
    name                VARCHAR(100),
    
    -- Rate limits
    requests_per_day    INTEGER DEFAULT 100,
    requests_per_minute INTEGER DEFAULT 10,
    
    -- Usage tracking
    total_requests      INTEGER DEFAULT 0,
    last_used           TIMESTAMPTZ,
    
    is_active           BOOLEAN DEFAULT TRUE,
    revoked_at          TIMESTAMPTZ,
    revoke_reason       TEXT
);

CREATE INDEX idx_apikeys_hash ON api_keys(key_hash);
CREATE INDEX idx_apikeys_user ON api_keys(user_id);

-- ─────────────────────────────────────────────────────────────
-- VIEWS — Useful pre-built queries
-- ─────────────────────────────────────────────────────────────

-- Run summary view
CREATE OR REPLACE VIEW v_run_summary AS
SELECT
    l.run_id,
    l.created_at,
    l.status,
    l.intent_domain,
    l.input_text,
    l.agents_selected,
    l.agents_completed,
    l.confidence_score,
    l.risk_score,
    l.feasibility_score,
    l.processing_time_ms,
    l.gemini_calls,
    COUNT(ao.id) as total_agent_outputs,
    AVG(ao.quality_score) as avg_agent_quality,
    COUNT(DISTINCT fs.id) as failure_scenarios_count,
    COUNT(DISTINCT kg.id) as knowledge_gaps_count
FROM ledger l
LEFT JOIN agent_outputs ao ON ao.run_id = l.run_id
LEFT JOIN failure_scenarios fs ON fs.run_id = l.run_id
LEFT JOIN knowledge_gaps kg ON kg.run_id = l.run_id
GROUP BY l.run_id, l.created_at, l.status, l.intent_domain, l.input_text,
         l.agents_selected, l.agents_completed, l.confidence_score,
         l.risk_score, l.feasibility_score, l.processing_time_ms, l.gemini_calls;

-- Agent performance view
CREATE OR REPLACE VIEW v_agent_performance AS
SELECT
    ao.agent_name,
    ao.agent_cluster,
    COUNT(*) as total_runs,
    AVG(ao.quality_score) as avg_quality,
    AVG(ao.relevance_score) as avg_relevance,
    AVG(ao.confidence) as avg_confidence,
    AVG(ao.execution_ms) as avg_execution_ms,
    SUM(CASE WHEN ao.status = 'completed' THEN 1 ELSE 0 END)::FLOAT / COUNT(*) as success_rate
FROM agent_outputs ao
GROUP BY ao.agent_name, ao.agent_cluster
ORDER BY avg_quality DESC;

-- ─────────────────────────────────────────────────────────────
-- SEED DATA — Insert base agent registry
-- ─────────────────────────────────────────────────────────────
-- AI TOOL: This inserts placeholder records. The actual prompts
-- come from AGENT_PROMPT_LIBRARY.md — load them via seed script.

INSERT INTO agent_registry (agent_name, cluster, system_prompt, user_prompt_template, keywords)
VALUES
('domain_expert', 'knowledge', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['expert','domain','field','specialist']),
('historical_pattern', 'knowledge', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['history','pattern','precedent','past']),
('market_intelligence', 'knowledge', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['market','business','industry','competition']),
('technology_assessment', 'knowledge', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['technology','tech','software','AI','build']),
('financial_intelligence', 'knowledge', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['money','finance','investment','cost','revenue']),
('logical_deduction', 'reasoning', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['logic','reason','deduce','conclude']),
('first_principles', 'reasoning', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['first principles','fundamental','basic','core']),
('devils_advocate', 'reasoning', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['challenge','oppose','counter','devil']),
('probabilistic_reasoning', 'reasoning', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['probability','chance','likelihood','odds']),
('self_critic', 'improvement', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['improve','critique','better','refine']),
('synthesizer', 'improvement', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['synthesize','combine','integrate','unify']),
('swot_analysis', 'analysis', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['SWOT','strengths','weaknesses','opportunities']),
('feasibility_analysis', 'analysis', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['feasible','possible','achievable','realistic']),
('failure_mode_simulation', 'simulation', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['failure','fail','break','collapse']),
('time_shift_1yr', 'simulation', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', 'LOAD FROM AGENT_PROMPT_LIBRARY.md', ARRAY['1 year','short term','near future'])
ON CONFLICT (agent_name) DO NOTHING;

-- ─────────────────────────────────────────────────────────────
-- COMPLETION MESSAGE
-- ─────────────────────────────────────────────────────────────
DO $$
BEGIN
    RAISE NOTICE 'AMADIS schema created successfully.';
    RAISE NOTICE 'Tables: ledger, agent_outputs, debate_log, critic_iterations, time_simulations, failure_scenarios, knowledge_gaps, agent_registry, agent_evolution, meta_learning, sessions, api_keys';
    RAISE NOTICE 'Views: v_run_summary, v_agent_performance';
    RAISE NOTICE 'Next step: Run seed_agents.py to load full agent prompt library.';
END;
$$;
