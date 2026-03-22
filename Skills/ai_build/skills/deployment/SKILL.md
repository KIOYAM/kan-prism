---
name: amadis-deployment
description: >
  Combined AMADIS skill for the deployment cluster. Contains all sub-skills
  under this domain in one unified reference file.
---

# AMADIS — DEPLOYMENT CLUSTER (Combined Skill)

---

<!-- ============================================================ -->
<!-- SUB-SKILL: agent_visualization -->
<!-- ============================================================ -->

# SKILL: Agent Visualization
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `deployment/agent_visualization`
**Version:** 1.0.0
**Scope:** Live React Flow Agent Graph — Real-Time Agent Activity, Communication, Debate Animation

---

## CROSS-REFERENCES (Read These Skills First)
- `deployment/frontend_react/SKILL.md` — This component integrates into the React web app
- `core/agent_cluster_architecture/SKILL.md` — Cluster structure defines node groupings
- `core/parallel_execution_engine/SKILL.md` — Parallel execution creates the animation events
- `reasoning/cross_agent_debate/SKILL.md` — Debate produces bidirectional edge animations

---

## PURPOSE

The Agent Visualization is what makes AMADIS **visually unique**. It shows users that this is not a single AI response — it is a network of intelligence actively debating, analyzing, and synthesizing.

Users see:
- Nodes appearing as agents activate
- Edges lighting up as agents communicate
- Nodes pulsing when actively processing
- Debate edges animating bidirectionally
- Final synthesis node glowing when complete

**Technology:** React Flow (`reactflow` package) — the production-grade graph library for React.

---

## FULL COMPONENT

```tsx
// components/AgentGraph/AgentGraph.tsx

"use client";

import React, { useCallback, useEffect, useState, useRef } from "react";
import ReactFlow, {
  Node,
  Edge,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
  BackgroundVariant,
  MarkerType,
  NodeTypes,
} from "reactflow";
import "reactflow/dist/style.css";

// ─────────────────────────────────────────────────────
// TYPES
// ─────────────────────────────────────────────────────

interface AgentNodeData {
  label: string;
  cluster: string;
  status: "idle" | "activating" | "running" | "completed" | "debating" | "synthesizing";
  confidence?: number;
}

interface AgentGraphProps {
  activeAgents: string[];
  completedAgents: string[];
  debatingPairs: [string, string][];
  synthesizing: boolean;
  onComplete?: () => void;
}

// ─────────────────────────────────────────────────────
// CLUSTER COLORS
// ─────────────────────────────────────────────────────

const CLUSTER_COLORS: Record<string, { bg: string; border: string; text: string }> = {
  KNOWLEDGE:   { bg: "#1e3a5f", border: "#2d6cdf", text: "#93c5fd" },
  REASONING:   { bg: "#3b1f5f", border: "#8b5cf6", text: "#c4b5fd" },
  RISK:        { bg: "#5f1f1f", border: "#dc2626", text: "#fca5a5" },
  ANALYSIS:    { bg: "#1f4a2f", border: "#16a34a", text: "#86efac" },
  SIMULATION:  { bg: "#4a3000", border: "#d97706", text: "#fcd34d" },
  IMPROVEMENT: { bg: "#1f3f4a", border: "#0891b2", text: "#67e8f9" },
  META:        { bg: "#2f1f1f", border: "#f59e0b", text: "#fde68a" },
};

// ─────────────────────────────────────────────────────
// CUSTOM NODE
// ─────────────────────────────────────────────────────

function AgentNode({ data }: { data: AgentNodeData }) {
  const colors = CLUSTER_COLORS[data.cluster] || CLUSTER_COLORS.KNOWLEDGE;

  const statusStyles = {
    idle: "opacity-30",
    activating: "opacity-70 animate-pulse",
    running: "opacity-100 shadow-lg",
    completed: "opacity-100",
    debating: "opacity-100 ring-2 ring-yellow-400 animate-pulse",
    synthesizing: "opacity-100 ring-2 ring-white animate-ping",
  };

  return (
    <div
      className={`px-3 py-2 rounded-lg border text-xs font-mono min-w-[120px] text-center transition-all duration-500 ${statusStyles[data.status]}`}
      style={{
        backgroundColor: colors.bg,
        borderColor: colors.border,
        color: colors.text,
        boxShadow: data.status === "running"
          ? `0 0 12px ${colors.border}66`
          : data.status === "synthesizing"
          ? `0 0 24px ${colors.border}`
          : "none"
      }}
    >
      <div className="font-semibold">{data.label}</div>
      <div className="text-xs opacity-60 mt-0.5">{data.cluster}</div>
      {data.confidence !== undefined && (
        <div className="mt-1 text-xs">
          {Math.round(data.confidence * 100)}% conf
        </div>
      )}
      {data.status === "running" && (
        <div className="mt-1 flex justify-center">
          <span className="animate-bounce">⟳</span>
        </div>
      )}
    </div>
  );
}

const nodeTypes: NodeTypes = { agentNode: AgentNode };

// ─────────────────────────────────────────────────────
// PRE-DEFINED LAYOUT: Agent positions by cluster
// ─────────────────────────────────────────────────────

const CLUSTER_LAYOUTS: Record<string, { x: number; y: number }[]> = {
  META:        [{ x: 400, y: 20 }],
  KNOWLEDGE:   [{ x: 50, y: 150 }, { x: 200, y: 150 }, { x: 350, y: 150 }, { x: 500, y: 150 }, { x: 650, y: 150 }],
  REASONING:   [{ x: 100, y: 320 }, { x: 300, y: 320 }, { x: 500, y: 320 }, { x: 700, y: 320 }],
  RISK:        [{ x: 150, y: 490 }, { x: 400, y: 490 }, { x: 650, y: 490 }],
  ANALYSIS:    [{ x: 100, y: 650 }, { x: 350, y: 650 }, { x: 600, y: 650 }],
  SIMULATION:  [{ x: 200, y: 800 }, { x: 500, y: 800 }],
  IMPROVEMENT: [{ x: 300, y: 940 }, { x: 550, y: 940 }],
};

function getNodePosition(cluster: string, index: number): { x: number; y: number } {
  const positions = CLUSTER_LAYOUTS[cluster];
  if (positions && index < positions.length) {
    return positions[index];
  }
  // Auto-layout overflow agents
  return { x: 100 + (index % 6) * 150, y: 100 + Math.floor(index / 6) * 120 };
}

// ─────────────────────────────────────────────────────
// MAIN COMPONENT
// ─────────────────────────────────────────────────────

export default function AgentGraph({
  activeAgents,
  completedAgents,
  debatingPairs,
  synthesizing,
  onComplete,
}: AgentGraphProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const clusterCounters = useRef<Record<string, number>>({});

  // Build or update nodes as agents change state
  useEffect(() => {
    setNodes((currentNodes) => {
      const existingIds = new Set(currentNodes.map((n) => n.id));
      const newNodes = [...currentNodes];

      // Add new active agents
      for (const agentId of activeAgents) {
        if (!existingIds.has(agentId)) {
          const parts = agentId.split("_");
          const cluster = parts[0]?.toUpperCase() || "KNOWLEDGE";
          const count = (clusterCounters.current[cluster] || 0);
          clusterCounters.current[cluster] = count + 1;

          const pos = getNodePosition(cluster, count);
          newNodes.push({
            id: agentId,
            type: "agentNode",
            position: pos,
            data: {
              label: agentId.replace(/_/g, " "),
              cluster,
              status: "activating",
            } as AgentNodeData,
          });
          existingIds.add(agentId);
        }
      }

      // Update statuses
      return newNodes.map((node) => {
        let status: AgentNodeData["status"] = "idle";
        if (completedAgents.includes(node.id)) {
          status = synthesizing ? "completed" : "completed";
        } else if (activeAgents.includes(node.id)) {
          const isDebating = debatingPairs.some(([a, b]) => a === node.id || b === node.id);
          status = isDebating ? "debating" : "running";
        }
        if (synthesizing && node.id === "meta_synthesizer") {
          status = "synthesizing";
        }
        return { ...node, data: { ...node.data, status } };
      });
    });
  }, [activeAgents, completedAgents, debatingPairs, synthesizing]);

  // Build debate edges
  useEffect(() => {
    const debateEdges: Edge[] = debatingPairs.map(([a, b], i) => ({
      id: `debate-${a}-${b}-${i}`,
      source: a,
      target: b,
      animated: true,
      style: { stroke: "#f59e0b", strokeWidth: 2 },
      markerEnd: { type: MarkerType.Arrow, color: "#f59e0b" },
      markerStart: { type: MarkerType.Arrow, color: "#f59e0b" },
      label: "debating",
      labelStyle: { fill: "#f59e0b", fontSize: 10 },
    }));

    // Build communication edges (meta to active agents)
    const commEdges: Edge[] = activeAgents.slice(0, 10).map((agentId, i) => ({
      id: `comm-meta-${agentId}`,
      source: "meta_controller",
      target: agentId,
      animated: true,
      style: { stroke: "#6366f1", strokeWidth: 1, strokeDasharray: "4 2" },
    }));

    setEdges([...commEdges, ...debateEdges]);
  }, [debatingPairs, activeAgents]);

  return (
    <div className="w-full h-[600px] bg-gray-950 rounded-2xl border border-gray-800 overflow-hidden">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: 0.2 }}
        minZoom={0.3}
        maxZoom={2}
        attributionPosition="bottom-left"
      >
        <Background
          variant={BackgroundVariant.Dots}
          gap={20}
          size={1}
          color="#374151"
        />
        <Controls className="bg-gray-900 border-gray-700" />
        <MiniMap
          style={{ backgroundColor: "#111827", border: "1px solid #374151" }}
          nodeColor={(node) => {
            const colors = CLUSTER_COLORS[(node.data as AgentNodeData).cluster];
            return colors?.border || "#4b5563";
          }}
        />
      </ReactFlow>

      {/* Legend */}
      <div className="absolute bottom-4 right-4 bg-gray-900 border border-gray-700 rounded-xl p-3">
        <p className="text-gray-400 text-xs font-semibold mb-2">Clusters</p>
        {Object.entries(CLUSTER_COLORS).map(([name, colors]) => (
          <div key={name} className="flex items-center gap-2 mb-1">
            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: colors.border }} />
            <span className="text-xs text-gray-400">{name}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
```

---

## INTEGRATION INTO RESULT PAGE

```tsx
// app/analyze/page.tsx (relevant section)

import AgentGraph from "@/components/AgentGraph/AgentGraph";

// During analysis, emit events from backend via WebSocket or SSE
// For polling version:

const [graphState, setGraphState] = useState({
  activeAgents: [],
  completedAgents: [],
  debatingPairs: [],
  synthesizing: false
});

// Update graph state from result
useEffect(() => {
  if (result) {
    setGraphState({
      activeAgents: result.agents_used,
      completedAgents: result.agents_used,
      debatingPairs: [],
      synthesizing: false
    });
  }
}, [result]);

// In JSX:
<AgentGraph
  activeAgents={graphState.activeAgents}
  completedAgents={graphState.completedAgents}
  debatingPairs={graphState.debatingPairs}
  synthesizing={graphState.synthesizing}
/>
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| React Flow only | Do not replace with D3.js or canvas-based solutions |
| Custom node type | Always use `agentNode` type — never default React Flow nodes |
| Cluster color mapping | Every cluster must have a defined color; never use default grey |
| Debate edges bidirectional | Both `markerEnd` and `markerStart` required for debate edges |
| `fitView` always on | Users must always see all active agents without manual zoom |

---

## RELATED SKILLS

- `deployment/frontend_react/SKILL.md` — this component lives inside the React app
- `core/agent_cluster_architecture/SKILL.md` — cluster definitions used for node coloring
- `reasoning/cross_agent_debate/SKILL.md` — debate events drive bidirectional edge animations

---

<!-- ============================================================ -->
<!-- SUB-SKILL: architecture -->
<!-- ============================================================ -->

# SKILL: Deployment Architecture
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `deployment/architecture`
**Version:** 1.0.0
**Scope:** Full Multi-Platform Deployment Architecture — ONE Backend, MULTIPLE Entry Points

---

## CROSS-REFERENCES (Read These Skills First)
- `deployment/backend_fastapi/SKILL.md` — FastAPI backend implementation
- `deployment/frontend_react/SKILL.md` — React web app frontend
- `deployment/huggingface_spaces/SKILL.md` — HuggingFace Spaces demo
- `deployment/chrome_extension/SKILL.md` — Chrome Extension entry point
- `deployment/agent_visualization/SKILL.md` — Live agent graph in React frontend
- `integration/database_schema/SKILL.md` — PostgreSQL hosted on Supabase/Render

---

## ARCHITECTURE PRINCIPLE

**One backend. Multiple entry points. No compromise.**

The AMADIS backend is a single FastAPI application. Every frontend — web app, HuggingFace demo, Chrome Extension, and public API — connects to this one backend. There is no separate "demo" backend, no lite version, no simplified API. Every entry point runs the full production system.

```
┌─────────────────────────────────────────────────────────┐
│                    ENTRY POINTS                          │
├──────────────┬──────────────┬─────────────┬─────────────┤
│   React      │  HuggingFace │   Chrome    │  Public     │
│   Web App    │    Spaces    │  Extension  │    API      │
│  (Vercel)    │  (HF Spaces) │  (Browser)  │  (Direct)   │
└──────┬───────┴──────┬───────┴──────┬──────┴──────┬──────┘
       │              │              │             │
       └──────────────┴──────────────┴─────────────┘
                              │
                    ┌─────────▼──────────┐
                    │   FastAPI Backend   │
                    │  (Render/Railway)   │
                    │                    │
                    │  ┌──────────────┐  │
                    │  │ Agent Engine │  │
                    │  │ (AsyncIO)    │  │
                    │  └──────────────┘  │
                    │  ┌──────────────┐  │
                    │  │ Gemini API   │  │
                    │  └──────────────┘  │
                    │  ┌──────────────┐  │
                    │  │  Memory Sys  │  │
                    │  └──────────────┘  │
                    └─────────┬──────────┘
                              │
                    ┌─────────▼──────────┐
                    │    PostgreSQL DB    │
                    │  (Supabase Free)   │
                    └────────────────────┘
```

---

## HOSTING PLATFORM MAP

| Component | Platform | Cost | Tier |
|-----------|----------|------|------|
| FastAPI Backend | Render.com | Free | 512MB RAM, 0.1 CPU |
| PostgreSQL DB | Supabase | Free | 500MB, 2 projects |
| React Frontend | Vercel | Free | Unlimited static |
| HuggingFace Demo | HuggingFace Spaces | Free | CPU basic |
| Chrome Extension | Chrome Web Store | $5 one-time | Developer account |
| Public API | Same as backend | Free | Rate limited |

**Backup hosting for backend:** Railway.app (free $5/month credit)

---

## ENVIRONMENT CONFIGURATION

```bash
# .env.production (backend)
# ─────────────────────────────────────────────
# AI
GEMINI_API_KEY=your_gemini_api_key

# Database (Supabase)
DATABASE_URL=postgresql://postgres:[password]@db.[project].supabase.co:5432/postgres
DATABASE_POOL_MIN=3
DATABASE_POOL_MAX=10

# Application
APP_ENV=production
SECRET_KEY=your_secret_key_here_minimum_32_chars
CORS_ORIGINS=["https://amadis.vercel.app","chrome-extension://your_ext_id","https://huggingface.co"]
API_RATE_LIMIT_PER_MINUTE=30
MAX_PARALLEL_AGENTS=40

# Logging
LOG_LEVEL=INFO
SENTRY_DSN=optional_sentry_dsn
```

```bash
# .env.frontend (Vercel)
NEXT_PUBLIC_API_URL=https://amadis-backend.onrender.com
NEXT_PUBLIC_APP_VERSION=1.0.0
```

---

## CORS STRATEGY

Because multiple origins (Vercel, HuggingFace, Chrome Extension) all hit the same backend, CORS must be configured precisely:

```python
# amadis/backend/cors_config.py

import os
from fastapi.middleware.cors import CORSMiddleware

def configure_cors(app):
    allowed_origins = os.environ.get("CORS_ORIGINS", "[]")
    origins = json.loads(allowed_origins)

    # Always include localhost for development
    if os.environ.get("APP_ENV") != "production":
        origins += ["http://localhost:3000", "http://localhost:8000"]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Source"],
        max_age=3600,
    )
```

---

## REQUEST ROUTING BY SOURCE

Each request carries an `X-Source` header identifying which entry point it came from. This enables source-specific behavior (e.g., shorter responses for Chrome Extension, full visualizations for web):

```python
# amadis/backend/source_middleware.py

from fastapi import Request

class SourceMiddleware:
    """
    Identifies request source and adjusts response verbosity.
    Sources: 'web', 'chrome_ext', 'huggingface', 'api'
    """

    SOURCE_CONFIG = {
        "web": {"max_agents": 40, "include_visualization": True, "response_format": "full"},
        "chrome_ext": {"max_agents": 20, "include_visualization": False, "response_format": "compact"},
        "huggingface": {"max_agents": 15, "include_visualization": False, "response_format": "full"},
        "api": {"max_agents": 40, "include_visualization": False, "response_format": "json"},
    }

    async def __call__(self, request: Request, call_next):
        source = request.headers.get("X-Source", "api")
        config = self.SOURCE_CONFIG.get(source, self.SOURCE_CONFIG["api"])
        request.state.source = source
        request.state.source_config = config
        response = await call_next(request)
        return response
```

---

## COLD START MITIGATION (Free Tier)

Render free tier spins down after 15 minutes of inactivity. First request after spin-down takes 30–60 seconds. Strategy:

```python
# amadis/backend/keep_alive.py
# This runs as a background task on HuggingFace Spaces (always-on)

import asyncio
import aiohttp

BACKEND_URL = "https://amadis-backend.onrender.com"

async def keep_alive_ping():
    """Ping backend every 10 minutes to prevent cold starts."""
    while True:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{BACKEND_URL}/health") as resp:
                    pass
        except:
            pass
        await asyncio.sleep(600)  # 10 minutes
```

---

## DEPLOYMENT SEQUENCE

```
Step 1: Database (Supabase)
   → Create project at supabase.com
   → Run schema DDL from integration/database_schema/SKILL.md
   → Copy DATABASE_URL

Step 2: Backend (Render)
   → Connect GitHub repo to Render
   → Set environment variables
   → Deploy from main branch
   → Verify /health endpoint

Step 3: Frontend (Vercel)
   → Connect GitHub repo to Vercel
   → Set NEXT_PUBLIC_API_URL to Render URL
   → Deploy

Step 4: HuggingFace Spaces
   → Create Space with Gradio SDK
   → Add backend URL as Space secret
   → Deploy Gradio interface

Step 5: Chrome Extension
   → Update manifest.json with backend URL
   → Pack extension
   → Upload to Chrome Web Store
```

---

## HEALTH CHECK ENDPOINT

```python
# Required at /health — all monitoring pings this
@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "db": await check_db_health(),
        "agents_registered": await count_active_agents()
    }
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| Single backend | No separate demo/lite backend ever |
| CORS explicit | Never use `allow_origins=["*"]` in production |
| Source header required | All clients must send `X-Source` header |
| Health endpoint | `/health` must always respond; it prevents cold starts |
| Secrets in env vars | API keys never in code or git |
| HTTPS only | All production URLs are HTTPS |

---

## RELATED SKILLS

- `deployment/backend_fastapi/SKILL.md` — full FastAPI application setup
- `deployment/frontend_react/SKILL.md` — React web app connecting to this backend
- `deployment/huggingface_spaces/SKILL.md` — HuggingFace Spaces configuration
- `deployment/chrome_extension/SKILL.md` — Chrome Extension configuration

---

<!-- ============================================================ -->
<!-- SUB-SKILL: backend_fastapi -->
<!-- ============================================================ -->

# SKILL: Backend FastAPI
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `deployment/backend_fastapi`
**Version:** 1.0.0
**Scope:** Production-Grade FastAPI Backend — Full Application Structure, Routes, Middleware

---

## CROSS-REFERENCES (Read These Skills First)
- `deployment/architecture/SKILL.md` — Overall deployment topology
- `core/meta_controller/SKILL.md` — Meta Controller is instantiated and called from here
- `core/parallel_execution_engine/SKILL.md` — Async execution engine runs here
- `integration/database_schema/SKILL.md` — DB tables used by all routes
- `integration/gemini_api/SKILL.md` — Gemini client initialized at startup
- `memory/memory_system/SKILL.md` — Memory Manager initialized at startup
- `core/ledger_system/SKILL.md` — Ledger initialized at startup

---

## PROJECT STRUCTURE

```
amadis-backend/
├── amadis/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app entry point
│   ├── config.py                  # Settings from environment
│   ├── dependencies.py            # FastAPI dependency injection
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── analyze.py         # POST /analyze — main endpoint
│   │   │   ├── sessions.py        # GET /sessions — history
│   │   │   ├── agents.py          # GET /agents — agent registry
│   │   │   ├── feedback.py        # POST /feedback — user rating
│   │   │   ├── ledger.py          # GET /ledger — audit trail
│   │   │   └── health.py          # GET /health
│   │   └── middleware/
│   │       ├── source.py          # X-Source header processing
│   │       ├── rate_limit.py      # Per-IP rate limiting
│   │       └── logging.py         # Request/response logging
│   │
│   ├── core/
│   │   ├── meta_controller.py
│   │   ├── parallel_execution_engine.py
│   │   ├── intent_context_extraction.py
│   │   ├── dynamic_agent_generation.py
│   │   ├── agent_cluster_architecture.py
│   │   └── ledger_system.py
│   │
│   ├── reasoning/
│   │   ├── multi_layer_reasoning_pipeline.py
│   │   ├── cross_agent_debate.py
│   │   ├── self_critic_loop.py
│   │   ├── multi_perspective_engine.py
│   │   └── context_expansion_engine.py
│   │
│   ├── simulation/
│   │   ├── time_shift_simulation.py
│   │   └── failure_replay_engine.py
│   │
│   ├── analysis/
│   │   ├── confidence_scoring.py
│   │   ├── risk_analysis_agent.py
│   │   └── knowledge_gap_detection.py
│   │
│   ├── memory/
│   │   ├── memory_manager.py
│   │   ├── agent_evolution_system.py
│   │   └── meta_learning_system.py
│   │
│   ├── integration/
│   │   ├── gemini_client.py
│   │   └── prompt_engine.py
│   │
│   └── db/
│       ├── pool.py                # asyncpg connection pool
│       └── migrations.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── security/
│
├── requirements.txt
├── Dockerfile
├── render.yaml
└── .env.example
```

---

## MAIN APPLICATION

```python
# amadis/main.py

import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware

from amadis.config import settings
from amadis.db.pool import create_db_pool
from amadis.db.migrations import run_migrations
from amadis.integration.gemini_client import GeminiClient
from amadis.memory.memory_manager import MemoryManager
from amadis.core.ledger_system import LedgerSystem
from amadis.core.meta_controller import MetaController
from amadis.memory.agent_evolution_system import AgentEvolutionSystem
from amadis.memory.meta_learning_system import MetaLearningSystem
from amadis.api.routes import analyze, sessions, agents, feedback, ledger, health
from amadis.api.middleware.source import SourceMiddleware
from amadis.api.middleware.rate_limit import RateLimitMiddleware
from amadis.api.middleware.logging import LoggingMiddleware
from amadis.deployment.architecture import configure_cors

logger = logging.getLogger(__name__)

# Global state container
class AppState:
    db_pool = None
    gemini_client = None
    memory_manager = None
    ledger_system = None
    meta_controller = None
    evolution_system = None
    meta_learning = None


state = AppState()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle."""
    logger.info("AMADIS Backend starting up...")

    # 1. Database pool
    state.db_pool = await create_db_pool(settings.DATABASE_URL)
    await run_migrations(state.db_pool)
    logger.info("Database pool created and migrations applied")

    # 2. Core services
    state.gemini_client = GeminiClient(settings.GEMINI_API_KEY)
    state.memory_manager = MemoryManager(state.db_pool)
    state.ledger_system = LedgerSystem(state.db_pool)

    # 3. Intelligence services
    state.evolution_system = AgentEvolutionSystem(
        state.memory_manager,
        state.gemini_client,
        state.ledger_system,
        state.db_pool
    )
    state.meta_learning = MetaLearningSystem(
        state.memory_manager,
        state.evolution_system,
        None,  # meta_controller — set after creation
        state.ledger_system,
        state.db_pool
    )
    state.meta_controller = MetaController(
        state.memory_manager,
        state.gemini_client,
        state.ledger_system,
        state.db_pool
    )
    state.meta_learning.meta_controller = state.meta_controller

    # 4. Ledger entry: system started
    await state.ledger_system.write({
        "event": "SYSTEM_STARTUP",
        "version": "1.0.0",
        "database_connected": True,
        "gemini_ready": True
    })

    logger.info("AMADIS Backend fully initialized. Ready to serve.")

    yield  # Application runs here

    # Shutdown
    logger.info("AMADIS Backend shutting down...")
    await state.gemini_client.close()
    await state.db_pool.close()
    await state.ledger_system.write({
        "event": "SYSTEM_SHUTDOWN",
        "graceful": True
    })


app = FastAPI(
    title="AMADIS — Autonomous Multi-Agent Decision Intelligence System",
    version="1.0.0",
    description="Production-grade multi-agent AI decision engine",
    lifespan=lifespan,
    docs_url="/docs" if settings.APP_ENV != "production" else None,
    redoc_url=None
)

# Middleware (order matters — applied in reverse)
configure_cors(app)
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.middleware("http")(LoggingMiddleware())
app.middleware("http")(RateLimitMiddleware(requests_per_minute=settings.API_RATE_LIMIT))
app.middleware("http")(SourceMiddleware())

# Routes
app.include_router(health.router, tags=["health"])
app.include_router(analyze.router, prefix="/api/v1", tags=["analysis"])
app.include_router(sessions.router, prefix="/api/v1", tags=["sessions"])
app.include_router(agents.router, prefix="/api/v1", tags=["agents"])
app.include_router(feedback.router, prefix="/api/v1", tags=["feedback"])
app.include_router(ledger.router, prefix="/api/v1", tags=["ledger"])
```

---

## MAIN ANALYZE ENDPOINT

```python
# amadis/api/routes/analyze.py

import uuid
import time
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict

router = APIRouter()


class AnalyzeRequest(BaseModel):
    user_input: str = Field(..., min_length=10, max_length=5000)
    user_id: Optional[str] = None
    context: Optional[Dict] = None
    session_preferences: Optional[Dict] = None


class AnalyzeResponse(BaseModel):
    session_id: str
    executive_summary: str
    recommended_path: Dict
    alternative_paths: list
    risks: list
    time_simulations: Optional[Dict]
    failure_scenarios: Optional[Dict]
    confidence_score: float
    risk_score: float
    feasibility_score: float
    agents_used: list
    execution_time_ms: int
    knowledge_gaps: list
    debate_summary: Optional[str]


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(request: Request, body: AnalyzeRequest):
    """
    Core AMADIS analysis endpoint.
    Accepts any user query, runs full multi-agent pipeline,
    returns comprehensive decision intelligence output.
    """
    session_id = str(uuid.uuid4())
    start_time = time.time()
    source_config = request.state.source_config

    # Create session record
    async with request.app.state.db_pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO sessions (id, user_id, source) VALUES ($1::uuid, $2::uuid, $3)",
            uuid.UUID(session_id),
            uuid.UUID(body.user_id) if body.user_id else None,
            request.state.source
        )

    try:
        # Run full AMADIS pipeline via Meta Controller
        result = await request.app.state.meta_controller.run(
            session_id=session_id,
            user_input=body.user_input,
            user_id=body.user_id,
            max_agents=source_config["max_agents"],
            response_format=source_config["response_format"]
        )

        execution_time = int((time.time() - start_time) * 1000)

        # Update session as completed
        async with request.app.state.db_pool.acquire() as conn:
            await conn.execute(
                "UPDATE sessions SET status = 'completed', completed_at = NOW(), duration_ms = $1 WHERE id = $2::uuid",
                execution_time, uuid.UUID(session_id)
            )

        return AnalyzeResponse(
            session_id=session_id,
            execution_time_ms=execution_time,
            **result
        )

    except Exception as e:
        # Update session as failed
        async with request.app.state.db_pool.acquire() as conn:
            await conn.execute(
                "UPDATE sessions SET status = 'failed', error_message = $1 WHERE id = $2::uuid",
                str(e), uuid.UUID(session_id)
            )
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
```

---

## DEPENDENCY INJECTION

```python
# amadis/dependencies.py

from fastapi import Request
from amadis.core.meta_controller import MetaController
from amadis.memory.memory_manager import MemoryManager
from amadis.core.ledger_system import LedgerSystem
from amadis.integration.gemini_client import GeminiClient

def get_meta_controller(request: Request) -> MetaController:
    return request.app.state.meta_controller

def get_memory(request: Request) -> MemoryManager:
    return request.app.state.memory_manager

def get_ledger(request: Request) -> LedgerSystem:
    return request.app.state.ledger_system

def get_gemini(request: Request) -> GeminiClient:
    return request.app.state.gemini_client
```

---

## REQUIREMENTS.TXT

```
fastapi==0.111.0
uvicorn[standard]==0.29.0
asyncpg==0.29.0
aiohttp==3.9.5
pydantic==2.7.1
pydantic-settings==2.2.1
python-multipart==0.0.9
python-jose[cryptography]==3.3.0
slowapi==0.1.9
structlog==24.1.0
sentry-sdk[fastapi]==1.45.0
```

---

## RENDER.YAML (DEPLOYMENT CONFIG)

```yaml
services:
  - type: web
    name: amadis-backend
    env: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn amadis.main:app --host 0.0.0.0 --port $PORT --workers 1
    envVars:
      - key: APP_ENV
        value: production
      - key: GEMINI_API_KEY
        sync: false
      - key: DATABASE_URL
        sync: false
      - key: SECRET_KEY
        sync: false
      - key: CORS_ORIGINS
        value: '["https://amadis.vercel.app"]'
    healthCheckPath: /health
    autoDeploy: true
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| Single worker on free tier | Render free = 1 worker; AsyncIO handles concurrency |
| Lifespan for all init | Never initialize services outside lifespan context |
| Always update session status | Every session must be marked completed or failed |
| Rate limit all endpoints | No endpoint is rate-limit-exempt in production |
| Docs off in production | `/docs` endpoint disabled in production |
| Health endpoint unprotected | `/health` must not require authentication |

---

## RELATED SKILLS

- `deployment/architecture/SKILL.md` — overall deployment map
- `core/meta_controller/SKILL.md` — the engine called from the analyze endpoint
- `testing/integration_testing/SKILL.md` — tests for all these routes
- `testing/security_testing/SKILL.md` — security tests for API endpoints

---

<!-- ============================================================ -->
<!-- SUB-SKILL: chrome_extension -->
<!-- ============================================================ -->

# SKILL: Chrome Extension
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `deployment/chrome_extension`
**Version:** 1.0.0
**Scope:** Chrome Extension — Popup UI, Background Service Worker, Content Script

---

## CROSS-REFERENCES (Read These Skills First)
- `deployment/architecture/SKILL.md` — Extension sends requests to same backend
- `deployment/backend_fastapi/SKILL.md` — API contract being called

---

## PURPOSE

The Chrome Extension brings AMADIS to **any webpage, any context**. The user is browsing a job listing, a business plan article, or a college ranking page — they select text or click the extension icon, and AMADIS analyzes it immediately in a side popup. No context switching. No tab changes.

---

## EXTENSION STRUCTURE

```
amadis-extension/
├── manifest.json
├── popup/
│   ├── popup.html
│   ├── popup.js
│   └── popup.css
├── background/
│   └── service_worker.js
├── content/
│   └── content_script.js
└── icons/
    ├── icon16.png
    ├── icon48.png
    └── icon128.png
```

---

## MANIFEST.JSON (V3)

```json
{
  "manifest_version": 3,
  "name": "AMADIS — AI Decision Intelligence",
  "version": "1.0.0",
  "description": "Multi-agent AI analysis for any decision. Career, business, education — analyzed deeply.",
  "permissions": [
    "storage",
    "activeTab",
    "contextMenus"
  ],
  "host_permissions": [
    "https://amadis-backend.onrender.com/*"
  ],
  "background": {
    "service_worker": "background/service_worker.js"
  },
  "content_scripts": [
    {
      "matches": ["<all_urls>"],
      "js": ["content/content_script.js"]
    }
  ],
  "action": {
    "default_popup": "popup/popup.html",
    "default_icon": {
      "16": "icons/icon16.png",
      "48": "icons/icon48.png",
      "128": "icons/icon128.png"
    }
  },
  "icons": {
    "16": "icons/icon16.png",
    "48": "icons/icon48.png",
    "128": "icons/icon128.png"
  }
}
```

---

## POPUP HTML

```html
<!-- popup/popup.html -->
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>AMADIS</title>
  <link rel="stylesheet" href="popup.css">
</head>
<body>
  <div id="app">
    <header class="header">
      <span class="logo">🧠 AMADIS</span>
      <span class="subtitle">Decision Intelligence</span>
    </header>

    <div id="input-view">
      <textarea
        id="query-input"
        placeholder="Describe your decision or paste text to analyze..."
        rows="5"
      ></textarea>
      <div class="selected-text-info" id="selected-info" style="display:none">
        <span class="chip">📎 Selected text loaded</span>
      </div>
      <button id="analyze-btn" class="btn-primary">
        Analyze with AMADIS
      </button>
    </div>

    <div id="loading-view" style="display:none">
      <div class="spinner"></div>
      <p id="loading-stage">Extracting intent...</p>
    </div>

    <div id="result-view" style="display:none">
      <div class="scores-row">
        <div class="score-pill confidence" id="conf-pill"></div>
        <div class="score-pill risk" id="risk-pill"></div>
        <div class="score-pill feasibility" id="feas-pill"></div>
      </div>
      <div class="summary-box" id="summary-text"></div>
      <div class="section">
        <div class="section-header">📋 First Steps</div>
        <div id="first-steps"></div>
      </div>
      <div class="section">
        <div class="section-header">⚠️ Key Risks</div>
        <div id="key-risks"></div>
      </div>
      <button id="view-full-btn" class="btn-secondary">View Full Analysis</button>
      <button id="new-query-btn" class="btn-ghost">New Query</button>
    </div>

    <div id="error-view" style="display:none">
      <p class="error-text" id="error-msg"></p>
      <button id="retry-btn" class="btn-ghost">Try Again</button>
    </div>
  </div>
  <script src="popup.js"></script>
</body>
</html>
```

---

## POPUP JAVASCRIPT

```javascript
// popup/popup.js

const BACKEND_URL = "https://amadis-backend.onrender.com";
const LOADING_STAGES = [
  "Extracting intent...",
  "Activating agents...",
  "Running parallel analysis...",
  "Cross-agent debate...",
  "Synthesizing output...",
];

let currentResult = null;
let stageInterval = null;

// ── DOM ELEMENTS ──────────────────────────────────────
const views = {
  input: document.getElementById("input-view"),
  loading: document.getElementById("loading-view"),
  result: document.getElementById("result-view"),
  error: document.getElementById("error-view"),
};

function showView(name) {
  Object.values(views).forEach(v => v.style.display = "none");
  views[name].style.display = "block";
}

// ── ON LOAD: Check for selected text from content script ──
document.addEventListener("DOMContentLoaded", async () => {
  const { selectedText } = await chrome.storage.session.get("selectedText");
  if (selectedText) {
    document.getElementById("query-input").value = selectedText;
    document.getElementById("selected-info").style.display = "block";
    await chrome.storage.session.remove("selectedText");
  }
});

// ── ANALYZE ──────────────────────────────────────────
document.getElementById("analyze-btn").addEventListener("click", async () => {
  const input = document.getElementById("query-input").value.trim();
  if (input.length < 10) {
    showError("Please provide more detail.");
    return;
  }
  await runAnalysis(input);
});

async function runAnalysis(userInput) {
  showView("loading");

  let stageIdx = 0;
  const stageEl = document.getElementById("loading-stage");
  stageEl.textContent = LOADING_STAGES[0];
  stageInterval = setInterval(() => {
    stageIdx = (stageIdx + 1) % LOADING_STAGES.length;
    stageEl.textContent = LOADING_STAGES[stageIdx];
  }, 2500);

  try {
    const response = await fetch(`${BACKEND_URL}/api/v1/analyze`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Source": "chrome_ext"
      },
      body: JSON.stringify({ user_input: userInput }),
      signal: AbortSignal.timeout(300000) // 5 min timeout
    });

    clearInterval(stageInterval);

    if (!response.ok) {
      const err = await response.json().catch(() => ({ detail: "Unknown error" }));
      throw new Error(err.detail);
    }

    const data = await response.json();
    currentResult = data;
    displayResult(data);

  } catch (err) {
    clearInterval(stageInterval);
    showError(err.message || "Analysis failed. Please try again.");
  }
}

function displayResult(data) {
  // Scores
  document.getElementById("conf-pill").textContent =
    `Confidence: ${Math.round(data.confidence_score * 100)}%`;
  document.getElementById("risk-pill").textContent =
    `Risk: ${Math.round(data.risk_score * 100)}%`;
  document.getElementById("feas-pill").textContent =
    `Feasibility: ${Math.round(data.feasibility_score * 100)}%`;

  // Summary
  document.getElementById("summary-text").textContent = data.executive_summary;

  // First 3 steps
  const steps = (data.recommended_path?.steps || []).slice(0, 3);
  document.getElementById("first-steps").innerHTML = steps
    .map(s => `<div class="step-item"><strong>Step ${s.step}:</strong> ${s.action} <span class="timeline">${s.timeline}</span></div>`)
    .join("");

  // Top 2 risks
  const risks = (data.risks || []).slice(0, 2);
  document.getElementById("key-risks").innerHTML = risks
    .map(r => `<div class="risk-item risk-${r.impact}">⚠️ ${r.risk}</div>`)
    .join("");

  showView("result");
}

// ── VIEW FULL ANALYSIS IN NEW TAB ────────────────────
document.getElementById("view-full-btn")?.addEventListener("click", () => {
  if (currentResult) {
    chrome.storage.session.set({ amadisResult: currentResult });
    chrome.tabs.create({ url: `${BACKEND_URL.replace("/api", "")}/result?session=${currentResult.session_id}` });
  }
});

// ── RESET ─────────────────────────────────────────────
document.getElementById("new-query-btn")?.addEventListener("click", () => {
  document.getElementById("query-input").value = "";
  currentResult = null;
  showView("input");
});

document.getElementById("retry-btn")?.addEventListener("click", () => {
  showView("input");
});

function showError(msg) {
  document.getElementById("error-msg").textContent = msg;
  showView("error");
}
```

---

## CONTENT SCRIPT

```javascript
// content/content_script.js
// Captures selected text when user right-clicks → "Analyze with AMADIS"

document.addEventListener("mouseup", () => {
  const selected = window.getSelection()?.toString().trim();
  if (selected && selected.length > 10) {
    chrome.storage.session.set({ selectedText: selected });
  }
});
```

---

## SERVICE WORKER

```javascript
// background/service_worker.js

// Context menu — right-click on selected text
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "amadis-analyze",
    title: "Analyze with AMADIS 🧠",
    contexts: ["selection"]
  });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId === "amadis-analyze" && info.selectionText) {
    await chrome.storage.session.set({ selectedText: info.selectionText });
    chrome.action.openPopup();
  }
});
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| `X-Source: chrome_ext` | Must always send; backend adjusts response accordingly |
| Manifest V3 required | Chrome only accepts MV3 for new extensions |
| `host_permissions` explicit | Only allow the backend domain |
| 300s timeout | Deep analysis needs time; never set shorter |
| No inline scripts | Chrome MV3 blocks inline `onclick` — use addEventListener |

---

## RELATED SKILLS

- `deployment/architecture/SKILL.md` — backend URL config
- `deployment/backend_fastapi/SKILL.md` — the API being called

---

<!-- ============================================================ -->
<!-- SUB-SKILL: frontend_react -->
<!-- ============================================================ -->

# SKILL: Frontend React
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `deployment/frontend_react`
**Version:** 1.0.0
**Scope:** Production React/Next.js Web Application — Full UI, State, API Integration

---

## CROSS-REFERENCES (Read These Skills First)
- `deployment/architecture/SKILL.md` — Backend URL configuration
- `deployment/agent_visualization/SKILL.md` — React Flow agent graph integrated here
- `deployment/backend_fastapi/SKILL.md` — API contract this frontend consumes

---

## PROJECT STRUCTURE

```
amadis-frontend/
├── app/
│   ├── layout.tsx
│   ├── page.tsx                   # Landing / input page
│   ├── analyze/
│   │   └── page.tsx               # Analysis results page
│   ├── history/
│   │   └── page.tsx               # Past sessions
│   └── agents/
│       └── page.tsx               # Agent registry visualization
│
├── components/
│   ├── InputPanel/
│   │   ├── InputPanel.tsx          # Main user input form
│   │   └── InputPanel.css
│   ├── ResultPanel/
│   │   ├── ResultPanel.tsx         # Full analysis output display
│   │   ├── ConfidenceBar.tsx       # Visual confidence/risk bars
│   │   └── TimelineView.tsx        # Step-by-step timeline
│   ├── AgentGraph/
│   │   └── AgentGraph.tsx          # React Flow visualization
│   ├── DebateView/
│   │   └── DebateView.tsx          # Cross-agent debate transcript
│   └── shared/
│       ├── LoadingState.tsx        # Animated loading with agent names
│       └── ErrorBoundary.tsx
│
├── lib/
│   ├── api.ts                     # API client
│   ├── types.ts                   # TypeScript interfaces
│   └── store.ts                   # Zustand state store
│
├── styles/
│   └── globals.css
│
├── next.config.js
├── tailwind.config.js
└── package.json
```

---

## API CLIENT

```typescript
// lib/api.ts

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface AnalyzeRequest {
  user_input: string;
  user_id?: string;
  context?: Record<string, unknown>;
}

export interface AnalyzeResponse {
  session_id: string;
  executive_summary: string;
  recommended_path: {
    steps: { step: number; action: string; timeline: string; success_metric: string }[];
    total_timeline: string;
    first_action_today: string;
  };
  alternative_paths: { path: string; pros: string[]; cons: string[] }[];
  risks: { risk: string; probability: string; impact: string; mitigation: string }[];
  time_simulations: Record<string, unknown>;
  failure_scenarios: Record<string, unknown>;
  confidence_score: number;
  risk_score: number;
  feasibility_score: number;
  agents_used: string[];
  execution_time_ms: number;
  knowledge_gaps: string[];
  debate_summary: string;
}

class AmadisApiClient {
  private readonly baseUrl: string;
  private readonly defaultHeaders: Record<string, string>;

  constructor() {
    this.baseUrl = API_BASE;
    this.defaultHeaders = {
      "Content-Type": "application/json",
      "X-Source": "web",
    };
  }

  async analyze(request: AnalyzeRequest): Promise<AnalyzeResponse> {
    const response = await fetch(`${this.baseUrl}/api/v1/analyze`, {
      method: "POST",
      headers: this.defaultHeaders,
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: "Unknown error" }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
  }

  async submitFeedback(sessionId: string, rating: number, text?: string): Promise<void> {
    await fetch(`${this.baseUrl}/api/v1/feedback`, {
      method: "POST",
      headers: this.defaultHeaders,
      body: JSON.stringify({ session_id: sessionId, rating, feedback_text: text }),
    });
  }

  async getAgents(): Promise<unknown[]> {
    const response = await fetch(`${this.baseUrl}/api/v1/agents`, {
      headers: this.defaultHeaders,
    });
    return response.json();
  }
}

export const amadisApi = new AmadisApiClient();
```

---

## MAIN INPUT PANEL

```tsx
// components/InputPanel/InputPanel.tsx

"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { amadisApi, AnalyzeResponse } from "@/lib/api";
import { useAmadisStore } from "@/lib/store";

const EXAMPLE_INPUTS = [
  "I want to become a doctor. I'm in 11th grade with 87% in science subjects.",
  "I have ₹5L savings and want to start a food delivery business in Coimbatore.",
  "I'm a software engineer with 3 years experience. Should I switch to product management?",
  "I want to study abroad for a masters in AI. My GRE is 320.",
];

export default function InputPanel() {
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [loadingStage, setLoadingStage] = useState("");
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();
  const setResult = useAmadisStore((s) => s.setResult);

  const LOADING_STAGES = [
    "Extracting intent and context...",
    "Selecting relevant agents...",
    "Running parallel agent analysis...",
    "Cross-agent debate in progress...",
    "Self-critic loop refining output...",
    "Running time and failure simulations...",
    "Synthesizing final decision intelligence...",
  ];

  const handleAnalyze = async () => {
    if (input.trim().length < 10) {
      setError("Please provide more detail — at least 10 characters.");
      return;
    }

    setIsLoading(true);
    setError(null);

    // Cycle through loading stages for UX
    let stageIdx = 0;
    setLoadingStage(LOADING_STAGES[0]);
    const stageInterval = setInterval(() => {
      stageIdx = (stageIdx + 1) % LOADING_STAGES.length;
      setLoadingStage(LOADING_STAGES[stageIdx]);
    }, 2500);

    try {
      const result = await amadisApi.analyze({ user_input: input });
      clearInterval(stageInterval);
      setResult(result);
      router.push("/analyze");
    } catch (err: unknown) {
      clearInterval(stageInterval);
      setError(err instanceof Error ? err.message : "Analysis failed. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-12">
      <div className="text-center mb-10">
        <h1 className="text-4xl font-bold text-white mb-3">AMADIS</h1>
        <p className="text-gray-400 text-lg">
          Multi-Agent Decision Intelligence — Deep, honest analysis for any decision.
        </p>
      </div>

      <div className="bg-gray-900 rounded-2xl border border-gray-700 p-6">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Describe your situation, goal, or decision in detail..."
          className="w-full bg-gray-800 text-white rounded-xl p-4 h-40 resize-none outline-none border border-gray-600 focus:border-blue-500 transition-colors"
          disabled={isLoading}
        />

        {error && (
          <p className="text-red-400 mt-2 text-sm">{error}</p>
        )}

        <button
          onClick={handleAnalyze}
          disabled={isLoading || input.trim().length < 10}
          className="mt-4 w-full bg-blue-600 hover:bg-blue-500 disabled:bg-gray-700 text-white font-semibold py-3 rounded-xl transition-all"
        >
          {isLoading ? (
            <span className="flex items-center justify-center gap-2">
              <span className="animate-spin">⟳</span>
              {loadingStage}
            </span>
          ) : (
            "Analyze with AMADIS"
          )}
        </button>

        <div className="mt-6">
          <p className="text-gray-500 text-sm mb-3">Try an example:</p>
          <div className="flex flex-wrap gap-2">
            {EXAMPLE_INPUTS.map((ex, i) => (
              <button
                key={i}
                onClick={() => setInput(ex)}
                className="text-xs bg-gray-800 hover:bg-gray-700 text-gray-400 rounded-lg px-3 py-2 text-left transition-colors"
              >
                {ex.slice(0, 60)}...
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
```

---

## RESULT PANEL

```tsx
// components/ResultPanel/ResultPanel.tsx

"use client";

import { AnalyzeResponse } from "@/lib/types";
import ConfidenceBar from "./ConfidenceBar";
import TimelineView from "./TimelineView";
import { useState } from "react";

interface ResultPanelProps {
  result: AnalyzeResponse;
}

export default function ResultPanel({ result }: ResultPanelProps) {
  const [activeTab, setActiveTab] = useState<"plan" | "risks" | "alternatives" | "debate">("plan");

  const tabs = [
    { key: "plan", label: "📋 Plan" },
    { key: "risks", label: "⚠️ Risks" },
    { key: "alternatives", label: "🔀 Alternatives" },
    { key: "debate", label: "⚔️ Debate" },
  ] as const;

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      {/* Score header */}
      <div className="grid grid-cols-3 gap-4 mb-8">
        <ConfidenceBar label="Confidence" value={result.confidence_score} color="blue" />
        <ConfidenceBar label="Risk" value={result.risk_score} color="red" />
        <ConfidenceBar label="Feasibility" value={result.feasibility_score} color="green" />
      </div>

      {/* Executive summary */}
      <div className="bg-gray-900 rounded-2xl border border-gray-700 p-6 mb-6">
        <h2 className="text-white font-bold text-xl mb-3">Executive Summary</h2>
        <p className="text-gray-300 leading-relaxed">{result.executive_summary}</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 mb-4">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`px-4 py-2 rounded-lg font-medium text-sm transition-colors ${
              activeTab === tab.key
                ? "bg-blue-600 text-white"
                : "bg-gray-800 text-gray-400 hover:bg-gray-700"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <div className="bg-gray-900 rounded-2xl border border-gray-700 p-6">
        {activeTab === "plan" && (
          <TimelineView
            steps={result.recommended_path.steps}
            firstAction={result.recommended_path.first_action_today}
            totalTimeline={result.recommended_path.total_timeline}
          />
        )}
        {activeTab === "risks" && (
          <div className="space-y-4">
            {result.risks.map((risk, i) => (
              <div key={i} className="border border-gray-700 rounded-xl p-4">
                <div className="flex items-center gap-2 mb-2">
                  <span className={`text-xs px-2 py-1 rounded ${
                    risk.impact === "catastrophic" ? "bg-red-900 text-red-300" :
                    risk.impact === "high" ? "bg-orange-900 text-orange-300" :
                    "bg-yellow-900 text-yellow-300"
                  }`}>{risk.impact.toUpperCase()}</span>
                  <span className="text-white font-medium">{risk.risk}</span>
                </div>
                <p className="text-gray-400 text-sm">Mitigation: {risk.mitigation}</p>
              </div>
            ))}
          </div>
        )}
        {activeTab === "alternatives" && (
          <div className="space-y-4">
            {result.alternative_paths.map((alt, i) => (
              <div key={i} className="border border-gray-700 rounded-xl p-4">
                <h3 className="text-white font-medium mb-3">{alt.path}</h3>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <p className="text-green-400 text-xs font-semibold mb-1">PROS</p>
                    {alt.pros.map((p, j) => <p key={j} className="text-gray-300 text-sm">• {p}</p>)}
                  </div>
                  <div>
                    <p className="text-red-400 text-xs font-semibold mb-1">CONS</p>
                    {alt.cons.map((c, j) => <p key={j} className="text-gray-300 text-sm">• {c}</p>)}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
        {activeTab === "debate" && (
          <div>
            <p className="text-gray-300">{result.debate_summary}</p>
          </div>
        )}
      </div>

      {/* Agents used */}
      <div className="mt-4 text-gray-500 text-xs">
        Agents used: {result.agents_used.join(", ")} •
        {result.execution_time_ms}ms
      </div>
    </div>
  );
}
```

---

## STATE MANAGEMENT

```typescript
// lib/store.ts

import { create } from "zustand";
import { AnalyzeResponse } from "@/lib/types";

interface AmadisStore {
  result: AnalyzeResponse | null;
  setResult: (result: AnalyzeResponse) => void;
  clearResult: () => void;
}

export const useAmadisStore = create<AmadisStore>((set) => ({
  result: null,
  setResult: (result) => set({ result }),
  clearResult: () => set({ result: null }),
}));
```

---

## PACKAGE.JSON

```json
{
  "name": "amadis-frontend",
  "version": "1.0.0",
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start"
  },
  "dependencies": {
    "next": "14.2.0",
    "react": "18.3.0",
    "react-dom": "18.3.0",
    "reactflow": "11.11.3",
    "zustand": "4.5.2",
    "tailwindcss": "3.4.3"
  },
  "devDependencies": {
    "typescript": "5.4.5",
    "@types/react": "18.3.1"
  }
}
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| `X-Source: web` header | Always sent so backend knows the source |
| TypeScript strict | All types defined; no `any` types |
| API errors shown to user | Never silently swallow API errors |
| Loading state always shown | User always sees progress during analysis |
| No API keys in frontend | All secrets are backend-only |

---

## RELATED SKILLS

- `deployment/agent_visualization/SKILL.md` — React Flow agent graph component
- `deployment/architecture/SKILL.md` — backend URL configuration
- `deployment/backend_fastapi/SKILL.md` — API contract definition

---

<!-- ============================================================ -->
<!-- SUB-SKILL: huggingface_spaces -->
<!-- ============================================================ -->

# SKILL: HuggingFace Spaces Deployment
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `deployment/huggingface_spaces`
**Version:** 1.0.0
**Scope:** Live Demo on HuggingFace Spaces — Full Gradio Interface, Keep-Alive Pinger

---

## CROSS-REFERENCES (Read These Skills First)
- `deployment/architecture/SKILL.md` — HuggingFace is one entry point to the single backend
- `deployment/backend_fastapi/SKILL.md` — Backend API contract being called
- `deployment/agent_visualization/SKILL.md` — Simplified visualization for HF demo

---

## PURPOSE

HuggingFace Spaces is AMADIS's **public showcase**. It is the version that the world sees — researchers, recruiters, and potential users. It must:
1. Run the full AMADIS system (not a demo/lite version)
2. Show real agent activity visually
3. Provide the full output including confidence scores, risks, and timelines
4. Keep the backend warm (prevent Render cold starts)
5. Be permanently available without cost

---

## SPACE CONFIGURATION

```yaml
# README.md (HuggingFace Space header)
---
title: AMADIS — Multi-Agent Decision Intelligence
emoji: 🧠
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 4.36.0
app_file: app.py
pinned: true
license: mit
---
```

---

## GRADIO APPLICATION

```python
# app.py — HuggingFace Space main file

import gradio as gr
import asyncio
import aiohttp
import json
import os
import threading
import time
from datetime import datetime

BACKEND_URL = os.environ.get("AMADIS_BACKEND_URL", "https://amadis-backend.onrender.com")
HEADERS = {
    "Content-Type": "application/json",
    "X-Source": "huggingface"
}


# ─────────────────────────────────────────────────────
# KEEP-ALIVE BACKGROUND THREAD
# Pings backend every 10 minutes to prevent Render cold start
# ─────────────────────────────────────────────────────

def keep_alive_worker():
    while True:
        try:
            import requests
            r = requests.get(f"{BACKEND_URL}/health", timeout=10)
            print(f"[KeepAlive] Backend ping: {r.status_code} at {datetime.now().strftime('%H:%M')}")
        except Exception as e:
            print(f"[KeepAlive] Failed: {e}")
        time.sleep(600)  # Every 10 minutes

threading.Thread(target=keep_alive_worker, daemon=True).start()


# ─────────────────────────────────────────────────────
# CORE ANALYSIS FUNCTION
# ─────────────────────────────────────────────────────

def analyze_sync(user_input: str):
    """
    Synchronous wrapper for Gradio.
    Calls AMADIS backend and formats output for display.
    """
    if not user_input or len(user_input.strip()) < 10:
        return (
            "⚠️ Please provide more detail (minimum 10 characters)",
            "", "", "", "", "", ""
        )

    try:
        import requests
        response = requests.post(
            f"{BACKEND_URL}/api/v1/analyze",
            headers=HEADERS,
            json={"user_input": user_input},
            timeout=300  # 5 minute timeout for deep analysis
        )
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        return ("⏳ Analysis is taking longer than expected. Please try again.", "", "", "", "", "", "")
    except Exception as e:
        return (f"❌ Error: {str(e)}", "", "", "", "", "", "")

    # Format outputs
    summary = format_summary(data)
    plan = format_plan(data)
    risks = format_risks(data)
    scores = format_scores(data)
    alternatives = format_alternatives(data)
    agents_info = format_agents(data)
    gaps = format_gaps(data)

    return summary, plan, risks, scores, alternatives, agents_info, gaps


def format_summary(data: dict) -> str:
    return f"""## 🎯 Executive Summary

{data.get('executive_summary', 'N/A')}

---
**Session ID:** `{data.get('session_id', 'N/A')}`
**Analysis Time:** {data.get('execution_time_ms', 0)}ms
"""


def format_plan(data: dict) -> str:
    path = data.get("recommended_path", {})
    steps = path.get("steps", [])

    output = "## 📋 Recommended Action Plan\n\n"
    output += f"**⚡ Start Today:** {path.get('first_action_today', 'N/A')}\n\n"
    output += f"**⏱️ Total Timeline:** {path.get('total_timeline', 'N/A')}\n\n"
    output += "---\n\n"

    for step in steps:
        output += f"### Step {step['step']}: {step['action']}\n"
        output += f"- **Timeline:** {step['timeline']}\n"
        output += f"- **Success Metric:** {step['success_metric']}\n\n"

    return output


def format_risks(data: dict) -> str:
    risks = data.get("risks", [])
    if not risks:
        return "No significant risks identified."

    output = "## ⚠️ Risk Analysis\n\n"
    for risk in risks:
        impact = risk.get("impact", "unknown").upper()
        emoji = "🔴" if impact in ["HIGH", "CATASTROPHIC"] else "🟡" if impact == "MEDIUM" else "🟢"
        output += f"{emoji} **{risk.get('risk', 'Unknown risk')}**\n"
        output += f"- Probability: {risk.get('probability', 'N/A')}\n"
        output += f"- Impact: {impact}\n"
        output += f"- Mitigation: {risk.get('mitigation', 'N/A')}\n\n"

    return output


def format_scores(data: dict) -> str:
    conf = data.get("confidence_score", 0)
    risk = data.get("risk_score", 0)
    feas = data.get("feasibility_score", 0)

    def bar(val):
        filled = int(val * 20)
        return "█" * filled + "░" * (20 - filled) + f" {val*100:.0f}%"

    return f"""## 📊 Scores

**Confidence:** `{bar(conf)}`
**Risk Level:** `{bar(risk)}`
**Feasibility:** `{bar(feas)}`

---
> Confidence: how certain the analysis is
> Risk: overall risk level of the plan
> Feasibility: how achievable the goal is
"""


def format_alternatives(data: dict) -> str:
    alts = data.get("alternative_paths", [])
    if not alts:
        return "No alternative paths identified."

    output = "## 🔀 Alternative Paths\n\n"
    for alt in alts:
        output += f"### {alt.get('path', 'Alternative')}\n"
        pros = alt.get("pros", [])
        cons = alt.get("cons", [])
        if pros:
            output += "**Pros:** " + " • ".join(pros) + "\n"
        if cons:
            output += "**Cons:** " + " • ".join(cons) + "\n"
        output += "\n"

    return output


def format_agents(data: dict) -> str:
    agents = data.get("agents_used", [])
    return f"""## 🤖 Agents Activated

{len(agents)} agents participated in this analysis:

`{'` `'.join(agents)}`

---
*{data.get('debate_summary', 'No debate summary available.')}*
"""


def format_gaps(data: dict) -> str:
    gaps = data.get("knowledge_gaps", [])
    if not gaps:
        return "✅ No knowledge gaps detected."
    output = "## 🔍 Knowledge Gaps Detected\n\n"
    output += "The following information would improve this analysis:\n\n"
    for gap in gaps:
        output += f"- {gap}\n"
    return output


# ─────────────────────────────────────────────────────
# GRADIO INTERFACE
# ─────────────────────────────────────────────────────

DESCRIPTION = """
# 🧠 AMADIS — Autonomous Multi-Agent Decision Intelligence System

**Real multi-agent AI analysis. Not a chatbot. An intelligence system.**

100+ specialized agents analyze your situation from every angle:
risks, timelines, feasibility, alternatives, and honest probability assessments.

*Analysis takes 30–90 seconds. Results are deep.*
"""

EXAMPLES = [
    ["I want to become an IAS officer. I'm 21, just finished B.Sc Physics with 78% marks."],
    ["I'm thinking of starting a cloud kitchen in Chennai with ₹3L capital. Is this viable?"],
    ["I'm a 3rd year CS student. Should I focus on ML research or get industry experience?"],
    ["I want to migrate to Canada as a software engineer. I have 4 years experience."],
]

with gr.Blocks(theme=gr.themes.Base(), title="AMADIS") as demo:
    gr.Markdown(DESCRIPTION)

    with gr.Row():
        with gr.Column(scale=2):
            input_box = gr.Textbox(
                label="Your Question / Situation",
                placeholder="Describe your goal, idea, or decision in detail...",
                lines=6
            )
            submit_btn = gr.Button("🚀 Analyze with AMADIS", variant="primary")

        with gr.Column(scale=1):
            scores_output = gr.Markdown(label="Scores")
            agents_output = gr.Markdown(label="Agents")

    summary_output = gr.Markdown(label="Summary")

    with gr.Tabs():
        with gr.Tab("📋 Plan"):
            plan_output = gr.Markdown()
        with gr.Tab("⚠️ Risks"):
            risks_output = gr.Markdown()
        with gr.Tab("🔀 Alternatives"):
            alternatives_output = gr.Markdown()
        with gr.Tab("🔍 Gaps"):
            gaps_output = gr.Markdown()

    gr.Examples(
        examples=EXAMPLES,
        inputs=input_box,
        label="Example Queries"
    )

    submit_btn.click(
        fn=analyze_sync,
        inputs=input_box,
        outputs=[summary_output, plan_output, risks_output,
                 scores_output, alternatives_output, agents_output, gaps_output],
        show_progress=True
    )

if __name__ == "__main__":
    demo.launch()
```

---

## REQUIREMENTS.TXT (HuggingFace)

```
gradio==4.36.0
requests==2.31.0
aiohttp==3.9.5
```

---

## SPACE SECRETS CONFIGURATION

In HuggingFace Space settings, add these secrets (not in code):
```
AMADIS_BACKEND_URL = https://amadis-backend.onrender.com
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| Keep-alive thread required | Always running to prevent Render cold starts |
| `X-Source: huggingface` | Required header for backend source detection |
| Full output always | Never simplify or truncate results in HF demo |
| Timeout 300s | Deep analysis can take 60–90 seconds; 300s gives buffer |
| No API keys in app.py | Use Space Secrets only |

---

## RELATED SKILLS

- `deployment/architecture/SKILL.md` — full deployment topology
- `deployment/backend_fastapi/SKILL.md` — backend this connects to

