---
name: parallel-execution-engine
description: >
  The core async parallel execution engine for AMADIS. Handles running 100-200
  agents concurrently using Python asyncio, worker pools, batching, and
  intelligent scheduling. Read this skill when implementing or debugging the
  parallel agent execution layer. Always read MASTER_SKILL.md first.
---

# Parallel Execution Engine
## Skill: core/parallel_execution_engine

**Prerequisites:** `MASTER_SKILL.md`, `core/meta_controller`
**Referenced by:** `core/meta_controller`, `core/agent_cluster_architecture`
**References:** `integration/gemini_api`, `core/ledger_system`, `memory/memory_system`

---

## 1. DESIGN PRINCIPLES

The parallel execution engine is the performance backbone of AMADIS.

Core rules:
- ALL selected agents run concurrently via `asyncio.gather`
- No agent waits for another unless it explicitly depends on that agent's output
- Worker pools prevent resource exhaustion
- Batching groups structurally similar Gemini calls to reduce API overhead
- Timeouts are enforced per-agent — a slow agent NEVER blocks the pipeline
- Results are streamed to memory as they complete (don't wait for all)

---

## 2. CORE EXECUTION ENGINE

```python
import asyncio
import time
from typing import Any, Callable, Coroutine
from dataclasses import dataclass, field
from enum import Enum

class ExecutionStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    SKIPPED = "skipped"

@dataclass
class AgentTask:
    agent: AgentDefinition
    input_data: dict
    priority: float = 1.0
    timeout: float = 30.0
    status: ExecutionStatus = ExecutionStatus.PENDING
    start_time: float = 0.0
    end_time: float = 0.0
    result: AgentOutput | None = None
    error: Exception | None = None

class ParallelExecutor:
    """
    High-performance async parallel executor for AMADIS agents.
    
    Features:
    - asyncio.gather for true concurrency
    - Semaphore-based concurrency control
    - Per-agent timeout enforcement
    - Stream results as they complete
    - Automatic retry on transient failures
    - Batch Gemini calls for efficiency
    """
    
    def __init__(self, config: ExecutorConfig):
        self.config = config
        # Semaphore limits concurrent Gemini calls to stay under rate limit
        self._gemini_semaphore = asyncio.Semaphore(config.max_concurrent_gemini_calls)
        # Semaphore limits total concurrent agents (memory protection)
        self._agent_semaphore = asyncio.Semaphore(config.max_concurrent_agents)
        self._result_cache: dict[str, AgentOutput] = {}
        self.metrics = ExecutionMetrics()
    
    async def run(
        self, 
        selected_agents: list[tuple[AgentDefinition, float]],
        intent: ExtractedIntent,
        stream_callback: Callable[[AgentOutput], None] | None = None
    ) -> ExecutionResults:
        """
        Main parallel execution method.
        
        Args:
            selected_agents: List of (agent, relevance_score) tuples
            intent: Extracted and expanded user intent
            stream_callback: Optional callback fired as each agent completes
            
        Returns:
            ExecutionResults with all agent outputs, timing, and metrics
        """
        
        start_time = time.monotonic()
        
        # Build task list
        tasks = [
            AgentTask(
                agent=agent,
                input_data=self._build_agent_input(agent, intent),
                priority=score,
                timeout=self.config.agent_timeout_seconds
            )
            for agent, score in selected_agents
        ]
        
        # Group tasks for batching (agents with similar prompts)
        batches = self._batch_tasks(tasks)
        
        # Execute all batches in parallel
        all_coroutines = []
        for batch in batches:
            if len(batch) == 1:
                # Single task — direct execution
                all_coroutines.append(
                    self._execute_single_task(batch[0], stream_callback)
                )
            else:
                # Multiple similar tasks — batch Gemini call
                all_coroutines.append(
                    self._execute_batch(batch, stream_callback)
                )
        
        # Fire all coroutines simultaneously
        results_nested = await asyncio.gather(
            *all_coroutines,
            return_exceptions=True  # Don't let one failure kill all
        )
        
        # Flatten results
        all_results = []
        for result in results_nested:
            if isinstance(result, list):
                all_results.extend(result)
            elif isinstance(result, AgentOutput):
                all_results.append(result)
            elif isinstance(result, Exception):
                self.metrics.record_failure(result)
        
        elapsed = time.monotonic() - start_time
        self.metrics.record_run(len(tasks), len(all_results), elapsed)
        
        return ExecutionResults(
            outputs=all_results,
            total_agents=len(tasks),
            successful_agents=len([r for r in all_results if r.confidence_score > 0]),
            elapsed_seconds=elapsed,
            metrics=self.metrics.snapshot()
        )
    
    async def _execute_single_task(
        self,
        task: AgentTask,
        callback: Callable | None
    ) -> AgentOutput:
        """Execute one agent with timeout and retry"""
        
        async with self._agent_semaphore:
            task.status = ExecutionStatus.RUNNING
            task.start_time = time.monotonic()
            
            for attempt in range(self.config.max_retries):
                try:
                    result = await asyncio.wait_for(
                        self._run_agent(task),
                        timeout=task.timeout
                    )
                    task.status = ExecutionStatus.COMPLETED
                    task.result = result
                    task.end_time = time.monotonic()
                    
                    if callback:
                        callback(result)
                    
                    return result
                    
                except asyncio.TimeoutError:
                    task.status = ExecutionStatus.TIMEOUT
                    self.metrics.record_timeout(task.agent.agent_id)
                    break
                    
                except TransientError:
                    if attempt < self.config.max_retries - 1:
                        await asyncio.sleep(
                            self.config.retry_backoff_base ** attempt
                        )
                    continue
                    
                except Exception as e:
                    task.status = ExecutionStatus.FAILED
                    task.error = e
                    break
            
            # Return failure output
            return self._build_failure_output(task)
    
    async def _execute_batch(
        self,
        tasks: list[AgentTask],
        callback: Callable | None
    ) -> list[AgentOutput]:
        """
        Execute multiple structurally similar agents in a single batched Gemini call.
        Saves API calls when agents share the same input structure.
        
        Example: All 5 "domain knowledge" agents can be batched into one prompt
        that asks Gemini to answer from 5 different expert perspectives.
        """
        
        async with self._gemini_semaphore:
            batch_prompt = self._build_batch_prompt(tasks)
            
            response = await self.gemini_client.call(
                stage="batch_execution",
                prompt=batch_prompt,
                output_format="json"
            )
            
            # Parse batch response into individual outputs
            outputs = []
            for task, agent_response in zip(tasks, response.get("agent_responses", [])):
                output = AgentOutput(
                    agent_id=task.agent.agent_id,
                    analysis=agent_response.get("analysis", ""),
                    key_findings=agent_response.get("key_findings", []),
                    risks_identified=agent_response.get("risks", []),
                    confidence_score=agent_response.get("confidence", 0.5),
                    data_gaps=agent_response.get("data_gaps", []),
                    recommended_next_agents=agent_response.get("next_agents", [])
                )
                outputs.append(output)
                
                if callback:
                    callback(output)
            
            return outputs
    
    async def _run_agent(self, task: AgentTask) -> AgentOutput:
        """
        Execute a single agent via Gemini API.
        Uses semaphore to respect rate limits.
        """
        
        async with self._gemini_semaphore:
            # Build the agent-specific prompt
            full_prompt = self._build_agent_prompt(task)
            
            # Call Gemini (see: integration/gemini_api for prompt patterns)
            response = await self.gemini_client.call(
                stage=f"agent_{task.agent.cluster.value}",
                prompt=full_prompt,
                output_format="json",
                temperature=0.3  # Low temp for consistent analysis
            )
            
            return AgentOutput(
                agent_id=task.agent.agent_id,
                agent_cluster=task.agent.cluster.value,
                input_received=str(task.input_data),
                analysis=response.get("analysis", ""),
                key_findings=response.get("key_findings", []),
                risks_identified=response.get("risks", []),
                confidence_score=float(response.get("confidence", 0.5)),
                data_gaps=response.get("data_gaps", []),
                recommended_next_agents=response.get("next_agents", []),
                timestamp=datetime.utcnow().isoformat(),
                gemini_calls_made=1,
                tokens_used=response.get("tokens_used", 0)
            )
    
    def _batch_tasks(self, tasks: list[AgentTask]) -> list[list[AgentTask]]:
        """
        Groups tasks that can be batched (same cluster, similar input structure).
        
        Batching rules:
        - Max 5 tasks per batch (Gemini context window consideration)
        - Only batch same-cluster agents
        - Only batch when inputs share > 70% structure
        - NEVER batch Risk agents (they must be independent and thorough)
        """
        
        batches = []
        processed = set()
        
        for i, task in enumerate(tasks):
            if i in processed:
                continue
            
            # Risk agents always run alone
            if task.agent.cluster == AgentCluster.RISK:
                batches.append([task])
                processed.add(i)
                continue
            
            # Find compatible batch partners
            batch = [task]
            processed.add(i)
            
            for j, other_task in enumerate(tasks[i+1:], i+1):
                if j in processed:
                    continue
                if len(batch) >= 5:
                    break
                if self._are_batchable(task, other_task):
                    batch.append(other_task)
                    processed.add(j)
            
            batches.append(batch)
        
        return batches
    
    def _are_batchable(self, t1: AgentTask, t2: AgentTask) -> bool:
        """Two tasks are batchable if same cluster and similar input"""
        return (
            t1.agent.cluster == t2.agent.cluster and
            t1.agent.cluster != AgentCluster.RISK and
            t1.input_data.get("query_type") == t2.input_data.get("query_type")
        )
    
    def _build_batch_prompt(self, tasks: list[AgentTask]) -> str:
        """
        Build a single Gemini prompt that handles multiple agents.
        Each agent is framed as a different expert persona.
        """
        
        personas = "\n".join([
            f"EXPERT {i+1} ({task.agent.name}): {task.agent.specialization}"
            for i, task in enumerate(tasks)
        ])
        
        base_input = tasks[0].input_data
        
        return f"""You are a multi-perspective analysis system.
        
QUERY: {base_input['user_query']}
CONTEXT: {base_input['context']}

Analyze this from {len(tasks)} expert perspectives:
{personas}

Return JSON with responses for each expert:
{{
  "agent_responses": [
    {{
      "expert_index": 1,
      "analysis": "...",
      "key_findings": ["...", "..."],
      "risks": ["...", "..."],
      "confidence": 0.85,
      "data_gaps": ["..."],
      "next_agents": ["agent_id_1", "agent_id_2"]
    }},
    ...
  ]
}}

Each expert MUST:
- Stay strictly within their domain of expertise
- Be brutally honest — no optimism bias
- Identify at least 2 concrete risks
- Flag any data gaps honestly"""
```

---

## 3. DEPENDENCY GRAPH EXECUTION

Some agents depend on outputs from previous agents. The dependency resolver handles this:

```python
class DependencyGraphExecutor:
    """
    Handles agents that depend on other agents' outputs.
    
    Example dependency chain:
    Market Agent → depends on → Domain Knowledge Agent output
    Risk Agent → depends on → Market Agent + Feasibility Agent outputs
    Synthesis Agent → depends on → ALL agent outputs
    """
    
    def __init__(self, base_executor: ParallelExecutor):
        self.base = base_executor
        self._result_store: dict[str, AgentOutput] = {}
    
    async def run_with_dependencies(
        self, 
        tasks: list[AgentTask]
    ) -> list[AgentOutput]:
        """
        Topological sort + parallel execution per level.
        
        Level 0: Independent agents (no deps) — run in parallel
        Level 1: Agents depending on Level 0 — run after Level 0 completes
        Level 2: Agents depending on Level 1 — run after Level 1 completes
        """
        
        graph = self._build_dependency_graph(tasks)
        levels = self._topological_levels(graph)
        
        all_results = []
        
        for level_tasks in levels:
            # Inject resolved dependencies into task inputs
            for task in level_tasks:
                task.input_data['dependency_outputs'] = {
                    dep_id: self._result_store[dep_id]
                    for dep_id in task.dependencies
                    if dep_id in self._result_store
                }
            
            # Execute this level in parallel
            level_results = await self.base.run(
                [(t.agent, t.priority) for t in level_tasks],
                ExtractedIntent(**level_tasks[0].input_data)
            )
            
            # Store results for downstream agents
            for result in level_results.outputs:
                self._result_store[result.agent_id] = result
            
            all_results.extend(level_results.outputs)
        
        return all_results
    
    def _topological_levels(
        self, 
        graph: dict[str, list[str]]
    ) -> list[list[AgentTask]]:
        """Kahn's algorithm — returns tasks grouped by execution level"""
        # Standard topological sort implementation
        in_degree = {node: 0 for node in graph}
        for node, deps in graph.items():
            for dep in deps:
                in_degree[dep] = in_degree.get(dep, 0) + 1
        
        queue = [node for node, degree in in_degree.items() if degree == 0]
        levels = []
        
        while queue:
            levels.append(queue[:])
            next_queue = []
            for node in queue:
                for neighbor in graph.get(node, []):
                    in_degree[neighbor] -= 1
                    if in_degree[neighbor] == 0:
                        next_queue.append(neighbor)
            queue = next_queue
        
        return levels
```

---

## 4. EXECUTION METRICS & MONITORING

```python
@dataclass
class ExecutionMetrics:
    total_runs: int = 0
    total_agents_executed: int = 0
    total_failures: int = 0
    total_timeouts: int = 0
    total_cache_hits: int = 0
    avg_execution_time: float = 0.0
    p95_execution_time: float = 0.0
    gemini_calls_saved_by_batching: int = 0
    
    _execution_times: list[float] = field(default_factory=list)
    
    def record_run(self, total: int, successful: int, elapsed: float):
        self.total_runs += 1
        self.total_agents_executed += total
        self.total_failures += (total - successful)
        self._execution_times.append(elapsed)
        
        # Update rolling averages
        n = len(self._execution_times)
        self.avg_execution_time = sum(self._execution_times) / n
        
        if n >= 20:
            sorted_times = sorted(self._execution_times[-100:])
            self.p95_execution_time = sorted_times[int(len(sorted_times) * 0.95)]
    
    def record_timeout(self, agent_id: str):
        self.total_timeouts += 1
    
    def record_failure(self, error: Exception):
        self.total_failures += 1
    
    def snapshot(self) -> dict:
        return {
            "total_runs": self.total_runs,
            "success_rate": (self.total_agents_executed - self.total_failures) / max(self.total_agents_executed, 1),
            "avg_execution_time_seconds": round(self.avg_execution_time, 2),
            "p95_execution_time_seconds": round(self.p95_execution_time, 2),
            "timeout_rate": self.total_timeouts / max(self.total_agents_executed, 1),
            "cache_hit_rate": self.total_cache_hits / max(self.total_agents_executed, 1)
        }
```

---

## 5. CONFIGURATION

```python
@dataclass
class ExecutorConfig:
    # Concurrency limits
    max_concurrent_agents: int = 40
    max_concurrent_gemini_calls: int = 10  # Stay under Gemini free tier (60 RPM)
    
    # Timeout settings
    agent_timeout_seconds: float = 30.0
    batch_timeout_seconds: float = 45.0
    total_pipeline_timeout: float = 120.0
    
    # Retry settings
    max_retries: int = 3
    retry_backoff_base: float = 1.5
    retry_jitter_max: float = 2.0
    
    # Batching
    enable_batching: bool = True
    max_batch_size: int = 5
    batch_similarity_threshold: float = 0.7
    
    # Caching
    enable_result_cache: bool = True
    cache_ttl_seconds: int = 3600
    cache_max_entries: int = 1000
    
    # Rate limiting
    gemini_rpm_limit: int = 55  # Free tier: 60 RPM, buffer of 5
    rate_limit_window_seconds: float = 60.0
```

---

## 6. CROSS-REFERENCES

- For agent definitions → `core/agent_cluster_architecture`
- For Gemini API call patterns → `integration/gemini_api`
- For error handling details → `core/meta_controller`
- For result storage → `memory/memory_system`
- For run tracking → `core/ledger_system`
