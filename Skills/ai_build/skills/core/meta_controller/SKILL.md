---
name: meta-controller
description: >
  The Meta Controller (God Agent) — the master orchestrator of all agents in AMADIS.
  Read this skill when implementing or modifying the central control layer that
  breaks down tasks, allocates agents, resolves conflicts, manages flow, and
  ensures all 100-200 agents work in coordinated parallel. This is the brain of
  the entire system. Always read MASTER_SKILL.md before this skill.
---

# Meta Controller — God Agent
## Skill: core/meta_controller

**Prerequisites:** `MASTER_SKILL.md`
**Used by:** All other skills — Meta Controller is the entry point for every request
**References:** `core/parallel_execution_engine`, `core/agent_cluster_architecture`, `core/dynamic_agent_generation`, `core/intent_context_extraction`, `core/ledger_system`

---

## 1. ROLE DEFINITION

The Meta Controller is the single coordinating intelligence that:
- Receives every user request
- Analyzes it against the full agent registry
- Scores each agent's relevance (0.0–1.0)
- Activates only relevant agents (score ≥ 0.6)
- Dispatches them in parallel
- Collects results
- Resolves contradictions between agent outputs
- Manages the entire execution pipeline

The Meta Controller NEVER does domain analysis itself — it delegates to specialist agents. Its job is **coordination, not cognition**.

---

## 2. META CONTROLLER ARCHITECTURE

```python
class MetaController:
    """
    Central orchestrator for AMADIS multi-agent system.
    This is the ONLY entry point for all user requests.
    """
    
    def __init__(self, config: MetaControllerConfig):
        self.agent_registry: AgentRegistry = AgentRegistry()
        self.relevance_engine: RelevanceEngine = RelevanceEngine()
        self.parallel_executor: ParallelExecutor = ParallelExecutor()
        self.conflict_resolver: ConflictResolver = ConflictResolver()
        self.ledger: LedgerSystem = LedgerSystem()
        self.memory: MemorySystem = MemorySystem()
        self.gemini_client: GeminiClient = GeminiClient()
        self.db: DatabaseConnection = DatabaseConnection()
        
    async def process(self, user_input: UserInput) -> SystemOutput:
        """Main entry point — processes every request end-to-end"""
        
        # Step 1: Open ledger entry
        run_id = await self.ledger.open_run(user_input)
        
        try:
            # Step 2: Intent extraction
            intent = await self.extract_intent(user_input)
            
            # Step 3: Agent selection
            selected = await self.select_agents(intent)
            
            # Step 4: Parallel execution
            results = await self.parallel_executor.run(selected, intent)
            
            # Step 5: Store intermediate results
            await self.memory.store_intermediate(run_id, results)
            
            # Step 6: Conflict resolution
            resolved = await self.conflict_resolver.resolve(results)
            
            # Step 7: Pipeline continuation (debate, critic, simulation, synthesis)
            final = await self.run_reasoning_pipeline(resolved, intent)
            
            # Step 8: Score output
            scored_output = await self.score_output(final)
            
            # Step 9: Close ledger
            await self.ledger.close_run(run_id, scored_output)
            
            # Step 10: Update learning store
            await self.memory.update_learning(run_id, scored_output)
            
            return scored_output
            
        except Exception as e:
            await self.ledger.record_error(run_id, e)
            raise MetaControllerException(f"Pipeline failed at run {run_id}: {e}")
```

---

## 3. AGENT REGISTRY

The registry maintains all 200 agents with their metadata:

```python
@dataclass
class AgentDefinition:
    agent_id: str              # Unique ID e.g. "career-001", "risk-medical-003"
    name: str                  # Human-readable name
    cluster: AgentCluster      # Which cluster: KNOWLEDGE, REASONING, RISK, etc.
    domain: str                # e.g. "medical", "finance", "technology"
    specialization: str        # Specific expertise within domain
    prompt_template: str       # The actual system prompt for this agent
    relevance_keywords: list[str]  # Keywords that trigger this agent
    cost_weight: float         # Relative cost (0.1–1.0) for rate limit budgeting
    avg_quality_score: float   # Running average of output quality (updated by evolution system)
    failure_count: int         # How many times this agent produced bad output
    last_updated: datetime     # When prompt was last evolved
    is_dynamic: bool           # Was this agent created dynamically for this session?

class AgentRegistry:
    """
    Manages all registered agents. Supports runtime agent injection
    for dynamically generated agents.
    """
    
    def __init__(self):
        self._agents: dict[str, AgentDefinition] = {}
        self._load_from_db()
    
    def _load_from_db(self):
        """Load all persisted agents from PostgreSQL on startup"""
        # Reads from: agents table in DB (see: integration/database_schema)
        pass
    
    def register(self, agent: AgentDefinition) -> None:
        """Register a new agent (static or dynamic)"""
        self._agents[agent.agent_id] = agent
        if not agent.is_dynamic:
            self._persist_to_db(agent)
    
    def get_all(self) -> list[AgentDefinition]:
        return list(self._agents.values())
    
    def get_by_cluster(self, cluster: AgentCluster) -> list[AgentDefinition]:
        return [a for a in self._agents.values() if a.cluster == cluster]
    
    def get_top_performers(self, n: int = 20) -> list[AgentDefinition]:
        """Get top N agents by quality score"""
        return sorted(
            self._agents.values(),
            key=lambda a: a.avg_quality_score,
            reverse=True
        )[:n]
```

---

## 4. RELEVANCE ENGINE

The Relevance Engine determines which agents to activate for a given request:

```python
class RelevanceEngine:
    """
    Scores all registered agents against the current query.
    Uses Gemini API for semantic scoring + keyword matching.
    """
    
    ACTIVATION_THRESHOLD = 0.6
    MAX_AGENTS_PER_RUN = 40  # Hard cap to prevent token explosion
    
    async def score_agents(
        self,
        intent: ExtractedIntent,
        all_agents: list[AgentDefinition]
    ) -> list[tuple[AgentDefinition, float]]:
        """
        Returns agents with their relevance scores, sorted descending.
        """
        
        # Step 1: Fast keyword pre-filter (synchronous, no API call)
        keyword_candidates = self._keyword_prefilter(intent, all_agents)
        
        # Step 2: Semantic scoring via Gemini (only on pre-filtered set)
        scored = await self._semantic_score(intent, keyword_candidates)
        
        # Step 3: Cluster balance enforcement
        balanced = self._enforce_cluster_balance(scored)
        
        # Step 4: Apply quality weight
        weighted = self._apply_quality_weight(balanced)
        
        return sorted(weighted, key=lambda x: x[1], reverse=True)
    
    def _keyword_prefilter(
        self, 
        intent: ExtractedIntent, 
        agents: list[AgentDefinition]
    ) -> list[AgentDefinition]:
        """Fast O(n) keyword matching — eliminates obviously irrelevant agents"""
        keywords = set(intent.keywords + intent.domain_hints)
        
        scored = []
        for agent in agents:
            agent_keywords = set(agent.relevance_keywords)
            overlap = len(keywords & agent_keywords)
            if overlap > 0 or agent.cluster == AgentCluster.REASONING:
                # Always include reasoning agents
                scored.append(agent)
        return scored
    
    async def _semantic_score(
        self, 
        intent: ExtractedIntent, 
        agents: list[AgentDefinition]
    ) -> list[tuple[AgentDefinition, float]]:
        """Use Gemini to semantically score agent relevance"""
        
        # Build scoring prompt (see: integration/gemini_api for prompt patterns)
        prompt = self._build_scoring_prompt(intent, agents)
        
        response = await self.gemini_client.call(
            stage="relevance_scoring",
            prompt=prompt,
            output_format="json"
        )
        
        scores = response.get("agent_scores", {})
        
        return [
            (agent, scores.get(agent.agent_id, 0.0))
            for agent in agents
        ]
    
    def _build_scoring_prompt(
        self, 
        intent: ExtractedIntent, 
        agents: list[AgentDefinition]
    ) -> str:
        agent_list = "\n".join([
            f"- {a.agent_id}: {a.name} ({a.domain}) — specializes in: {a.specialization}"
            for a in agents
        ])
        
        return f"""You are an agent relevance scoring system.

USER QUERY ANALYSIS:
Core Goal: {intent.core_goal}
Domain: {intent.domain}
Hidden Intent: {intent.hidden_intent}
Key Constraints: {intent.constraints}

AVAILABLE AGENTS:
{agent_list}

For each agent, provide a relevance score from 0.0 to 1.0.
Score 1.0 = this agent is critical for answering this query
Score 0.0 = this agent has no relevance

Return ONLY valid JSON:
{{
  "agent_scores": {{
    "agent_id_1": 0.85,
    "agent_id_2": 0.3,
    ...
  }},
  "reasoning": "brief explanation of top selections"
}}"""
    
    def _enforce_cluster_balance(
        self, 
        scored: list[tuple[AgentDefinition, float]]
    ) -> list[tuple[AgentDefinition, float]]:
        """
        Ensure minimum representation from each critical cluster.
        Even if relevance score is 0.55, include at least 2 agents
        from Risk and Reasoning clusters.
        """
        result = [(a, s) for a, s in scored if s >= self.ACTIVATION_THRESHOLD]
        
        # Enforce minimum risk agents
        risk_agents = [a for a, s in result if a.cluster == AgentCluster.RISK]
        if len(risk_agents) < 2:
            # Force include top 2 risk agents regardless of threshold
            all_risk = [(a, s) for a, s in scored if a.cluster == AgentCluster.RISK]
            all_risk.sort(key=lambda x: x[1], reverse=True)
            for agent, score in all_risk[:2]:
                if (agent, score) not in result:
                    result.append((agent, score))
        
        # Cap at MAX_AGENTS_PER_RUN
        result.sort(key=lambda x: x[1], reverse=True)
        return result[:self.MAX_AGENTS_PER_RUN]
    
    def _apply_quality_weight(
        self,
        scored: list[tuple[AgentDefinition, float]]
    ) -> list[tuple[AgentDefinition, float]]:
        """Adjust score by agent's historical quality"""
        return [
            (agent, score * (0.7 + 0.3 * agent.avg_quality_score))
            for agent, score in scored
        ]
```

---

## 5. CONFLICT RESOLVER

When agents disagree, the Conflict Resolver determines truth:

```python
class ConflictResolver:
    """
    Detects and resolves contradictions between agent outputs.
    Uses structured debate protocol (see: reasoning/cross_agent_debate).
    """
    
    CONFLICT_THRESHOLD = 0.4  # Confidence delta that triggers conflict detection
    
    async def resolve(
        self, 
        agent_results: list[AgentOutput]
    ) -> ResolvedAnalysis:
        """
        Main resolution pipeline:
        1. Detect conflicts
        2. Classify conflict type
        3. Route to appropriate resolution strategy
        4. Produce unified analysis
        """
        
        conflicts = self._detect_conflicts(agent_results)
        
        if not conflicts:
            return self._merge_agreements(agent_results)
        
        # For each conflict group, run debate
        resolution_tasks = [
            self._resolve_conflict_group(group)
            for group in conflicts
        ]
        
        resolved_groups = await asyncio.gather(*resolution_tasks)
        
        return self._synthesize_resolutions(resolved_groups, agent_results)
    
    def _detect_conflicts(
        self, 
        results: list[AgentOutput]
    ) -> list[ConflictGroup]:
        """
        Detects contradictions in:
        - Risk assessments (one says high risk, another says low)
        - Feasibility claims (one says feasible, another says not)
        - Timeline estimates (wildly different projections)
        - Recommendation direction (do X vs don't do X)
        """
        conflicts = []
        
        # Group by topic/claim area
        claim_groups = self._group_by_claim_topic(results)
        
        for topic, agent_claims in claim_groups.items():
            if self._has_contradiction(agent_claims):
                conflicts.append(ConflictGroup(
                    topic=topic,
                    conflicting_agents=agent_claims,
                    conflict_type=self._classify_conflict(agent_claims)
                ))
        
        return conflicts
    
    async def _resolve_conflict_group(
        self, 
        group: ConflictGroup
    ) -> ConflictResolution:
        """
        Routes conflict to appropriate resolver:
        - Factual conflict → evidence-based resolution
        - Opinion conflict → weighted averaging by agent quality score
        - Risk conflict → always prefer higher risk estimate (safety-first)
        - Temporal conflict → use range + most probable scenario
        """
        
        if group.conflict_type == ConflictType.FACTUAL:
            return await self._resolve_by_evidence(group)
        elif group.conflict_type == ConflictType.RISK:
            return self._resolve_risk_conservatively(group)
        elif group.conflict_type == ConflictType.TEMPORAL:
            return self._resolve_temporal_with_range(group)
        else:
            return await self._resolve_by_debate(group)
```

---

## 6. TASK BREAKDOWN ENGINE

Before routing to agents, Meta Controller breaks complex queries into sub-tasks:

```python
class TaskBreakdownEngine:
    """
    Decomposes complex user queries into discrete, agent-assignable tasks.
    Prevents agent overload by ensuring each agent gets a focused sub-question.
    """
    
    async def breakdown(self, intent: ExtractedIntent) -> list[SubTask]:
        """
        Example:
        Input: "I want to become a doctor and also run a medical startup"
        Output: [
            SubTask(id="t1", focus="medical career path analysis"),
            SubTask(id="t2", focus="medical startup feasibility"),
            SubTask(id="t3", focus="dual career path conflict analysis"),
            SubTask(id="t4", focus="timeline for both goals"),
            SubTask(id="t5", focus="financial requirements for both"),
            SubTask(id="t6", focus="risk analysis of pursuing both simultaneously")
        ]
        """
        
        prompt = f"""You are a task decomposition system.

USER GOAL: {intent.core_goal}
CONTEXT: {intent.expanded_context}

Break this into discrete analytical sub-tasks.
Each sub-task should be:
- Answerable by a single specialist agent
- Specific and bounded in scope
- Non-redundant with other sub-tasks

Return JSON:
{{
  "sub_tasks": [
    {{"id": "t1", "focus": "...", "required_cluster": "KNOWLEDGE|RISK|REASONING|ANALYSIS|SIMULATION"}},
    ...
  ]
}}"""
        
        response = await self.gemini_client.call("task_breakdown", prompt)
        return [SubTask(**t) for t in response["sub_tasks"]]
```

---

## 7. META CONTROLLER CONFIGURATION

```python
@dataclass
class MetaControllerConfig:
    # Agent execution
    max_parallel_agents: int = 40
    agent_timeout_seconds: int = 30
    activation_threshold: float = 0.6
    
    # Retry logic
    max_retries: int = 3
    retry_backoff_base: float = 1.5
    
    # Quality gates
    min_confidence_threshold: float = 0.4
    force_risk_agent_count: int = 2
    force_reasoning_agent_count: int = 3
    
    # Debate settings
    debate_rounds: int = 3
    critic_loop_rounds: int = 2
    
    # Memory
    store_all_intermediate: bool = True
    learning_update_threshold: float = 0.7
    
    # Rate limiting
    gemini_calls_per_minute: int = 55  # Free tier: 60/min, keep buffer
    batch_similar_prompts: bool = True
    cache_ttl_seconds: int = 3600
```

---

## 8. ERROR HANDLING & RESILIENCE

```python
class MetaControllerErrorHandler:
    """
    Handles all failure modes in the orchestration pipeline.
    """
    
    async def handle_agent_failure(
        self, 
        agent: AgentDefinition, 
        error: Exception,
        run_id: str
    ) -> AgentOutput:
        """
        When an agent fails:
        1. Log to ledger
        2. Try backup agent from same cluster
        3. If no backup, mark gap in knowledge_gaps
        4. Never let one agent failure kill the whole pipeline
        """
        await self.ledger.record_agent_failure(run_id, agent.agent_id, str(error))
        
        # Try backup agent
        backup = self.registry.get_backup_agent(agent)
        if backup:
            return await backup.execute(agent.last_input)
        
        # Return null output with gap marker
        return AgentOutput(
            agent_id=agent.agent_id,
            analysis="AGENT_FAILED",
            data_gaps=[f"Analysis from {agent.name} unavailable due to error"],
            confidence_score=0.0
        )
    
    async def handle_gemini_rate_limit(self, retry_count: int) -> None:
        """Exponential backoff for rate limiting"""
        wait = (self.config.retry_backoff_base ** retry_count) + random.uniform(0, 1)
        await asyncio.sleep(wait)
    
    async def handle_timeout(
        self, 
        timed_out_agents: list[AgentDefinition],
        partial_results: list[AgentOutput]
    ) -> list[AgentOutput]:
        """
        When agents timeout:
        - Use partial results if quality > threshold
        - Mark timed-out agents in ledger
        - Increment failure count for those agents
        """
        pass
```

---

## 9. PERFORMANCE TARGETS

| Metric | Target | Notes |
|--------|--------|-------|
| Agent selection latency | < 2s | Includes Gemini scoring call |
| Parallel execution time | < 30s | For 15–40 active agents |
| Conflict resolution | < 5s | Synchronous where possible |
| Total pipeline (P95) | < 90s | End-to-end including debate |
| Total pipeline (P50) | < 45s | Typical response |
| Memory write latency | < 500ms | PostgreSQL async write |
| Ledger write latency | < 200ms | Append-only log |

---

## 10. CROSS-REFERENCES

- For parallel execution details → `core/parallel_execution_engine`
- For agent definitions → `core/agent_cluster_architecture`
- For dynamic agent creation → `core/dynamic_agent_generation`
- For intent extraction → `core/intent_context_extraction`
- For ledger format → `core/ledger_system`
- For database schema → `integration/database_schema`
- For Gemini prompt patterns → `integration/gemini_api`
- For conflict debate protocol → `reasoning/cross_agent_debate`
- For memory storage → `memory/memory_system`
