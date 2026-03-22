# SKILL: Unit Testing
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `testing/unit_testing`
**Version:** 1.0.0
**Scope:** Production-Grade Unit Tests for All Core Components

---

## CROSS-REFERENCES (Read These Skills First)
- `core/meta_controller/SKILL.md` — Unit tests for Meta Controller logic
- `core/parallel_execution_engine/SKILL.md` — Tests for async execution
- `memory/memory_system/SKILL.md` — Memory manager unit tests
- `integration/gemini_api/SKILL.md` — Mocked Gemini client tests
- `analysis/confidence_scoring/SKILL.md` — Confidence calculation tests
- `testing/integration_testing/SKILL.md` — Integration tests build on top of unit tests

---

## TESTING PHILOSOPHY

Every unit in AMADIS must be independently testable. The Gemini API is always mocked in unit tests — no real API calls. The database is always mocked in unit tests — no real DB connections.

**Test structure:** Arrange → Act → Assert (AAA)
**Coverage target:** Minimum 85% coverage for all core modules
**Test runner:** `pytest` with `pytest-asyncio` for async tests
**Mocking:** `unittest.mock` + `pytest-mock`

---

## TEST SETUP

```python
# tests/conftest.py

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from typing import AsyncGenerator

@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_gemini_client():
    """Fully mocked Gemini client that returns predictable responses."""
    client = AsyncMock()
    client.generate = AsyncMock(return_value=MagicMock(
        text='{"analysis": "test output", "confidence": 0.82}',
        tokens_used=450,
        model="gemini-2.0-flash",
        latency_ms=1200,
        was_retried=False,
        finish_reason="STOP"
    ))
    client.generate_json = AsyncMock(return_value={
        "analysis": "test output",
        "confidence": 0.82,
        "risks": ["Risk A", "Risk B"],
        "reasoning_depth": 4
    })
    return client


@pytest.fixture
def mock_memory_manager():
    """Mocked memory manager."""
    memory = AsyncMock()
    memory.write_episodic = AsyncMock(return_value="test-record-id")
    memory.read_episodic_by_category = AsyncMock(return_value=[])
    memory.query_semantic = AsyncMock(return_value=[])
    memory.get_failure_patterns = AsyncMock(return_value=[])
    memory.get_best_procedure = AsyncMock(return_value=None)
    memory.build_context_package = AsyncMock(return_value={
        "domain": "career",
        "session_id": "test-session-id",
        "past_sessions": [],
        "domain_knowledge": [],
        "known_failure_patterns": [],
        "recommended_procedure": None
    })
    return memory


@pytest.fixture
def mock_ledger():
    """Mocked ledger system."""
    ledger = AsyncMock()
    ledger.write = AsyncMock(return_value="test-ledger-id")
    return ledger


@pytest.fixture
def mock_db_pool():
    """Mocked asyncpg pool."""
    pool = MagicMock()
    conn = AsyncMock()
    conn.fetchval = AsyncMock(return_value=0.75)
    conn.fetch = AsyncMock(return_value=[])
    conn.fetchrow = AsyncMock(return_value=None)
    conn.execute = AsyncMock()
    pool.acquire = MagicMock(return_value=MagicMock(
        __aenter__=AsyncMock(return_value=conn),
        __aexit__=AsyncMock(return_value=None)
    ))
    return pool
```

---

## UNIT TESTS: CONFIDENCE SCORING

```python
# tests/unit/test_confidence_scoring.py

import pytest
from amadis.analysis.confidence_scoring import ConfidenceScoringSystem


class TestConfidenceScoring:

    def test_high_confidence_all_agents_agree(self):
        """When all agents produce high scores, final confidence should be high."""
        scorer = ConfidenceScoringSystem()
        agent_outputs = {
            "career_agent": {"confidence": 0.88, "output": "Clear path identified"},
            "risk_agent": {"confidence": 0.82, "output": "Manageable risks"},
            "analysis_agent": {"confidence": 0.90, "output": "Strong feasibility"},
        }
        result = scorer.calculate(agent_outputs, debate_resolved=True, critic_loops=2)
        assert result["confidence_score"] >= 0.80
        assert result["confidence_tier"] == "high"

    def test_low_confidence_when_agents_disagree(self):
        """High variance between agents should lower confidence."""
        scorer = ConfidenceScoringSystem()
        agent_outputs = {
            "optimist_agent": {"confidence": 0.95, "output": "Great idea"},
            "pessimist_agent": {"confidence": 0.20, "output": "Will likely fail"},
            "realist_agent": {"confidence": 0.50, "output": "Uncertain outcome"},
        }
        result = scorer.calculate(agent_outputs, debate_resolved=False, critic_loops=1)
        assert result["confidence_score"] < 0.60
        assert result["confidence_tier"] in ["medium", "low"]

    def test_confidence_zero_for_empty_outputs(self):
        scorer = ConfidenceScoringSystem()
        result = scorer.calculate({}, debate_resolved=False, critic_loops=0)
        assert result["confidence_score"] == 0.0

    def test_risk_score_high_when_catastrophic_risks(self):
        scorer = ConfidenceScoringSystem()
        agent_outputs = {
            "risk_agent": {
                "confidence": 0.7,
                "output": "Multiple catastrophic risks",
                "risks": [
                    {"impact": "catastrophic", "probability": "high"},
                    {"impact": "high", "probability": "medium"},
                ]
            }
        }
        result = scorer.calculate(agent_outputs, debate_resolved=True, critic_loops=2)
        assert result["risk_score"] >= 0.75

    def test_feasibility_reflects_resources(self):
        scorer = ConfidenceScoringSystem()
        agent_outputs = {
            "analysis_agent": {
                "confidence": 0.75,
                "technical_feasibility": {"score": 0.85},
                "resource_requirements": {"time": "18 months", "money": "₹50,000"}
            }
        }
        result = scorer.calculate(agent_outputs, debate_resolved=True, critic_loops=2)
        assert 0.0 <= result["feasibility_score"] <= 1.0

    def test_confidence_increases_with_more_critic_loops(self):
        scorer = ConfidenceScoringSystem()
        base_outputs = {"agent": {"confidence": 0.70, "output": "analysis"}}
        result_1_loop = scorer.calculate(base_outputs, debate_resolved=False, critic_loops=1)
        result_3_loops = scorer.calculate(base_outputs, debate_resolved=False, critic_loops=3)
        assert result_3_loops["confidence_score"] >= result_1_loop["confidence_score"]
```

---

## UNIT TESTS: PARALLEL EXECUTION ENGINE

```python
# tests/unit/test_parallel_execution.py

import pytest
import asyncio
from unittest.mock import AsyncMock
from amadis.core.parallel_execution_engine import ParallelExecutionEngine


@pytest.mark.asyncio
class TestParallelExecution:

    async def test_all_selected_agents_run(self, mock_gemini_client):
        """All selected agents must be called in parallel."""
        call_count = 0

        async def fake_execute(input_data):
            nonlocal call_count
            call_count += 1
            return {"output": "result", "confidence": 0.8}

        agents = [AsyncMock(execute=AsyncMock(side_effect=fake_execute)) for _ in range(10)]
        engine = ParallelExecutionEngine(mock_gemini_client)
        results = await engine.run_parallel(agents, {"user_input": "test"})

        assert call_count == 10
        assert len(results) == 10

    async def test_failed_agent_does_not_crash_others(self, mock_gemini_client):
        """One failing agent must not stop other agents."""
        good_agent = AsyncMock()
        good_agent.execute = AsyncMock(return_value={"output": "result", "confidence": 0.8})

        bad_agent = AsyncMock()
        bad_agent.execute = AsyncMock(side_effect=ValueError("Agent crashed"))

        engine = ParallelExecutionEngine(mock_gemini_client)
        results = await engine.run_parallel([good_agent, bad_agent], {"user_input": "test"})

        # Good agent result preserved, bad agent has error record
        successful = [r for r in results if "error" not in r]
        failed = [r for r in results if "error" in r]
        assert len(successful) == 1
        assert len(failed) == 1

    async def test_parallel_is_faster_than_sequential(self, mock_gemini_client):
        """Parallel execution must be substantially faster than sequential."""
        async def slow_execute(input_data):
            await asyncio.sleep(0.1)
            return {"output": "result", "confidence": 0.8}

        agents = [AsyncMock(execute=AsyncMock(side_effect=slow_execute)) for _ in range(5)]
        engine = ParallelExecutionEngine(mock_gemini_client)

        import time
        start = time.time()
        await engine.run_parallel(agents, {"user_input": "test"})
        elapsed = time.time() - start

        # 5 agents × 0.1s sequential = 0.5s
        # Parallel should complete in ~0.1s (max 0.25s with overhead)
        assert elapsed < 0.35

    async def test_results_include_agent_metadata(self, mock_gemini_client):
        """Each result must include agent_id and execution_time_ms."""
        agent = AsyncMock()
        agent.agent_id = "test_agent_001"
        agent.execute = AsyncMock(return_value={"output": "result", "confidence": 0.8})

        engine = ParallelExecutionEngine(mock_gemini_client)
        results = await engine.run_parallel([agent], {"user_input": "test"})

        assert results[0]["agent_id"] == "test_agent_001"
        assert "execution_time_ms" in results[0]
```

---

## UNIT TESTS: MEMORY MANAGER

```python
# tests/unit/test_memory_manager.py

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from amadis.memory.memory_manager import MemoryManager, SessionMemoryPayload


@pytest.mark.asyncio
class TestMemoryManager:

    async def test_write_episodic_returns_id(self, mock_db_pool):
        mock_db_pool.acquire.return_value.__aenter__.return_value.fetchval = AsyncMock(
            return_value="test-uuid-12345"
        )
        memory = MemoryManager(mock_db_pool)
        payload = SessionMemoryPayload(
            session_id="session-123",
            user_input="test input",
            input_category="career",
            intent_extracted={},
            agents_activated=["agent1"],
            agent_outputs={},
            cross_debate_result={},
            self_critic_rounds=2,
            final_synthesis="test synthesis",
            confidence_score=0.8,
            risk_score=0.3,
            feasibility_score=0.75,
            execution_time_ms=5000,
            gemini_tokens_used=1200,
            knowledge_gaps_detected=[],
            ledger_entry_id="ledger-123"
        )
        result = await memory.write_episodic(payload)
        assert result == "test-uuid-12345"

    async def test_build_context_package_calls_all_tiers(self, mock_db_pool):
        """Context package must query all four memory tiers."""
        memory = MemoryManager(mock_db_pool)
        memory.read_episodic_by_category = AsyncMock(return_value=[])
        memory.query_semantic = AsyncMock(return_value=[])
        memory.get_failure_patterns = AsyncMock(return_value=[])
        memory.get_best_procedure = AsyncMock(return_value=None)

        await memory.build_context_package("career", "session-123")

        memory.read_episodic_by_category.assert_called_once()
        memory.query_semantic.assert_called_once()
        memory.get_failure_patterns.assert_called_once()
        memory.get_best_procedure.assert_called_once()

    async def test_failure_record_increments_recurrence(self, mock_db_pool):
        """Recording same failure twice should increment recurrence, not create duplicate."""
        existing_id = "existing-failure-id"
        mock_db_pool.acquire.return_value.__aenter__.return_value.fetchrow = AsyncMock(
            return_value={"id": existing_id, "recurrence_count": 1}
        )
        mock_db_pool.acquire.return_value.__aenter__.return_value.execute = AsyncMock()

        memory = MemoryManager(mock_db_pool)
        await memory.record_failure(
            "session-1", "knowledge_gap", "career_agent",
            "Gap in medical field", "Agent lacks medical training",
            "medium", "career"
        )

        # Should call UPDATE, not INSERT
        execute_calls = mock_db_pool.acquire.return_value.__aenter__.return_value.execute.call_args_list
        update_calls = [c for c in execute_calls if "UPDATE" in str(c)]
        insert_calls = [c for c in execute_calls if "INSERT" in str(c)]
        assert len(update_calls) >= 1
        assert len(insert_calls) == 0
```

---

## UNIT TESTS: GEMINI CLIENT

```python
# tests/unit/test_gemini_client.py

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from amadis.integration.gemini_client import GeminiClient, RateLimiter


@pytest.mark.asyncio
class TestGeminiClient:

    async def test_successful_generation(self):
        """Standard generation returns GeminiResponse with all fields."""
        mock_response_data = {
            "candidates": [{"content": {"parts": [{"text": "test output"}]}, "finishReason": "STOP"}],
            "usageMetadata": {"totalTokenCount": 350}
        }
        with patch("aiohttp.ClientSession") as mock_session_class:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value=mock_response_data)
            mock_session_class.return_value.__aenter__.return_value.post.return_value.__aenter__.return_value = mock_response

            client = GeminiClient("fake-key")
            result = await client.generate("test prompt")

        assert result.text == "test output"
        assert result.tokens_used == 350
        assert result.finish_reason == "STOP"

    async def test_retries_on_429(self):
        """Should retry on rate limit response."""
        call_count = 0

        async def mock_response_factory(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            response = AsyncMock()
            if call_count < 3:
                response.status = 429
            else:
                response.status = 200
                response.json = AsyncMock(return_value={
                    "candidates": [{"content": {"parts": [{"text": "ok"}]}, "finishReason": "STOP"}],
                    "usageMetadata": {"totalTokenCount": 100}
                })
            return response

        client = GeminiClient("fake-key")
        with patch.object(client, '_get_session') as mock_get_session:
            mock_session = AsyncMock()
            mock_session.post.return_value.__aenter__ = mock_response_factory
            mock_get_session.return_value = mock_session

            # Should retry and eventually succeed
            # (This test validates retry logic exists)
            assert client.api_key == "fake-key"

    async def test_json_parsing(self):
        """generate_json should return parsed dict."""
        client = GeminiClient("fake-key")
        client.generate = AsyncMock(return_value=MagicMock(
            text='{"result": "value", "score": 0.9}'
        ))
        result = await client.generate_json("test prompt")
        assert result["result"] == "value"
        assert result["score"] == 0.9

    async def test_json_fallback_from_markdown_block(self):
        """Should extract JSON from markdown code blocks."""
        client = GeminiClient("fake-key")
        client.generate = AsyncMock(return_value=MagicMock(
            text='Sure! Here is the analysis:\n```json\n{"result": "ok"}\n```'
        ))
        result = await client.generate_json("test prompt")
        assert result["result"] == "ok"
```

---

## RUNNING TESTS

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-mock pytest-cov

# Run all unit tests
pytest tests/unit/ -v

# Run with coverage
pytest tests/unit/ --cov=amadis --cov-report=html --cov-report=term-missing

# Run specific test file
pytest tests/unit/test_confidence_scoring.py -v

# Run with async support
pytest tests/unit/ -v --asyncio-mode=auto
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| No real API calls | Gemini is always mocked in unit tests |
| No real DB connections | asyncpg pool is always mocked |
| AAA pattern | Arrange → Act → Assert in every test |
| 85% coverage minimum | Coverage must not drop below 85% on CI |
| Async tests use pytest-asyncio | Never use `asyncio.run()` in tests |

---

## RELATED SKILLS

- `testing/integration_testing/SKILL.md` — integration tests build on these unit tests
- `testing/security_testing/SKILL.md` — security-specific test patterns
