# AMADIS — AI CODING TOOL MASTER BUILD INSTRUCTION
# ============================================================
# READ THIS FIRST. FOLLOW EVERY INSTRUCTION EXACTLY.
# DO NOT IMPROVISE. DO NOT SKIP STEPS.
# ============================================================

## WHAT YOU ARE BUILDING
You are building AMADIS — Autonomous Multi-Agent Decision Intelligence System.
A production-grade parallel multi-agent AI decision platform built with:
- Python 3.11 + FastAPI + AsyncIO (backend)
- PostgreSQL (database — NO SQLite ever)
- Gemini API (AI backbone — structured multi-stage prompting)
- React + Next.js (frontend)
- Redis (optional cache)

## ABSOLUTE RULES — NEVER VIOLATE
1. ALL agents run in PARALLEL via asyncio.gather() — never sequential
2. PostgreSQL ONLY — never SQLite, never in-memory DB
3. Every analysis run MUST write a Ledger entry (open + close)
4. Every output MUST include confidence_score + risk_score (0.0–1.0)
5. Cross-agent debate MUST run before final synthesis
6. Self-Critic Loop MUST run minimum 2 iterations
7. Gemini API uses structured multi-stage prompting — never single mega-prompts
8. No fake/mock data in production paths — real execution only
9. Dynamic agent selection (15–40 agents per run based on relevance scoring)
10. Agent outputs stored in memory after every run

## DIRECTORY STRUCTURE TO CREATE
```
amadis/
├── main.py                          # FastAPI app entry point
├── requirements.txt
├── .env.example
├── alembic.ini
├── api/
│   ├── __init__.py
│   ├── routes/
│   │   ├── analyze.py               # POST /analyze
│   │   ├── ledger.py                # GET /ledger
│   │   ├── agents.py                # GET /agents/status
│   │   └── health.py               # GET /health
│   └── middleware.py
├── core/
│   ├── __init__.py
│   ├── meta_controller.py           # God agent — orchestrates all
│   ├── orchestrator.py              # Parallel execution engine
│   ├── agent_selector.py            # Dynamic agent relevance scoring
│   ├── debate_engine.py             # Cross-agent debate (3 rounds)
│   ├── critic_loop.py               # Self-critic loop (2-3 iterations)
│   ├── synthesizer.py               # Final output synthesizer
│   └── intent_extractor.py          # Intent + context extraction
├── agents/
│   ├── __init__.py
│   ├── base_agent.py                # Abstract base class for all agents
│   ├── registry.py                  # Agent registry + factory
│   ├── cluster_knowledge.py         # 60 knowledge agents
│   ├── cluster_reasoning.py         # 30 reasoning agents
│   ├── cluster_risk.py              # 25 risk agents
│   ├── cluster_analysis.py          # 30 analysis agents
│   ├── cluster_simulation.py        # 20 simulation agents
│   └── cluster_improvement.py       # 15 improvement agents
├── prompts/
│   ├── __init__.py
│   ├── templates.py                 # All agent prompt templates
│   ├── system_prompts.py            # System-level prompts
│   └── builder.py                   # Prompt construction utilities
├── simulation/
│   ├── __init__.py
│   ├── time_shift.py                # 1yr/3yr/5yr projections
│   └── failure_replay.py            # Pre-mortem failure analysis
├── memory/
│   ├── __init__.py
│   ├── ledger.py                    # Immutable audit trail
│   ├── agent_memory.py              # Per-agent output storage
│   └── meta_learning.py             # Which agents/flows work best
├── scoring/
│   ├── __init__.py
│   ├── confidence.py                # Confidence scoring system
│   └── risk.py                      # Risk scoring system
├── evolution/
│   ├── __init__.py
│   └── agent_evolution.py           # Agent prompt evolution + scoring
├── db/
│   ├── __init__.py
│   ├── connection.py                # PostgreSQL connection pool
│   ├── models.py                    # SQLAlchemy models
│   └── migrations/                  # Alembic migrations
└── utils/
    ├── __init__.py
    ├── gemini_client.py             # Gemini API wrapper
    ├── rate_limiter.py
    └── logger.py
```

## BUILD ORDER (follow exactly)
1. Install dependencies (requirements.txt)
2. Set up database (run SQL from: sql/schema.sql)
3. Configure environment (.env from: env/.env.example)
4. Build in this order:
   a. utils/gemini_client.py
   b. db/connection.py + db/models.py
   c. memory/ledger.py
   d. agents/base_agent.py
   e. prompts/templates.py (USE: agents/AGENT_PROMPT_LIBRARY.md)
   f. agents/registry.py + all cluster files
   g. core/intent_extractor.py
   h. core/agent_selector.py
   i. core/orchestrator.py (parallel execution)
   j. core/debate_engine.py
   k. core/critic_loop.py
   l. scoring/confidence.py + scoring/risk.py
   m. simulation/time_shift.py + simulation/failure_replay.py
   n. core/synthesizer.py
   o. core/meta_controller.py
   p. api/routes/*.py
   q. main.py

## SKILL FILES TO READ (in order)
For each module, read the corresponding skill file before writing code:
- core/meta_controller.py → skills/core/meta_controller/SKILL.md
- core/orchestrator.py → skills/core/parallel_execution_engine/SKILL.md
- agents/* → skills/core/agent_cluster_architecture/SKILL.md
- memory/ledger.py → skills/core/ledger_system/SKILL.md
- core/debate_engine.py → skills/reasoning/cross_agent_debate/SKILL.md
- core/critic_loop.py → skills/reasoning/self_critic_loop/SKILL.md
- simulation/* → skills/simulation/time_shift_simulation/SKILL.md
- scoring/* → skills/analysis/confidence_scoring/SKILL.md
- db/* → skills/integration/database_schema/SKILL.md
- utils/gemini_client.py → skills/integration/gemini_api/SKILL.md
- api/* → skills/deployment/backend_fastapi/SKILL.md

## EXECUTION FLOW (implement exactly)
```
User Input
  → Ledger.open(run_id)
  → IntentExtractor.extract(input) → {domain, complexity, keywords, context}
  → AgentSelector.select(intent) → List[Agent] (15-40 agents)
  → Orchestrator.run_parallel(agents) → List[AgentOutput]  # asyncio.gather()
  → AgentMemory.store(outputs)
  → DebateEngine.run(outputs, rounds=3) → DebateResult
  → CriticLoop.run(debate_result, iterations=2) → CriticResult
  → TimeShiftSimulation.run(critic_result) → SimulationResult
  → FailureReplay.run(critic_result) → FailureResult
  → KnowledgeGapDetector.check(all_results) → GapReport
  → Synthesizer.synthesize(all_results) → FinalOutput
  → ConfidenceScorer.score(final_output) → confidence_score
  → RiskScorer.score(final_output) → risk_score
  → Ledger.close(run_id, final_output)
  → MetaLearning.record(run_metadata)
  → Return FinalResponse
```

## API CONTRACT
```
POST /analyze
Request: {
  "input": str,
  "context": dict (optional),
  "options": {
    "max_agents": int (default: 40),
    "debate_rounds": int (default: 3),
    "critic_iterations": int (default: 2),
    "include_simulation": bool (default: true),
    "include_failure_replay": bool (default: true)
  }
}

Response: {
  "run_id": str (UUID),
  "input": str,
  "intent": {domain, complexity, keywords},
  "agents_used": List[{name, cluster, score}],
  "perspectives": {optimist, pessimist, realist, expert, contrarian},
  "debate_summary": str,
  "critic_improvements": List[str],
  "time_projections": {year_1, year_3, year_5},
  "failure_scenarios": List[{scenario, probability, mitigation}],
  "knowledge_gaps": List[str],
  "final_synthesis": str,
  "confidence_score": float (0.0-1.0),
  "risk_score": float (0.0-1.0),
  "feasibility_score": float (0.0-1.0),
  "ledger_id": str,
  "processing_time_ms": int,
  "agent_count": int
}
```
