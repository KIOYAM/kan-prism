---
name: amadis-routing
description: >
  Combined AMADIS skill for the routing cluster. Contains all sub-skills
  under this domain in one unified reference file.
---

# AMADIS — ROUTING CLUSTER (Combined Skill)

---

<!-- ============================================================ -->
<!-- SUB-SKILL: routing_architecture -->
<!-- ============================================================ -->

---
name: routing-architecture
description: >
  API routing architecture for AMADIS. Read this skill when defining FastAPI
  route structure, middleware chain, request lifecycle, WebSocket routing for
  real-time agent updates, versioning strategy, and inter-service routing
  between frontend and backend deployments. Always read MASTER_SKILL.md first.
---

# Routing Architecture — AMADIS
## Skill: routing/routing_architecture

**Prerequisites:** `MASTER_SKILL.md`, `deployment/backend_fastapi`
**References:** `deployment/frontend_react`, `core/meta_controller`, `integration/gemini_api`

---

## 1. ROUTE ARCHITECTURE OVERVIEW

```
AMADIS API Surface
├── /api/v1/
│   ├── /analyze          POST  — Main analysis endpoint
│   ├── /analyze/stream   POST  — SSE streaming endpoint
│   ├── /agents           GET   — List available agents
│   ├── /agents/status    GET   — Real-time agent status
│   ├── /sessions/        GET   — User session history
│   ├── /sessions/{id}    GET   — Single session detail
│   ├── /ledger/          GET   — Audit ledger (admin)
│   └── /health           GET   — Health check
├── /ws/
│   ├── /agents           WS    — Live agent execution graph
│   └── /progress         WS    — Run progress updates
└── /auth/
    ├── /token            POST  — Get JWT token
    ├── /refresh          POST  — Refresh token
    └── /revoke           POST  — Revoke token
```

---

## 2. FASTAPI ROUTER SETUP

### 2.1 Router Modularization
```python
# routers/__init__.py
from fastapi import APIRouter
from .analysis import router as analysis_router
from .agents import router as agents_router
from .sessions import router as sessions_router
from .auth import router as auth_router
from .admin import router as admin_router
from .websocket import router as ws_router

def register_routers(app):
    app.include_router(analysis_router, prefix="/api/v1", tags=["Analysis"])
    app.include_router(agents_router, prefix="/api/v1", tags=["Agents"])
    app.include_router(sessions_router, prefix="/api/v1", tags=["Sessions"])
    app.include_router(auth_router, prefix="/auth", tags=["Auth"])
    app.include_router(admin_router, prefix="/api/v1/admin", tags=["Admin"])
    app.include_router(ws_router, prefix="/ws", tags=["WebSocket"])
```

### 2.2 Analysis Router
```python
# routers/analysis.py
from fastapi import APIRouter, Depends, BackgroundTasks
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse

router = APIRouter()

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze(
    request: AnalysisRequest,
    background_tasks: BackgroundTasks,
    token: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """
    Main analysis endpoint.
    - Opens ledger entry
    - Activates relevant agents
    - Runs parallel execution
    - Returns full synthesis with scores
    """
    user_id = token["sub"]
    run_id = str(uuid4())
    
    # Check rate limits
    await enforce_rate_limit(user_id, db)
    
    # Open ledger
    ledger_entry = await open_ledger_entry(run_id, user_id, request, db)
    
    # Run analysis pipeline
    result = await meta_controller.run(
        query=request.query,
        domain=request.domain,
        run_id=run_id,
        max_agents=request.max_agents
    )
    
    # Close ledger
    background_tasks.add_task(close_ledger_entry, ledger_entry, result, db)
    
    return AnalysisResponse(
        run_id=run_id,
        synthesis=result.synthesis,
        confidence_score=result.confidence_score,
        risk_score=result.risk_score,
        agents_used=result.agents_activated,
        debate_rounds=result.debate_summary,
        time_simulations=result.simulations,
        failure_scenarios=result.failures,
        knowledge_gaps=result.gaps,
        execution_time_ms=result.execution_time_ms
    )

@router.post("/analyze/stream")
async def analyze_stream(
    request: AnalysisRequest,
    token: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """
    Server-Sent Events streaming endpoint.
    Emits events as each agent completes.
    """
    run_id = str(uuid4())
    
    async def event_generator():
        yield {"event": "start", "data": json.dumps({"run_id": run_id})}
        
        async for update in meta_controller.stream(
            query=request.query,
            domain=request.domain,
            run_id=run_id
        ):
            yield {
                "event": update.event_type,
                "data": json.dumps(update.payload)
            }
        
        yield {"event": "complete", "data": json.dumps({"run_id": run_id})}
    
    return EventSourceResponse(event_generator())
```

### 2.3 Agents Router
```python
# routers/agents.py
router = APIRouter()

@router.get("/agents", response_model=list[AgentSummary])
async def list_agents(
    cluster: Optional[str] = None,
    active_only: bool = False,
    token: dict = Depends(verify_token)
):
    """List all available agents, optionally filtered by cluster."""
    agents = await agent_registry.list(cluster=cluster, active_only=active_only)
    return [AgentSummary.from_agent(a) for a in agents]

@router.get("/agents/status", response_model=AgentStatusResponse)
async def agent_status(token: dict = Depends(verify_token)):
    """Real-time snapshot of all agent states."""
    return AgentStatusResponse(
        total=len(agent_registry.all),
        active=len(agent_registry.active),
        by_cluster=agent_registry.cluster_summary(),
        evolution_stats=await evolution_system.stats()
    )

@router.get("/agents/{agent_id}/history")
async def agent_history(
    agent_id: str,
    limit: int = 20,
    token: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Get performance history for a specific agent."""
    require_role(UserRole.PRO)(token)
    return await memory_system.agent_history(agent_id, limit=limit, db=db)
```

### 2.4 Sessions Router
```python
# routers/sessions.py
router = APIRouter()

@router.get("/sessions", response_model=list[SessionSummary])
async def list_sessions(
    page: int = 1,
    page_size: int = 20,
    domain: Optional[str] = None,
    token: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Paginated session history for the authenticated user."""
    user_id = token["sub"]
    offset = (page - 1) * page_size
    return await session_service.list(
        user_id=user_id,
        offset=offset,
        limit=page_size,
        domain=domain,
        db=db
    )

@router.get("/sessions/{run_id}", response_model=SessionDetail)
async def get_session(
    run_id: str,
    token: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Full session detail including all agent outputs."""
    user_id = token["sub"]
    session = await session_service.get(run_id, db=db)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.user_id != user_id and token.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    return session

@router.delete("/sessions/{run_id}")
async def delete_session(
    run_id: str,
    token: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Delete a session (soft delete — ledger entry preserved)."""
    await session_service.soft_delete(run_id, user_id=token["sub"], db=db)
    return {"deleted": True}
```

---

## 3. WEBSOCKET ROUTING

### 3.1 Agent Visualization WebSocket
```python
# routers/websocket.py
from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active: Dict[str, WebSocket] = {}  # run_id → websocket
    
    async def connect(self, run_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active[run_id] = websocket
    
    def disconnect(self, run_id: str):
        self.active.pop(run_id, None)
    
    async def send(self, run_id: str, data: dict):
        ws = self.active.get(run_id)
        if ws:
            try:
                await ws.send_json(data)
            except Exception:
                self.disconnect(run_id)
    
    async def broadcast(self, data: dict):
        for run_id, ws in list(self.active.items()):
            try:
                await ws.send_json(data)
            except Exception:
                self.disconnect(run_id)

manager = ConnectionManager()

@router.websocket("/agents")
async def agent_visualization_ws(websocket: WebSocket):
    """
    WebSocket for React Flow agent visualization.
    Emits node/edge updates as agents execute.
    """
    run_id = websocket.query_params.get("run_id")
    if not run_id:
        await websocket.close(code=4001)
        return
    
    await manager.connect(run_id, websocket)
    try:
        while True:
            # Keep alive + receive control messages
            data = await websocket.receive_text()
            msg = json.loads(data)
            
            if msg.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(run_id)

@router.websocket("/progress")
async def progress_ws(websocket: WebSocket):
    """
    WebSocket for run progress bar + agent count updates.
    """
    await websocket.accept()
    run_id = websocket.query_params.get("run_id")
    
    try:
        async for progress in meta_controller.progress_stream(run_id):
            await websocket.send_json({
                "agents_completed": progress.completed,
                "agents_total": progress.total,
                "current_phase": progress.phase,
                "elapsed_ms": progress.elapsed_ms
            })
    except WebSocketDisconnect:
        pass
```

---

## 4. MIDDLEWARE CHAIN

```python
# main.py — middleware ordered from outermost to innermost

def create_app() -> FastAPI:
    app = FastAPI(
        title="AMADIS API",
        version="1.0.0",
        docs_url="/docs" if settings.environment != "production" else None
    )
    
    # 1. Security Headers (outermost)
    app.add_middleware(SecurityHeadersMiddleware)
    
    # 2. CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Authorization", "Content-Type"]
    )
    
    # 3. Request ID injection
    app.add_middleware(RequestIDMiddleware)
    
    # 4. Logging
    app.add_middleware(LoggingMiddleware)
    
    # 5. Rate limiting (innermost before route handler)
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, rate_limit_handler)
    
    register_routers(app)
    return app
```

---

## 5. REQUEST LIFECYCLE

```
1. Request arrives at FastAPI
2. SecurityHeadersMiddleware — adds response headers
3. CORSMiddleware — validates origin
4. RequestIDMiddleware — injects X-Request-ID
5. LoggingMiddleware — logs request metadata (not body)
6. Rate Limiter — checks IP + user quota
7. Route matched
8. Dependency injection:
   a. verify_token() — validates JWT
   b. get_db() — opens DB session
9. Request validation via Pydantic model
10. Input sanitization (PromptInjectionDefense)
11. Controller/service logic
12. Response model serialization
13. DB session closed
14. LoggingMiddleware — logs response metadata
15. Response returned with security headers
```

---

## 6. API VERSIONING STRATEGY

```python
# Version prefix in router registration
# All routes at /api/v1/...

# When v2 is needed:
# - Create new routers in /routers/v2/
# - Register at /api/v2/...
# - Keep v1 alive for 6 months with deprecation header

class DeprecationMiddleware(BaseHTTPMiddleware):
    DEPRECATED_PREFIXES = ["/api/v1/analyze"]
    
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        if any(request.url.path.startswith(p) for p in self.DEPRECATED_PREFIXES):
            response.headers["Deprecation"] = "true"
            response.headers["Sunset"] = "Sat, 01 Jan 2026 00:00:00 GMT"
            response.headers["Link"] = '</api/v2/analyze>; rel="successor-version"'
        return response
```

---

## 7. ERROR ROUTING

```python
# Global exception handlers
@app.exception_handler(ValidationError)
async def validation_error_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={"error": "validation_error", "detail": exc.errors(), "request_id": get_request_id()}
    )

@app.exception_handler(SecurityError)
async def security_error_handler(request, exc):
    await log_security_event(SecurityEvent.INJECTION_ATTEMPT, ...)
    return JSONResponse(
        status_code=400,
        content={"error": "invalid_request", "request_id": get_request_id()}
        # Never reveal security details to client
    )

@app.exception_handler(GeminiAPIError)
async def gemini_error_handler(request, exc):
    return JSONResponse(
        status_code=503,
        content={"error": "analysis_unavailable", "retry_after": 30, "request_id": get_request_id()}
    )

@app.exception_handler(Exception)
async def global_error_handler(request, exc):
    logger.exception(f"Unhandled error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "internal_error", "request_id": get_request_id()}
        # NEVER expose stack trace
    )
```

---

## 8. HEALTH & OBSERVABILITY ROUTES

```python
@app.get("/health")
async def health():
    """Minimal health check for load balancer ping."""
    return {"status": "ok", "version": "1.0.0"}

@app.get("/health/detailed", dependencies=[Depends(verify_admin_token)])
async def health_detailed(db: AsyncSession = Depends(get_db)):
    """Full system health — admin only."""
    return {
        "status": "ok",
        "database": await check_db_health(db),
        "gemini_api": await check_gemini_health(),
        "agent_registry": {
            "total": len(agent_registry.all),
            "active": len(agent_registry.active)
        },
        "memory_system": await memory_system.health(),
        "uptime_seconds": int(time.time() - START_TIME)
    }

@app.get("/metrics")
async def metrics():
    """Prometheus-compatible metrics endpoint."""
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)
```

---

## 9. ROUTING CONSTRAINTS (NEVER VIOLATE)

```
RULE R-01: ALL routes versioned under /api/v1/ (no bare /api/ routes)
RULE R-02: WebSocket routes isolated under /ws/ prefix
RULE R-03: Auth routes isolated under /auth/ prefix
RULE R-04: NEVER expose stack traces in error responses
RULE R-05: ALWAYS return request_id in error responses
RULE R-06: Health check at /health MUST be unauthenticated (load balancer needs it)
RULE R-07: Detailed health at /health/detailed MUST require admin token
RULE R-08: Streaming endpoint MUST use SSE not polling
RULE R-09: Delete operations MUST be soft-delete — ledger entries immutable
RULE R-10: Middleware order is fixed — never reorder without full security review
```

