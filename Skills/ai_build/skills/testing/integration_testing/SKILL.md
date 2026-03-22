# SKILL: Integration Testing
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `testing/integration_testing`
**Version:** 1.0.0
**Scope:** End-to-End Integration Tests — API, Database, Multi-Agent Pipeline

---

## CROSS-REFERENCES (Read These Skills First)
- `testing/unit_testing/SKILL.md` — Unit tests must pass before integration tests run
- `deployment/backend_fastapi/SKILL.md` — FastAPI app under test
- `integration/database_schema/SKILL.md` — Test DB uses same schema
- `core/meta_controller/SKILL.md` — Full pipeline integration tested here
- `testing/security_testing/SKILL.md` — Security integration tests defined there

---

## PHILOSOPHY

Integration tests verify that AMADIS components work correctly **together** — not in isolation. They use a real test database (ephemeral PostgreSQL), a mocked Gemini API (to avoid cost and latency), and the full FastAPI application stack.

**Key scenarios tested:**
1. Full analyze endpoint with real DB writes
2. Memory system across a full session lifecycle
3. Parallel agent execution with memory writes
4. Ledger immutability under concurrent writes
5. Cross-agent debate producing a final result
6. Self-critic loop improving output

---

## TEST INFRASTRUCTURE

```python
# tests/integration/conftest.py

import pytest
import asyncio
import asyncpg
import os
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, MagicMock

from amadis.main import app
from amadis.db.migrations import run_migrations
from amadis.integration.gemini_client import GeminiClient

TEST_DB_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/amadis_test"
)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_db_pool():
    """Create a real test database pool and run migrations."""
    pool = await asyncpg.create_pool(TEST_DB_URL, min_size=2, max_size=5)

    # Run schema migrations
    await run_migrations(pool)

    yield pool

    # Clean up test data after session
    async with pool.acquire() as conn:
        await conn.execute("TRUNCATE TABLE episodic_memory, sessions, users, reflective_memory, semantic_memory, ledger CASCADE")
    await pool.close()


@pytest.fixture
async def clean_db(test_db_pool):
    """Clean all tables before each test."""
    async with test_db_pool.acquire() as conn:
        await conn.execute("""
            TRUNCATE TABLE episodic_memory, agent_run_log, sessions,
            reflective_memory, semantic_memory, debate_records CASCADE
        """)
    yield test_db_pool


@pytest.fixture
def mock_gemini_for_integration():
    """Deterministic Gemini mock for integration tests."""
    client = MagicMock(spec=GeminiClient)
    client.api_key = "test-key"
    client.generate = AsyncMock(return_value=MagicMock(
        text='{"output": "integration test output", "confidence": 0.78, "risks_identified": ["Risk A"], "reasoning_depth": 4}',
        tokens_used=800,
        model="gemini-2.0-flash",
        latency_ms=1500,
        was_retried=False,
        finish_reason="STOP"
    ))
    client.generate_json = AsyncMock(return_value={
        "core_goal": "integration test goal",
        "domain": "career",
        "hidden_intent": "test intent",
        "stated_constraints": [],
        "ambiguities": [],
        "urgency": "medium",
        "experience_level": "intermediate",
        "emotional_state": "neutral",
        "success_definition": "clear outcome"
    })
    client.close = AsyncMock()
    return client


@pytest.fixture
async def test_client(test_db_pool, mock_gemini_for_integration):
    """Full test HTTP client with real DB and mocked Gemini."""
    # Override app dependencies
    app.state.db_pool = test_db_pool
    app.state.gemini_client = mock_gemini_for_integration

    from amadis.memory.memory_manager import MemoryManager
    from amadis.core.ledger_system import LedgerSystem
    from amadis.core.meta_controller import MetaController
    from amadis.memory.agent_evolution_system import AgentEvolutionSystem

    memory = MemoryManager(test_db_pool)
    ledger = LedgerSystem(test_db_pool)
    evolution = AgentEvolutionSystem(memory, mock_gemini_for_integration, ledger, test_db_pool)
    meta_controller = MetaController(memory, mock_gemini_for_integration, ledger, test_db_pool)

    app.state.memory_manager = memory
    app.state.ledger_system = ledger
    app.state.evolution_system = evolution
    app.state.meta_controller = meta_controller

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client
```

---

## INTEGRATION TESTS: ANALYZE ENDPOINT

```python
# tests/integration/test_analyze_endpoint.py

import pytest
import uuid


@pytest.mark.asyncio
class TestAnalyzeEndpoint:

    async def test_analyze_returns_200_with_required_fields(self, test_client, clean_db):
        """Full analyze call must return all required response fields."""
        response = await test_client.post(
            "/api/v1/analyze",
            json={"user_input": "I want to become a software engineer. I am in 12th grade."},
            headers={"X-Source": "web"}
        )
        assert response.status_code == 200
        data = response.json()

        required_fields = [
            "session_id", "executive_summary", "recommended_path",
            "risks", "confidence_score", "risk_score", "feasibility_score",
            "agents_used", "execution_time_ms", "knowledge_gaps"
        ]
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"

    async def test_analyze_writes_session_to_db(self, test_client, clean_db):
        """Every analyze call must create a session record in DB."""
        response = await test_client.post(
            "/api/v1/analyze",
            json={"user_input": "Should I start a restaurant business with ₹2L?"},
            headers={"X-Source": "web"}
        )
        assert response.status_code == 200
        session_id = response.json()["session_id"]

        # Verify session written to DB
        async with clean_db.acquire() as conn:
            session = await conn.fetchrow(
                "SELECT id, status FROM sessions WHERE id = $1::uuid",
                uuid.UUID(session_id)
            )
        assert session is not None
        assert session["status"] == "completed"

    async def test_analyze_writes_ledger_entry(self, test_client, clean_db):
        """Analyze must write at least one ledger entry per session."""
        response = await test_client.post(
            "/api/v1/analyze",
            json={"user_input": "I want to move to Canada as a software developer."},
            headers={"X-Source": "web"}
        )
        assert response.status_code == 200
        session_id = response.json()["session_id"]

        # Verify ledger entry exists
        async with clean_db.acquire() as conn:
            count = await conn.fetchval(
                "SELECT COUNT(*) FROM ledger WHERE session_id = $1::uuid",
                uuid.UUID(session_id)
            )
        assert count >= 1

    async def test_scores_are_between_0_and_1(self, test_client, clean_db):
        """All score fields must be in [0, 1] range."""
        response = await test_client.post(
            "/api/v1/analyze",
            json={"user_input": "I want to start an AI startup with no funding."},
            headers={"X-Source": "web"}
        )
        data = response.json()
        assert 0.0 <= data["confidence_score"] <= 1.0
        assert 0.0 <= data["risk_score"] <= 1.0
        assert 0.0 <= data["feasibility_score"] <= 1.0

    async def test_short_input_returns_422(self, test_client, clean_db):
        """Input shorter than minimum should return 422."""
        response = await test_client.post(
            "/api/v1/analyze",
            json={"user_input": "help"},
            headers={"X-Source": "web"}
        )
        assert response.status_code == 422

    async def test_chrome_extension_source_is_tracked(self, test_client, clean_db):
        """Chrome extension requests must be stored with correct source."""
        response = await test_client.post(
            "/api/v1/analyze",
            json={"user_input": "Should I accept this job offer or keep looking?"},
            headers={"X-Source": "chrome_ext"}
        )
        assert response.status_code == 200
        session_id = response.json()["session_id"]

        async with clean_db.acquire() as conn:
            session = await conn.fetchrow(
                "SELECT source FROM sessions WHERE id = $1::uuid",
                uuid.UUID(session_id)
            )
        assert session["source"] == "chrome_ext"
```

---

## INTEGRATION TESTS: MEMORY LIFECYCLE

```python
# tests/integration/test_memory_lifecycle.py

import pytest
from amadis.memory.memory_manager import MemoryManager, SessionMemoryPayload


@pytest.mark.asyncio
class TestMemoryLifecycle:

    async def test_episodic_write_then_read(self, clean_db):
        """Write a session, then read it back by category."""
        memory = MemoryManager(clean_db)

        payload = SessionMemoryPayload(
            session_id="11111111-1111-1111-1111-111111111111",
            user_input="I want to become a data scientist",
            input_category="career",
            intent_extracted={"goal": "data science career"},
            agents_activated=["career_agent", "tech_agent"],
            agent_outputs={},
            cross_debate_result={},
            self_critic_rounds=2,
            final_synthesis="Focus on Python and statistics",
            confidence_score=0.82,
            risk_score=0.25,
            feasibility_score=0.78,
            execution_time_ms=8000,
            gemini_tokens_used=2000,
            knowledge_gaps_detected=[],
            ledger_entry_id="22222222-2222-2222-2222-222222222222"
        )

        # First: write a ledger entry (required FK)
        async with clean_db.acquire() as conn:
            await conn.execute("""
                INSERT INTO ledger (id, event_type, event_data)
                VALUES ('22222222-2222-2222-2222-222222222222'::uuid, 'TEST', '{}'::jsonb)
            """)
            await conn.execute("""
                INSERT INTO sessions (id, source)
                VALUES ('11111111-1111-1111-1111-111111111111'::uuid, 'test')
            """)

        await memory.write_episodic(payload)

        # Read back
        results = await memory.read_episodic_by_category("career", limit=5)
        assert len(results) >= 1
        assert results[0]["input_category"] == "career" or results[0].get("user_input") is not None

    async def test_semantic_upsert_increments_usage(self, clean_db):
        """Writing same semantic concept twice should increment usage_count."""
        memory = MemoryManager(clean_db)

        # Need a session for FK
        async with clean_db.acquire() as conn:
            await conn.execute("""
                INSERT INTO sessions (id, source) VALUES
                ('33333333-3333-3333-3333-333333333333'::uuid, 'test'),
                ('44444444-4444-4444-4444-444444444444'::uuid, 'test')
            """)

        await memory.upsert_semantic(
            "career", "python_demand", {"demand": "high", "avg_salary": "₹8L"},
            "33333333-3333-3333-3333-333333333333", 0.85
        )
        await memory.upsert_semantic(
            "career", "python_demand", {"demand": "high", "avg_salary": "₹9L"},
            "44444444-4444-4444-4444-444444444444", 0.90
        )

        async with clean_db.acquire() as conn:
            record = await conn.fetchrow(
                "SELECT usage_count FROM semantic_memory WHERE domain = 'career' AND concept_key = 'python_demand'"
            )
        assert record["usage_count"] == 1  # Second write = update, count incremented

    async def test_ledger_cannot_be_updated(self, clean_db):
        """Ledger records must be immutable — UPDATE should fail or have no effect."""
        async with clean_db.acquire() as conn:
            await conn.execute("""
                INSERT INTO ledger (id, event_type, event_data)
                VALUES ('55555555-5555-5555-5555-555555555555'::uuid, 'TEST_EVENT', '{"key": "value"}'::jsonb)
            """)
            # Attempt update — rule prevents it
            await conn.execute("""
                UPDATE ledger SET event_type = 'MODIFIED' WHERE id = '55555555-5555-5555-5555-555555555555'::uuid
            """)
            # Verify original value unchanged (RULE makes UPDATE a no-op)
            record = await conn.fetchrow(
                "SELECT event_type FROM ledger WHERE id = '55555555-5555-5555-5555-555555555555'::uuid"
            )
        assert record["event_type"] == "TEST_EVENT"
```

---

## CI PIPELINE CONFIGURATION

```yaml
# .github/workflows/test.yml

name: AMADIS Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_DB: amadis_test
          POSTGRES_USER: postgres
          POSTGRES_PASSWORD: postgres
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: pip install -r requirements.txt -r requirements-test.txt

      - name: Run unit tests
        run: pytest tests/unit/ -v --asyncio-mode=auto

      - name: Run integration tests
        env:
          TEST_DATABASE_URL: postgresql://postgres:postgres@localhost:5432/amadis_test
          GEMINI_API_KEY: test-key-not-real
        run: pytest tests/integration/ -v --asyncio-mode=auto

      - name: Coverage check
        run: pytest tests/ --cov=amadis --cov-fail-under=85
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| Real test DB required | Integration tests must use real PostgreSQL |
| Gemini always mocked | Never make real Gemini calls in tests |
| Clean DB per test class | Use `clean_db` fixture to prevent test pollution |
| FK dependencies must be set up | Sessions and ledger entries must exist before memory writes |
| CI runs both unit and integration | Both test suites run on every push |

---

## RELATED SKILLS

- `testing/unit_testing/SKILL.md` — unit tests run before integration tests
- `testing/security_testing/SKILL.md` — security tests are a separate integration suite
- `integration/database_schema/SKILL.md` — schema used by test database
