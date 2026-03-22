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
