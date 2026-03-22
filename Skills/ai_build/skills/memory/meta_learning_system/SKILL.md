# SKILL: Meta-Learning System
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `memory/meta_learning_system`
**Version:** 1.0.0
**Scope:** System-Level Intelligence: Learning Which Agents, Flows, and Strategies Win

---

## CROSS-REFERENCES (Read These Skills First)
- `memory/memory_system/SKILL.md` — Meta-learning reads all four memory tiers
- `memory/agent_evolution_system/SKILL.md` — Meta-learning triggers evolution cycles
- `core/meta_controller/SKILL.md` — Meta-learning informs Meta Controller's decisions
- `core/parallel_execution_engine/SKILL.md` — Learning which agent sets produce best results
- `reasoning/cross_agent_debate/SKILL.md` — Learning which debate configurations are most productive
- `core/ledger_system/SKILL.md` — Every meta-learning decision is ledger-recorded

---

## PURPOSE

Individual agents improving via evolution is micro-level improvement. Meta-learning is **macro-level improvement** — it learns which combinations of agents, debate configurations, reasoning depths, and execution flows produce the highest quality decisions across the entire system.

Where agent evolution says "this agent's prompt is wrong," meta-learning says "this entire agent cluster is wrong for this type of problem."

**Three core questions meta-learning answers:**
1. Which agents are truly useful (vs. theoretically useful but empirically useless)?
2. Which execution flows produce the best outcomes for each domain?
3. What system-level adjustments should be made based on aggregate performance data?

---

## WHAT META-LEARNING TRACKS

### Agent-Level Metrics
```python
@dataclass
class AgentMetrics:
    agent_id: str
    domain: str
    total_runs: int
    avg_confidence_contributed: float    # How much this agent's output lifted final score
    debate_win_rate: float               # % of debates where this agent's position was adopted
    self_critic_survival_rate: float     # % of outputs that survived self-critic without major revision
    knowledge_gap_rate: float            # % of runs where agent reported knowledge gap
    avg_token_cost: int                  # Average Gemini tokens consumed
    avg_execution_time_ms: int
    user_feedback_correlation: float     # Does user rating correlate with this agent running?
```

### Flow-Level Metrics
```python
@dataclass
class FlowMetrics:
    flow_id: str                         # Hash of agent sequence used
    domain: str
    agent_sequence: List[str]
    avg_final_confidence: float
    avg_debate_rounds_needed: int
    avg_critic_loops_needed: int
    avg_execution_time_ms: int
    user_satisfaction_rate: float
    failure_rate: float
    run_count: int
```

---

## CORE CLASS

```python
# amadis/meta_learning/meta_learning_system.py

import asyncio
import json
import hashlib
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict

class MetaLearningSystem:
    """
    Operates on aggregate data from all memory tiers.
    Produces system-level intelligence: which agents work,
    which flows win, and what the system should change next.
    """

    def __init__(self, memory_manager, evolution_system, meta_controller, ledger, pool):
        self.memory = memory_manager
        self.evolution = evolution_system
        self.meta_controller = meta_controller
        self.ledger = ledger
        self.pool = pool

    # ─────────────────────────────────────────────
    # AGENT UTILITY SCORING
    # ─────────────────────────────────────────────

    async def score_agent_utility(
        self,
        agent_id: str,
        domain: str,
        lookback_days: int = 30
    ) -> Dict:
        """
        Compute a composite utility score for an agent in a domain.
        This is the core signal for whether an agent is worth activating.
        """
        async with self.pool.acquire() as conn:
            cutoff = datetime.now(timezone.utc) - timedelta(days=lookback_days)

            # Confidence contribution
            conf_data = await conn.fetchrow(
                """
                SELECT
                    AVG((agent_outputs->$1->>'confidence')::float) as avg_conf,
                    COUNT(*) as run_count
                FROM episodic_memory
                WHERE agent_outputs ? $1
                  AND input_category = $2
                  AND created_at > $3
                """,
                agent_id, domain, cutoff
            )

            # Failure contribution
            failure_count = await conn.fetchval(
                """
                SELECT COUNT(*) FROM reflective_memory
                WHERE agent_responsible = $1
                  AND domain = $2
                  AND created_at > $3
                """,
                agent_id, domain, cutoff
            )

            # Token efficiency
            token_data = await conn.fetchrow(
                """
                SELECT AVG((agent_outputs->$1->>'tokens_used')::int) as avg_tokens
                FROM episodic_memory
                WHERE agent_outputs ? $1 AND input_category = $2 AND created_at > $3
                """,
                agent_id, domain, cutoff
            )

        run_count = int(conf_data['run_count'] or 0)
        if run_count < 3:
            return {"agent_id": agent_id, "utility_score": 0.5, "confidence": "low", "runs": run_count}

        avg_conf = float(conf_data['avg_conf'] or 0.5)
        failure_rate = int(failure_count) / max(run_count, 1)
        avg_tokens = float(token_data['avg_tokens'] or 500)

        # Composite utility score:
        # High confidence + low failures + low token cost = high utility
        token_efficiency = max(0, 1.0 - (avg_tokens / 2000))  # normalize against 2k token max
        utility = (avg_conf * 0.5) + ((1 - failure_rate) * 0.35) + (token_efficiency * 0.15)

        return {
            "agent_id": agent_id,
            "domain": domain,
            "utility_score": round(utility, 4),
            "avg_confidence": round(avg_conf, 3),
            "failure_rate": round(failure_rate, 3),
            "token_efficiency": round(token_efficiency, 3),
            "run_count": run_count,
            "confidence_in_score": "high" if run_count > 20 else "medium" if run_count > 5 else "low"
        }

    # ─────────────────────────────────────────────
    # FLOW OPTIMIZATION
    # ─────────────────────────────────────────────

    async def find_best_flow(self, domain: str) -> Optional[Dict]:
        """
        Identify the agent execution sequence that has historically
        produced the highest quality output for a domain.
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT
                    agents_activated,
                    AVG(confidence_score) as avg_conf,
                    AVG(execution_time_ms) as avg_time,
                    AVG(CASE WHEN user_feedback IS NOT NULL THEN user_feedback ELSE 3 END) as avg_feedback,
                    COUNT(*) as run_count
                FROM episodic_memory
                WHERE input_category = $1
                  AND confidence_score > 0.5
                GROUP BY agents_activated
                HAVING COUNT(*) >= 3
                ORDER BY avg_conf DESC, avg_feedback DESC
                LIMIT 10
                """,
                domain
            )

        if not rows:
            return None

        best = dict(rows[0])
        return {
            "domain": domain,
            "recommended_agent_sequence": best["agents_activated"],
            "avg_confidence": round(float(best["avg_conf"]), 3),
            "avg_execution_time_ms": int(best["avg_time"]),
            "avg_user_feedback": round(float(best["avg_feedback"]), 2),
            "run_count": best["run_count"]
        }

    # ─────────────────────────────────────────────
    # SYSTEM-LEVEL PATTERN DETECTION
    # ─────────────────────────────────────────────

    async def detect_system_patterns(self) -> Dict:
        """
        High-level analysis of system-wide trends.
        Returns actionable intelligence for Meta Controller.
        """
        async with self.pool.acquire() as conn:
            # Overall confidence trend (last 7 days vs prior 7 days)
            now = datetime.now(timezone.utc)
            week_ago = now - timedelta(days=7)
            two_weeks_ago = now - timedelta(days=14)

            recent_conf = await conn.fetchval(
                "SELECT AVG(confidence_score) FROM episodic_memory WHERE created_at > $1",
                week_ago
            )
            prior_conf = await conn.fetchval(
                "SELECT AVG(confidence_score) FROM episodic_memory WHERE created_at BETWEEN $1 AND $2",
                two_weeks_ago, week_ago
            )

            # Most active domains
            top_domains = await conn.fetch(
                """
                SELECT input_category, COUNT(*) as count, AVG(confidence_score) as avg_conf
                FROM episodic_memory
                WHERE created_at > $1
                GROUP BY input_category
                ORDER BY count DESC LIMIT 5
                """,
                week_ago
            )

            # Agents with deteriorating performance
            struggling_agents = await conn.fetch(
                """
                SELECT agent_responsible, COUNT(*) as failure_count, MAX(severity) as max_severity
                FROM reflective_memory
                WHERE created_at > $1 AND prevented_in_future = FALSE
                GROUP BY agent_responsible
                HAVING COUNT(*) >= 2
                ORDER BY failure_count DESC LIMIT 10
                """,
                week_ago
            )

            # Knowledge gap patterns
            gap_patterns = await conn.fetch(
                """
                SELECT unnest(knowledge_gaps_detected) as gap, COUNT(*) as frequency
                FROM episodic_memory
                WHERE created_at > $1 AND array_length(knowledge_gaps_detected, 1) > 0
                GROUP BY gap
                ORDER BY frequency DESC LIMIT 10
                """,
                week_ago
            )

        recent = float(recent_conf or 0)
        prior = float(prior_conf or 0)
        confidence_trend = "improving" if recent > prior + 0.02 else \
                          "declining" if recent < prior - 0.02 else "stable"

        return {
            "confidence_trend": confidence_trend,
            "recent_avg_confidence": round(recent, 3),
            "prior_avg_confidence": round(prior, 3),
            "top_active_domains": [dict(d) for d in top_domains],
            "agents_needing_evolution": [dict(a) for a in struggling_agents],
            "recurring_knowledge_gaps": [dict(g) for g in gap_patterns],
            "analysis_timestamp": now.isoformat()
        }

    # ─────────────────────────────────────────────
    # META-LEARNING CYCLE (FULL RUN)
    # ─────────────────────────────────────────────

    async def run_meta_learning_cycle(self) -> Dict:
        """
        Full meta-learning cycle. Should run periodically (e.g., every 50 sessions
        or every 24 hours, whichever comes first).

        Steps:
        1. Detect system patterns
        2. Score all agent utilities
        3. Trigger evolution for underperformers
        4. Update Meta Controller's agent selection weights
        5. Update procedural memory with best flows
        6. Write ledger entry
        """
        cycle_id = f"meta_cycle_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
        results = {"cycle_id": cycle_id, "actions_taken": []}

        # Step 1: System patterns
        patterns = await self.detect_system_patterns()
        results["system_patterns"] = patterns

        # Step 2: Score all known agents
        async with self.pool.acquire() as conn:
            known_agents = await conn.fetch(
                "SELECT DISTINCT agent_id, domain FROM agent_registry WHERE is_active = TRUE"
            )

        agent_scores = await asyncio.gather(*[
            self.score_agent_utility(row['agent_id'], row['domain'])
            for row in known_agents
        ])

        # Step 3: Trigger evolution for underperformers
        evolution_targets = [
            a for a in agent_scores
            if a['utility_score'] < 0.45 and a.get('run_count', 0) >= 5
        ]

        evolution_results = []
        for target in evolution_targets[:5]:  # Max 5 evolutions per cycle
            # Get representative test inputs for this domain
            test_inputs = await self._get_test_inputs_for_domain(target.get('domain', 'general'))
            result = await self.evolution.run_evolution_cycle(target['agent_id'], test_inputs)
            evolution_results.append(result)
            results["actions_taken"].append(f"EVOLVED: {target['agent_id']}")

        results["evolutions_triggered"] = len(evolution_results)
        results["evolution_results"] = evolution_results

        # Step 4: Update selection weights in Meta Controller
        weight_updates = {
            a['agent_id']: a['utility_score']
            for a in agent_scores
            if a.get('run_count', 0) >= 3
        }
        await self.meta_controller.update_agent_weights(weight_updates)
        results["actions_taken"].append(f"UPDATED_WEIGHTS: {len(weight_updates)} agents")

        # Step 5: Update procedural memory with best flows per domain
        domains = list(set(row['domain'] for row in known_agents))
        for domain in domains:
            best_flow = await self.find_best_flow(domain)
            if best_flow:
                await self.memory.store_procedure(
                    name=f"best_flow_{domain}",
                    domain=domain,
                    agent_sequence=best_flow["recommended_agent_sequence"],
                    prompt_templates={},
                    confidence=best_flow["avg_confidence"],
                    execution_time_ms=best_flow["avg_execution_time_ms"]
                )
        results["actions_taken"].append(f"UPDATED_FLOWS: {len(domains)} domains")

        # Step 6: Ledger entry
        await self.ledger.write({
            "event": "META_LEARNING_CYCLE_COMPLETE",
            "cycle_id": cycle_id,
            "agents_scored": len(agent_scores),
            "evolutions_triggered": len(evolution_results),
            "confidence_trend": patterns["confidence_trend"],
            "actions_taken": results["actions_taken"]
        })

        return results

    # ─────────────────────────────────────────────
    # HELPER
    # ─────────────────────────────────────────────

    async def _get_test_inputs_for_domain(self, domain: str) -> List[str]:
        """Pull representative past inputs to use as evolution test cases."""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT user_input FROM episodic_memory
                WHERE input_category = $1 AND confidence_score BETWEEN 0.4 AND 0.7
                ORDER BY RANDOM() LIMIT 5
                """,
                domain
            )
        inputs = [r['user_input'] for r in rows]
        if len(inputs) < 3:
            inputs += [
                f"I need advice on {domain} strategy",
                f"What are the risks in {domain}?",
                f"Give me a detailed plan for {domain}"
            ]
        return inputs[:5]
```

---

## META-LEARNING SCHEDULE

```python
# amadis/meta_learning/scheduler.py

import asyncio
from amadis.meta_learning.meta_learning_system import MetaLearningSystem

class MetaLearningScheduler:
    """
    Manages when meta-learning cycles run.
    Triggers: every 50 sessions OR every 24 hours, whichever first.
    """

    def __init__(self, meta_learning: MetaLearningSystem, pool):
        self.meta_learning = meta_learning
        self.pool = pool
        self._session_counter = 0
        self._last_cycle = None

    async def on_session_complete(self):
        self._session_counter += 1
        should_run = self._session_counter >= 50
        if self._last_cycle:
            hours_since = (datetime.now(timezone.utc) - self._last_cycle).total_seconds() / 3600
            should_run = should_run or hours_since >= 24

        if should_run:
            self._session_counter = 0
            self._last_cycle = datetime.now(timezone.utc)
            asyncio.create_task(self.meta_learning.run_meta_learning_cycle())

    async def force_run(self):
        """Force a meta-learning cycle immediately."""
        return await self.meta_learning.run_meta_learning_cycle()
```

---

## AGENT REGISTRY TABLE

```sql
CREATE TABLE agent_registry (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id VARCHAR(100) UNIQUE NOT NULL,
    agent_name VARCHAR(255) NOT NULL,
    cluster VARCHAR(50) NOT NULL,          -- KNOWLEDGE, REASONING, RISK, ANALYSIS, etc.
    domain VARCHAR(100),
    selection_weight FLOAT DEFAULT 0.5,    -- Updated by meta-learning
    is_active BOOLEAN DEFAULT TRUE,
    total_runs INTEGER DEFAULT 0,
    avg_confidence FLOAT DEFAULT 0.5,
    last_evolved TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_registry_cluster ON agent_registry(cluster, is_active);
CREATE INDEX idx_registry_weight ON agent_registry(selection_weight DESC);
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| Minimum 3 runs before scoring | Never score an agent's utility with fewer than 3 data points |
| No live system changes mid-session | Meta-learning runs between sessions, never during |
| Evolution cap per cycle | Maximum 5 agents evolved per cycle to prevent cascading instability |
| Rollback safety | If 2+ agents evolved in same cycle all regress, halt further evolutions |
| Ledger every cycle | Every meta-learning cycle writes a complete ledger entry |

---

## RELATED SKILLS

- `memory/memory_system/SKILL.md` — source of all performance data
- `memory/agent_evolution_system/SKILL.md` — triggered by meta-learning for underperformers
- `core/meta_controller/SKILL.md` — receives weight updates from meta-learning
- `core/ledger_system/SKILL.md` — all meta-learning cycles must be ledger-recorded
