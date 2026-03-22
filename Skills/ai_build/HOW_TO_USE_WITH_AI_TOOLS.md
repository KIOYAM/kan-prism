# AMADIS — HOW TO USE THESE FILES WITH AI CODING TOOLS
# ============================================================
# This file tells you EXACTLY how to feed these docs to each
# AI coding tool to get a working build.
# ============================================================

## FILES IN THIS PACKAGE
```
FOR_AI_CODING_TOOL.md          ← Master build instruction (read this first)
agents/
  AGENT_PROMPT_LIBRARY.md      ← All 180 agent prompts + templates
skeleton/
  SKELETON_CODEBASE.md         ← Complete Python code for all files
  AGENT_REGISTRY_AND_CORE.md  ← Registry, selector, synthesizer, simulations
sql/
  schema.sql                   ← Complete PostgreSQL DDL (run this first)
skills/
  [all SKILL.md files]         ← Architecture reference for each module
```

---

## OPTION 1: CURSOR AI
Best tool for this project. Use Project Rules.

### Setup:
1. Open Cursor → New Project → Folder: `amadis/`
2. Go to: Settings → Project Rules → Add Rules
3. Paste the ENTIRE content of `FOR_AI_CODING_TOOL.md` into Project Rules
4. Add to .cursorrules file at project root:
```
Always read AMADIS_BUILD/FOR_AI_CODING_TOOL.md before writing any code.
Never use SQLite. Always use PostgreSQL via asyncpg.
All agents run in parallel via asyncio.gather() — never sequential.
Every run opens and closes a Ledger entry.
Output always includes confidence_score and risk_score.
```

### Build process in Cursor:
```
Step 1: @SKELETON_CODEBASE.md Create all files exactly as specified
Step 2: @schema.sql Run this on PostgreSQL to create all tables
Step 3: @AGENT_PROMPT_LIBRARY.md Implement all agents from this library
Step 4: @AGENT_REGISTRY_AND_CORE.md Implement registry and core systems
Step 5: @skills/integration/gemini_api/SKILL.md Implement Gemini client
Step 6: Test with: POST /analyze {"input": "Should I quit my job?"}
```

### Key Cursor prompts to use:
```
"Read FOR_AI_CODING_TOOL.md and SKELETON_CODEBASE.md, 
 then create all files in the build order specified"

"Read AGENT_PROMPT_LIBRARY.md and create all agent class files in amadis/agents/"

"Read AGENT_REGISTRY_AND_CORE.md and implement amadis/agents/registry.py 
 with all agents registered"

"Implement the full execution flow from meta_controller.py exactly as 
 specified in FOR_AI_CODING_TOOL.md — the 15-step flow must be preserved exactly"
```

---

## OPTION 2: CLAUDE CODE (CLI)
Excellent for this project — deep context, long runs.

### Setup:
```bash
# Install Claude Code
npm install -g @anthropic-ai/claude-code

# Set up project
mkdir amadis && cd amadis
claude-code init

# Load all skill files as context
claude-code add-context AMADIS_BUILD/FOR_AI_CODING_TOOL.md
claude-code add-context AMADIS_BUILD/skeleton/SKELETON_CODEBASE.md
claude-code add-context AMADIS_BUILD/agents/AGENT_PROMPT_LIBRARY.md
```

### Build commands:
```bash
# Full build in one session
claude-code "Read all context files. Build the complete AMADIS system 
             following the exact build order in FOR_AI_CODING_TOOL.md.
             Start with database setup, then core, then agents, then API."

# Per-module builds
claude-code "Read SKELETON_CODEBASE.md and create amadis/utils/gemini_client.py"
claude-code "Read AGENT_PROMPT_LIBRARY.md and create all K-cluster knowledge agents"
claude-code "Read AGENT_REGISTRY_AND_CORE.md and create amadis/core/orchestrator.py"
```

---

## OPTION 3: WINDSURF (Codeium)
Good for rapid iteration.

### Setup:
1. Open Windsurf → Open Folder → `amadis/`
2. In Cascade panel → "Add to context" → all 4 main .md files
3. Use Cascade (not Chat) for multi-file generation

### Build prompts for Cascade:
```
"You are building AMADIS. Read the attached context files.
 Start with: create the complete directory structure, then implement 
 each module in build order from FOR_AI_CODING_TOOL.md"
```

---

## OPTION 4: GITHUB COPILOT WORKSPACE
For teams using GitHub.

### Setup:
1. Create GitHub repo: `amadis`
2. Upload all build files to `AMADIS_BUILD/` folder in repo
3. Open Copilot Workspace → New Task
4. Task: "Build AMADIS system as specified in AMADIS_BUILD/FOR_AI_CODING_TOOL.md"

### Copilot Workspace reads:
- The full repo including all .md files
- Uses them as context for the entire build

---

## OPTION 5: AIDER (Terminal)
Best for complex multi-file generation.

```bash
# Install
pip install aider-chat

# Run with all context files
aider --model claude-3-5-sonnet-20241022 \
      AMADIS_BUILD/FOR_AI_CODING_TOOL.md \
      AMADIS_BUILD/skeleton/SKELETON_CODEBASE.md \
      AMADIS_BUILD/agents/AGENT_PROMPT_LIBRARY.md \
      AMADIS_BUILD/skeleton/AGENT_REGISTRY_AND_CORE.md

# In aider session:
/add AMADIS_BUILD/sql/schema.sql
/ask Build the complete AMADIS system following build order in FOR_AI_CODING_TOOL.md
```

---

## CRITICAL THINGS TO TELL ANY AI TOOL

Always include these constraints in your prompt:
```
CONSTRAINTS (never violate):
1. PostgreSQL ONLY — never SQLite
2. All agents run in parallel via asyncio.gather() — never sequential  
3. Every run opens and closes a Ledger entry
4. Every output includes confidence_score + risk_score (0.0-1.0)
5. Cross-agent debate runs before final synthesis
6. Self-critic loop runs minimum 2 iterations
7. Gemini API uses structured multi-stage prompting
8. Dynamic agent selection (15-40 agents per run)
```

---

## RECOMMENDED BUILD ORDER FOR ANY AI TOOL

Phase 1 — Foundation (Day 1):
```
1. amadis/config.py
2. amadis/utils/logger.py
3. amadis/utils/gemini_client.py
4. amadis/db/connection.py
5. Run sql/schema.sql on PostgreSQL
6. amadis/memory/ledger.py
```

Phase 2 — Agent Engine (Day 2):
```
7. amadis/agents/base_agent.py
8. amadis/agents/cluster_knowledge.py (all 60 agents)
9. amadis/agents/cluster_reasoning.py (all 30 agents)
10. amadis/agents/cluster_risk.py (all 25 agents)
11. amadis/agents/cluster_analysis.py (all 30 agents)
12. amadis/agents/cluster_simulation.py (all 20 agents)
13. amadis/agents/cluster_improvement.py (all 15 agents)
14. amadis/agents/registry.py
```

Phase 3 — Core Engine (Day 3):
```
15. amadis/core/intent_extractor.py
16. amadis/core/agent_selector.py
17. amadis/core/orchestrator.py (PARALLEL EXECUTION)
18. amadis/core/debate_engine.py
19. amadis/core/critic_loop.py
20. amadis/scoring/confidence.py
21. amadis/scoring/risk.py
22. amadis/simulation/time_shift.py
23. amadis/simulation/failure_replay.py
24. amadis/core/synthesizer.py
25. amadis/core/meta_controller.py
```

Phase 4 — API (Day 4):
```
26. amadis/api/routes/health.py
27. amadis/api/routes/analyze.py
28. amadis/api/routes/ledger.py
29. amadis/api/routes/agents.py
30. amadis/main.py
```

Phase 5 — Deploy (Day 5):
```
31. Dockerfile
32. render.yaml / railway.toml
33. Frontend (React/Next.js)
34. HuggingFace Spaces app.py
```

---

## TESTING CHECKLIST
After build, verify these work:

```bash
# 1. Health check
curl http://localhost:8000/health

# 2. Basic analysis
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"input": "Should I quit my job to start a startup?"}'

# Expected response includes:
# - run_id (UUID)
# - agents_used (15-40 agents)
# - confidence_score (0.0-1.0)
# - risk_score (0.0-1.0)
# - final_synthesis (detailed text)
# - time_projections (1yr, 3yr, 5yr)
# - failure_scenarios (list)

# 3. Verify ledger was written
# Check PostgreSQL: SELECT * FROM ledger ORDER BY created_at DESC LIMIT 1;

# 4. Verify parallel execution (should take < 60s for 40 agents)
# Check: processing_time_ms should be < 60000

# 5. Verify debate ran
# Check response: debate_summary should be non-empty

# 6. Verify critic ran
# Check response: critic_iterations should be >= 2
```
