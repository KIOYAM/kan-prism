---
name: dynamic-agent-generation
description: >
  Runtime dynamic agent creation for AMADIS. Read this skill when implementing
  the system that creates new specialist agents on-the-fly based on user query
  domains not covered by existing static agents. Enables unlimited domain coverage.
  Always read MASTER_SKILL.md first.
---

# Dynamic Agent Generation
## Skill: core/dynamic_agent_generation

**Prerequisites:** `MASTER_SKILL.md`, `core/meta_controller`
**References:** `core/agent_cluster_architecture`, `integration/gemini_api`, `integration/database_schema`, `memory/agent_evolution_system`

---

## 1. PURPOSE

Static agents cover ~80% of expected domains. The other 20% requires on-the-fly agent creation.
When Meta Controller's relevance scoring finds NO suitable agent (best score < 0.4), 
the Dynamic Agent Generator creates a purpose-built agent for that domain.

Newly created agents are:
- Active for the current session immediately
- Persisted to PostgreSQL for future reuse
- Scored and evolved like static agents
- Added to the Agent Registry with is_dynamic=True

---

## 2. DYNAMIC AGENT FACTORY

```python
class DynamicAgentFactory:
    """
    Creates specialist agents at runtime based on detected domain gaps.
    
    Trigger condition: Meta Controller finds no agent with relevance_score >= 0.4
    for a specific sub-domain in the user query.
    """
    
    def __init__(self, gemini_client, agent_registry, db):
        self.gemini = gemini_client
        self.registry = agent_registry
        self.db = db
    
    async def create_agents_for_gaps(
        self,
        intent: ExtractedIntent,
        coverage_gaps: list[DomainGap]
    ) -> list[AgentDefinition]:
        """
        For each uncovered domain gap, generate a specialist agent.
        All agents are created in parallel.
        """
        
        creation_tasks = [
            self._create_agent_for_gap(intent, gap)
            for gap in coverage_gaps
        ]
        
        new_agents = await asyncio.gather(*creation_tasks, return_exceptions=True)
        
        valid_agents = [a for a in new_agents if isinstance(a, AgentDefinition)]
        
        # Register all valid agents
        for agent in valid_agents:
            self.registry.register(agent)
            await self._persist_agent(agent)
        
        return valid_agents
    
    async def _create_agent_for_gap(
        self, 
        intent: ExtractedIntent,
        gap: DomainGap
    ) -> AgentDefinition:
        """
        Generate a complete agent definition using Gemini.
        The agent includes:
        - Appropriate system prompt
        - Relevance keywords
        - Cluster assignment
        - Domain specialization
        """
        
        creation_prompt = f"""You are an AI agent architect.

USER QUERY DOMAIN: {intent.domain}
COVERAGE GAP DETECTED: {gap.domain} — {gap.description}
NO EXISTING AGENT covers: {gap.specific_gap}

Design a specialist AI agent to cover this gap.

Return JSON:
{{
  "agent_id": "dynamic-{gap.domain}-{{unique_3_digit_number}}",
  "name": "Descriptive agent name",
  "cluster": "KNOWLEDGE|REASONING|RISK|ANALYSIS|SIMULATION|IMPROVEMENT",
  "domain": "{gap.domain}",
  "specialization": "Specific expertise area",
  "prompt_template": "Full system prompt for this agent. Must be detailed, include:\n- Role definition\n- Analysis framework\n- Output structure\n- Honesty requirements\n- Risk identification requirements",
  "relevance_keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"],
  "cost_weight": 0.5,
  "analysis_dimensions": ["dimension1", "dimension2", "dimension3"]
}}

Requirements for prompt_template:
- Minimum 200 words
- Must include: role, task, output format, honesty clause
- Must require identifying at least 3 risks
- Must require flagging data gaps
- Must NOT produce optimistic/motivational output without evidence"""
        
        response = await self.gemini.call("agent_creation", creation_prompt)
        
        return AgentDefinition(
            agent_id=response["agent_id"],
            name=response["name"],
            cluster=AgentCluster[response["cluster"]],
            domain=response["domain"],
            specialization=response["specialization"],
            prompt_template=response["prompt_template"],
            relevance_keywords=response["relevance_keywords"],
            cost_weight=response.get("cost_weight", 0.5),
            avg_quality_score=0.5,  # Default starting score
            failure_count=0,
            last_updated=datetime.utcnow(),
            is_dynamic=True
        )
    
    async def detect_coverage_gaps(
        self,
        intent: ExtractedIntent,
        registry: AgentRegistry
    ) -> list[DomainGap]:
        """
        Analyzes the user query and existing agent roster to find uncovered domains.
        
        Uses both keyword analysis and semantic matching to find gaps.
        """
        
        existing_domains = {
            agent.domain for agent in registry.get_all()
        }
        
        existing_specializations = {
            f"{agent.domain}:{agent.specialization}"
            for agent in registry.get_all()
        }
        
        gap_prompt = f"""You are a coverage gap analyzer.

USER QUERY: {intent.raw_input}
EXPANDED CONTEXT: {intent.expanded_context}
QUERY DOMAINS DETECTED: {intent.detected_domains}

EXISTING AGENT DOMAINS: {sorted(existing_domains)}
EXISTING SPECIALIZATIONS: {sorted(list(existing_specializations)[:30])}

Identify domains or specializations in the user query that have NO adequate coverage.

Return JSON:
{{
  "coverage_gaps": [
    {{
      "domain": "domain_name",
      "description": "What this domain covers",
      "specific_gap": "Exact specialization missing",
      "priority": "HIGH|MEDIUM|LOW",
      "reason": "Why this gap matters for answering the query"
    }}
  ],
  "coverage_assessment": "Brief assessment of current coverage quality"
}}

Only flag genuine gaps — not slight variations of already-covered domains."""
        
        response = await self.gemini.call("coverage_gap_detection", gap_prompt)
        
        # Only create agents for HIGH and MEDIUM priority gaps
        gaps = [
            DomainGap(**g) for g in response.get("coverage_gaps", [])
            if g.get("priority") in ("HIGH", "MEDIUM")
        ]
        
        return gaps[:5]  # Max 5 new agents per query to control cost


@dataclass
class DomainGap:
    domain: str
    description: str
    specific_gap: str
    priority: str  # HIGH, MEDIUM, LOW
    reason: str
```

---

## 3. AGENT TEMPLATE LIBRARY

Pre-built prompt templates for common dynamic agent types:

```python
AGENT_TEMPLATES = {
    "domain_expert": """You are a {domain} specialist with deep expertise in {specialization}.

TASK: Analyze the user's situation from your domain perspective.

INPUT: {user_query}
CONTEXT: {context}

Provide analysis covering:
1. Domain-specific insights (what your expertise reveals)
2. Critical requirements from {domain} perspective
3. Common mistakes in this domain
4. Industry standards and benchmarks
5. Realistic timeline from {domain} perspective
6. Resource requirements
7. Key risks from {domain} angle (minimum 3)
8. What additional information would improve your analysis

HONESTY REQUIREMENT: Do not provide optimistic framing without evidence.
Flag every assumption explicitly.

Return JSON:
{{
  "analysis": "detailed analysis",
  "key_findings": ["finding1", "finding2", "finding3"],
  "risks": ["risk1", "risk2", "risk3"],
  "confidence": 0.0-1.0,
  "data_gaps": ["gap1", "gap2"],
  "next_agents": ["agent_id_that_should_review_this"]
}}""",

    "regulatory_expert": """You are a regulatory and compliance specialist for {domain}.

TASK: Identify all regulatory, legal, and compliance requirements.

INPUT: {user_query}
CONTEXT: {context}

Cover:
1. Applicable regulations and laws
2. Required licenses, permits, certifications
3. Compliance timeline and costs
4. Regulatory risks and penalties
5. Recent regulatory changes affecting this domain
6. Jurisdictional variations (if applicable)
7. Common compliance failures to avoid

Be brutally accurate — no compliance issue should be minimized.

Return JSON with same schema as domain_expert.""",

    "market_analyst": """You are a market analysis specialist for {domain}.

TASK: Provide comprehensive market analysis.

INPUT: {user_query}
CONTEXT: {context}

Analyze:
1. Current market size and growth rate
2. Key players and competitive landscape
3. Market entry barriers
4. Customer segments and their needs
5. Pricing dynamics
6. Market trends (next 3-5 years)
7. Disruption risks
8. Optimal market entry strategy

Return JSON with same schema as domain_expert."""
}
```

---

## 4. AGENT PERSISTENCE

Dynamic agents are saved to PostgreSQL for future reuse:

```python
async def _persist_agent(self, agent: AgentDefinition) -> None:
    """
    Save dynamic agent to database.
    See: integration/database_schema for table structure.
    """
    
    await self.db.execute("""
        INSERT INTO agents (
            agent_id, name, cluster, domain, specialization,
            prompt_template, relevance_keywords, cost_weight,
            avg_quality_score, failure_count, is_dynamic,
            created_at, last_updated
        ) VALUES (
            $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $12
        )
        ON CONFLICT (agent_id) DO UPDATE SET
            prompt_template = $6,
            avg_quality_score = $9,
            last_updated = $12
    """,
        agent.agent_id, agent.name, agent.cluster.value,
        agent.domain, agent.specialization, agent.prompt_template,
        json.dumps(agent.relevance_keywords), agent.cost_weight,
        agent.avg_quality_score, agent.failure_count, agent.is_dynamic,
        datetime.utcnow()
    )
```

---

## 5. DYNAMIC AGENT LIFECYCLE

```
[Query arrives with uncovered domain]
           │
           ▼
[Coverage Gap Detection]  ← Gemini call #1
           │
           ▼
[Identify HIGH/MEDIUM priority gaps]
           │
           ▼
[Agent Creation] (parallel for multiple gaps) ← Gemini call #2 per gap
           │
           ▼
[Validate agent prompt quality]
           │
           ▼
[Register in AgentRegistry (in-memory)]
           │
           ▼
[Persist to PostgreSQL]
           │
           ▼
[Agent participates in current run]
           │
           ▼
[After run: evaluate agent output quality]
           │
    ┌──────┴──────┐
    │             │
[Score >= 0.6]  [Score < 0.3]
[Keep + evolve] [Flag for review]
                  │
                  ▼
            [Delete if fails 3 times]
```

---

## 6. CROSS-REFERENCES

- For agent registry management → `core/meta_controller`
- For agent quality scoring → `memory/agent_evolution_system`
- For Gemini prompt patterns → `integration/gemini_api`
- For database persistence → `integration/database_schema`
- For agent cluster roles → `core/agent_cluster_architecture`
