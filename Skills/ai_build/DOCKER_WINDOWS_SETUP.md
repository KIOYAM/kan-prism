# AMADIS — DOCKER SETUP FOR WINDOWS
# ============================================================
# AI TOOL: Generate all files listed below exactly as shown.
# These files go in the ROOT of the amadis/ project folder.
# ============================================================

# ────────────────────────────────────────────────────────────
# STEP 0 — ONE-TIME WINDOWS SETUP (human does this manually)
# ────────────────────────────────────────────────────────────
# 1. Download Docker Desktop for Windows:
#    https://www.docker.com/products/docker-desktop/
#    → Install it → Restart your computer
#
# 2. After restart, open Docker Desktop app
#    → It should show "Docker Desktop is running" (green)
#
# 3. Open Windows Terminal (or PowerShell) and verify:
#    docker --version
#    docker compose version
#
# That's it. You never need to install Python, PostgreSQL,
# or Redis on Windows directly. Docker handles all of that.
# ────────────────────────────────────────────────────────────

# ────────────────────────────────────────────────────────────
# FILE: docker-compose.yml  (ROOT of project)
# ────────────────────────────────────────────────────────────
"""
version: "3.9"

services:

  # ── PostgreSQL Database ───────────────────────────────────
  db:
    image: postgres:16-alpine
    container_name: amadis_db
    restart: unless-stopped
    environment:
      POSTGRES_DB: amadis
      POSTGRES_USER: amadis_user
      POSTGRES_PASSWORD: amadis_pass_local
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./sql/schema.sql:/docker-entrypoint-initdb.d/01_schema.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U amadis_user -d amadis"]
      interval: 10s
      timeout: 5s
      retries: 5

  # ── Redis Cache (optional but recommended) ────────────────
  redis:
    image: redis:7-alpine
    container_name: amadis_redis
    restart: unless-stopped
    ports:
      - "6379:6379"
    command: redis-server --save 60 1 --loglevel warning
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5

  # ── AMADIS Backend (FastAPI) ──────────────────────────────
  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: amadis_api
    restart: unless-stopped
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql+asyncpg://amadis_user:amadis_pass_local@db:5432/amadis
      - REDIS_URL=redis://redis:6379/0
      - APP_ENV=development
    env_file:
      - .env
    volumes:
      - .:/app                    # Live code reload in development
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    command: uvicorn amadis.main:app --host 0.0.0.0 --port 8000 --reload

volumes:
  postgres_data:
  redis_data:
"""

# ────────────────────────────────────────────────────────────
# FILE: docker-compose.prod.yml  (ROOT — for deployment)
# ────────────────────────────────────────────────────────────
"""
version: "3.9"

services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: amadis_api_prod
    restart: always
    ports:
      - "8000:8000"
    env_file:
      - .env
    command: >
      uvicorn amadis.main:app
        --host 0.0.0.0
        --port 8000
        --workers 4
        --loop uvloop
        --access-log
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Production DB is on Supabase/Render — not in docker
  # Production Redis is on Upstash — not in docker
"""

# ────────────────────────────────────────────────────────────
# FILE: Dockerfile  (ROOT of project)
# ────────────────────────────────────────────────────────────
"""
FROM python:3.11-slim

# System dependencies
RUN apt-get update && apt-get install -y \
    curl \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Working directory inside container
WORKDIR /app

# Install Python dependencies first (cached layer)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user for security
RUN useradd -m -u 1000 amadis && chown -R amadis:amadis /app
USER amadis

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Default command
CMD ["uvicorn", "amadis.main:app", "--host", "0.0.0.0", "--port", "8000"]
"""

# ────────────────────────────────────────────────────────────
# FILE: .dockerignore  (ROOT — keeps image small)
# ────────────────────────────────────────────────────────────
"""
__pycache__
*.pyc
*.pyo
*.pyd
.Python
.env
.env.*
!.env.example
.git
.gitignore
.venv
venv
env
*.egg-info
dist
build
.pytest_cache
.mypy_cache
node_modules
*.log
README.md
AMADIS_BUILD/
"""

# ────────────────────────────────────────────────────────────
# FILE: .env  (ROOT — your secrets, NEVER commit this)
# ────────────────────────────────────────────────────────────
"""
# ── AI ──────────────────────────────────────────────────────
GEMINI_API_KEY=your_actual_gemini_api_key_here

# ── Database (matches docker-compose.yml) ────────────────────
DATABASE_URL=postgresql+asyncpg://amadis_user:amadis_pass_local@db:5432/amadis

# ── Redis ───────────────────────────────────────────────────
REDIS_URL=redis://redis:6379/0

# ── App ─────────────────────────────────────────────────────
APP_ENV=development
SECRET_KEY=change_this_to_a_random_32_char_string_minimum
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
GEMINI_MODEL=gemini-1.5-flash

# ── Execution ────────────────────────────────────────────────
MAX_AGENTS_PER_RUN=40
DEBATE_ROUNDS=3
CRITIC_ITERATIONS=2
AGENT_TIMEOUT_SECONDS=30
"""

# ────────────────────────────────────────────────────────────
# FILE: .gitignore  (ROOT — protects secrets)
# ────────────────────────────────────────────────────────────
"""
# Secrets — NEVER commit
.env
.env.local
.env.production

# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.venv/
venv/
env/

# Database data
postgres_data/
redis_data/

# Logs
*.log
logs/

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db
"""

# ────────────────────────────────────────────────────────────
# FILE: Makefile  (ROOT — shortcuts for common commands)
# ────────────────────────────────────────────────────────────
"""
.PHONY: up down restart logs shell db-shell build clean test

# Start everything
up:
	docker compose up -d

# Start and show logs
dev:
	docker compose up

# Stop everything
down:
	docker compose down

# Restart just the API (after code change)
restart:
	docker compose restart api

# View logs
logs:
	docker compose logs -f api

# Open shell inside the API container
shell:
	docker compose exec api bash

# Open PostgreSQL shell
db-shell:
	docker compose exec db psql -U amadis_user -d amadis

# Rebuild image (after requirements.txt change)
build:
	docker compose build --no-cache api

# Delete everything including volumes (WIPES DATABASE)
clean:
	docker compose down -v

# Run tests inside container
test:
	docker compose exec api python -m pytest tests/ -v

# Check database tables
db-check:
	docker compose exec db psql -U amadis_user -d amadis -c "\\dt"

# Tail API logs only
api-logs:
	docker compose logs -f api
"""

# ────────────────────────────────────────────────────────────
# WINDOWS COMMANDS (use these in PowerShell or Terminal)
# ────────────────────────────────────────────────────────────
"""
# Start the entire AMADIS stack (first time or after restart):
docker compose up

# Start in background (detached mode):
docker compose up -d

# See what's running:
docker compose ps

# View logs:
docker compose logs -f api

# Stop everything:
docker compose down

# After changing requirements.txt, rebuild:
docker compose build --no-cache api
docker compose up -d

# Open database to check tables:
docker compose exec db psql -U amadis_user -d amadis
# Inside psql: \\dt (list tables), \\q (quit)

# Test your API:
# Open browser: http://localhost:8000/docs
# Or in terminal:
curl http://localhost:8000/health
"""

# ────────────────────────────────────────────────────────────
# DEPLOYMENT — How to go from local → Render/Railway
# ────────────────────────────────────────────────────────────
"""
Your local Docker = development environment
Render/Railway = production environment

When you push code to GitHub, Render reads your Dockerfile
and builds + runs the same container on their servers.

Steps to deploy (once ready):
1. Push code to GitHub (with Dockerfile)
2. Create account on Render.com (free)
3. New Web Service → Connect GitHub repo
4. Render detects Dockerfile automatically
5. Add environment variables in Render dashboard
   (same as your .env but with production values)
6. Deploy → your AMADIS is live at a public URL

Production database: Supabase.com (free PostgreSQL)
Production Redis: Upstash.com (free Redis)

Both are free tier. Both give you a DATABASE_URL and REDIS_URL
that you paste into Render's environment variables.
"""

# ────────────────────────────────────────────────────────────
# RENDER DEPLOYMENT FILE (alternative to Dockerfile for Render)
# FILE: render.yaml  (ROOT of project)
# ────────────────────────────────────────────────────────────
"""
services:
  - type: web
    name: amadis-api
    runtime: docker
    dockerfilePath: ./Dockerfile
    plan: free
    healthCheckPath: /health
    envVars:
      - key: APP_ENV
        value: production
      - key: GEMINI_API_KEY
        sync: false           # You paste this in Render dashboard
      - key: DATABASE_URL
        sync: false           # From Supabase
      - key: REDIS_URL
        sync: false           # From Upstash
      - key: SECRET_KEY
        generateValue: true   # Render generates this automatically
      - key: ALLOWED_ORIGINS
        value: https://your-frontend.vercel.app
"""
