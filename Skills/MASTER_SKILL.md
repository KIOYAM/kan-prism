---
name: AMADIS-master
description: >
  MASTER ENTRY POINT for the Autonomous Multi-Agent Decision Intelligence System (AMADIS).
  Always read this skill FIRST before accessing any other skill in this library.
  This skill governs overall system orchestration, constraint rules, agent routing,
  and cross-skill dependency resolution. Use whenever building, modifying, debugging,
  or extending any component of the AMADIS architecture.
---

# AMADIS — Autonomous Multi-Agent Decision Intelligence System
## MASTER SKILL (Always Read First)

---

## 1. SYSTEM IDENTITY & PURPOSE

AMADIS is a **production-grade, parallel multi-agent decision intelligence platform** that provides:
- Deep, honest, multi-perspective analysis for any domain (career, business, education, health, law, finance, etc.)
- Unlimited domain coverage — dynamically generates specialist agents per query
- 100–200 concurrent agents with controlled parallel execution
- Self-improving architecture via memory, evaluation loops, and prompt evolution
- Full honesty — no false motivation, no sugar-coating, real risk analysis

**Core Philosophy:**
- No simplification at any stage — always operate at maximum scope
- Production-first: every component is final-version quality from day one
- No "later" or "optional" — everything is built now, at full scale
- Architecture adapts to context but never downgrades intelligence

---

## 2. GLOBAL SYSTEM CONSTRAINTS (NEVER VIOLATE)

```
CONSTRAINT-001: No component shall be built in demo/prototype mode
CONSTRAINT-002: All agents MUST execute in parallel (asyncio.gather)
CONSTRAINT-003: PostgreSQL is the ONLY database — SQLite is forbidden
CONSTRAINT-004: Every run MUST write a Ledger entry (see: core/ledger_system)
CONSTRAINT-005: Output MUST include Confidence Score + Risk Score
CONSTRAINT-006: No fake motivation — brutal honesty is a hard requirement
CONSTRAINT-007: Cross-agent debate MUST occur before final synthesis
CONSTRAINT-008: Self-Critic Loop MUST run minimum 2 iterations
CONSTRAINT-009: Memory system MUST record every agent output + score
CONSTRAINT-010: Gemini API calls MUST use structured multi-stage prompting
CONSTRAINT-011: All deployments share ONE backend (never duplicate logic)
CONSTRAINT-012: Agent Visualization MUST reflect real-time agent state
```

---

## 3. SKILL LIBRARY MAP

Read this map to navigate to the correct skill for each task:

```
AMADIS SKILL TREE
│
├── MASTER_SKILL.md              ← YOU ARE HERE (always read first)
│
├── core/
│   ├── meta_controller/         → God-agent, orchestration, flow control
│   ├── dynamic_agent_generation/→ Runtime agent creation by domain
│   ├── parallel_execution_engine/→ asyncio engine, worker pools, batching
│   ├── agent_cluster_architecture/→ 200-agent cluster design + roles
│   ├── intent_context_extraction/→ Understanding + expanding user input
│   └── ledger_system/           → Run logging, change tracking, audit trail
│
├── reasoning/
│   ├── multi_layer_reasoning_pipeline/→ 6-stage reasoning chain
│   ├── cross_agent_debate/       → Agent argument + counter + judge
│   ├── self_critic_loop/         → Recursive output improvement (2-3x)
│   ├── multi_perspective_engine/ → Optimist/Pessimist/Realist/Expert views
│   └── context_expansion_engine/ → Small input → full context tree
│
├── simulation/
│   ├── time_shift_simulation/    → 1yr/3yr/5yr future projection
│   └── failure_replay_engine/    → Assume failure, reverse-engineer why
│
├── analysis/
│   ├── confidence_scoring/       → % confidence + % risk + feasibility
│   ├── knowledge_gap_detection/  → Identify missing data before answering
│   └── risk_analysis_agent/      → Failure scenarios, legal, financial risks
│
├── memory/
│   ├── memory_system/            → Episodic + Semantic + Reflective memory
│   ├── agent_evolution_system/   → Prompt evolution, bad output removal
│   └── meta_learning_system/     → Which agents/flows work best over time
│
├── integration/
│   ├── gemini_api/               → Structured Gemini API usage patterns
│   └── database_schema/          → PostgreSQL full schema + migrations
│
├── deployment/
│   ├── architecture/             → Combined deployment (web+API+HF+chrome)
│   ├── backend_fastapi/          → FastAPI + asyncio server
│   ├── frontend_react/           → React/Next.js UI
│   ├── huggingface_spaces/       → HuggingFace Spaces deployment
│   ├── chrome_extension/         → Chrome Extension integration
│   └── agent_visualization/      → React Flow live agent graph
│
├── testing/
│   ├── unit_testing/             → Per-agent, per-prompt test suite
│   ├── integration_testing/      → End-to-end multi-agent flow tests
│   └── security_testing/         → API key safety, injection prevention
│
└── routing/
    └── routing_architecture/     → Request routing to correct agent cluster
```

---

## 4. MASTER EXECUTION FLOW

Every request entering AMADIS MUST follow this exact flow:

```
[USER INPUT]
     │
     ▼
[1] Ledger: Open new run entry (timestamp, session_id)
     │
     ▼
[2] Intent + Context Extraction          ← skill: core/intent_context_extraction
     │  - Parse core goal
     │  - Detect hidden intent
     │  - Expand context tree
     │
     ▼
[3] Agent Selector (Relevance Engine)    ← skill: core/meta_controller
     │  - Score all 200 registered agents
     │  - Activate agents with score > 0.6
     │  - Assign cluster roles
     │
     ▼
[4] Parallel Execution                   ← skill: core/parallel_execution_engine
     │  asyncio.gather(*selected_agents)
     │
     ▼
[5] Intermediate Memory Store            ← skill: memory/memory_system
     │  - Store each agent's raw output
     │  - Tag with agent_id, timestamp, input_hash
     │
     ▼
[6] Cross-Agent Debate                   ← skill: reasoning/cross_agent_debate
     │  Round 1: Arguments
     │  Round 2: Counters
     │  Round 3: Judge verdict
     │
     ▼
[7] Self-Critic Loop (2–3 rounds)        ← skill: reasoning/self_critic_loop
     │
     ▼
[8] Time Simulation                      ← skill: simulation/time_shift_simulation
     │  1yr / 3yr / 5yr projections
     │
     ▼
[9] Failure Simulation                   ← skill: simulation/failure_replay_engine
     │  Assume failure → reverse engineer
     │
     ▼
[10] Knowledge Gap Check                 ← skill: analysis/knowledge_gap_detection
     │  Flag missing data
     │
     ▼
[11] Final Synthesis                     ← skill: reasoning/multi_layer_reasoning_pipeline
     │  Combine all agent outputs
     │
     ▼
[12] Confidence + Risk Score             ← skill: analysis/confidence_scoring
     │  Attach % scores to output
     │
     ▼
[13] Output to User
     │
     ▼
[14] Ledger: Close run entry             ← skill: core/ledger_system
     │  - Record all changes
     │  - Record issues + fixes
     │  - Record agent scores
     │
     ▼
[15] Learning Store                      ← skill: memory/agent_evolution_system
     │  - Store best prompts
     │  - Remove worst outputs
     │  - Update agent scores
```

---

## 5. AGENT CLUSTER DEFINITIONS

AMADIS organizes agents into 6 functional clusters:

| Cluster | Purpose | Agent Count |
|---------|---------|------------|
| Knowledge Cluster | Domain expertise (medical, business, tech, law, education, finance...) | ~60 agents |
| Reasoning Cluster | Logic, counter-argument, devil's advocate, synthesis | ~30 agents |
| Risk Cluster | Failure prediction, legal risks, financial risks, market risks | ~25 agents |
| Analysis Cluster | Data breakdown, pattern recognition, feasibility analysis | ~30 agents |
| Simulation Cluster | Time projection, failure replay, scenario modeling | ~20 agents |
| Improvement Cluster | Self-evaluation, learning loop, prompt evolution | ~15 agents |

Total: ~180 registered agents (dynamically expandable to 200+)

---

## 6. GLOBAL DATA CONTRACTS

All agents MUST return output in this schema:

```python
{
  "agent_id": str,           # Unique agent identifier
  "agent_cluster": str,       # Which cluster this agent belongs to
  "input_received": str,      # Exact input passed to this agent
  "analysis": str,            # Main reasoning output
  "key_findings": list[str],  # Bullet points of critical findings
  "risks_identified": list[str], # Any risks found (never empty)
  "confidence_score": float,  # 0.0 to 1.0
  "data_gaps": list[str],     # Missing info needed for better answer
  "recommended_next_agents": list[str], # Which other agents should see this
  "timestamp": str,           # ISO 8601
  "gemini_calls_made": int,   # How many Gemini API calls were used
  "tokens_used": int          # Approximate tokens consumed
}
```

---

## 7. GEMINI API USAGE RULES

AMADIS uses Gemini API as its cognitive engine. Rules:

```
RULE-G1: NEVER send a single "give me everything" prompt
RULE-G2: ALWAYS use staged multi-prompt chains (see: integration/gemini_api)
RULE-G3: Each stage has ONE specific analytical task
RULE-G4: Cache identical sub-prompts to avoid duplicate API calls
RULE-G5: Batch agent prompts when structurally similar
RULE-G6: Handle rate limits with exponential backoff
RULE-G7: Never expose raw Gemini errors to user — transform gracefully
RULE-G8: When Gemini free tier limit hits, queue + retry with jitter
```

---

## 8. DEPLOYMENT TOPOLOGY

AMADIS deploys as ONE backend serving MULTIPLE frontends simultaneously:

```
[React Web App]     [HuggingFace Demo]     [Chrome Extension]     [Public API]
       │                    │                       │                    │
       └────────────────────┴───────────────────────┴────────────────────┘
                                        │
                              [SINGLE FastAPI Backend]
                              [Render / Railway — Free]
                                        │
                              [PostgreSQL Database]
                              [Supabase / Render — Free tier]
                                        │
                              [Gemini API — Free tier]
```

→ Full deployment skill: `deployment/architecture`

---

## 9. HOW TO USE THIS SKILL LIBRARY

When implementing any feature of AMADIS:

1. **Always start here** — read MASTER_SKILL.md first
2. **Identify the component** — use the Skill Tree (Section 3)
3. **Read the specific skill** — go deep into that skill file
4. **Check cross-references** — each skill lists its dependencies
5. **Follow global constraints** — Section 2 is never optional
6. **Write ledger entries** — every build session logs to ledger

---

## 10. QUALITY GATES

Before any component is considered "done":

```
□ Passes unit tests (skill: testing/unit_testing)
□ Passes integration tests (skill: testing/integration_testing)
□ Passes security scan (skill: testing/security_testing)
□ Follows global data contract (Section 6)
□ Ledger entry written (skill: core/ledger_system)
□ Memory system updated (skill: memory/memory_system)
□ No SQLite anywhere in codebase
□ Confidence scoring attached to output
□ No fake motivation in any prompt
□ All agents run via asyncio.gather
```

---

## 11. RELATED SKILLS (START WITH THESE AFTER MASTER)

For system bootstrap, read in this order:
1. `core/meta_controller` — Understand the God-agent
2. `core/parallel_execution_engine` — Understand how agents run
3. `core/agent_cluster_architecture` — Understand agent organization
4. `integration/database_schema` — Understand data persistence
5. `integration/gemini_api` — Understand AI backbone
6. `core/ledger_system` — Understand run tracking
7. `deployment/architecture` — Understand where it runs
