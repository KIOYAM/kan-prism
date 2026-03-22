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
