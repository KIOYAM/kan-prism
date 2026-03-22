---
name: amadis-core
description: >
  Combined AMADIS skill for the core cluster. Contains all sub-skills
  under this domain in one unified reference file.
---

# AMADIS — CORE CLUSTER (Combined Skill)

---

<!-- ============================================================ -->
<!-- SUB-SKILL: agent_cluster_architecture -->
<!-- ============================================================ -->

---
name: agent-cluster-architecture
description: >
  Full architecture for organizing 100-200 agents into functional clusters.
  Read this skill when designing the agent roster, assigning roles, defining
  cluster responsibilities, or understanding how agents are grouped and
  coordinated. Always read MASTER_SKILL.md first.
---

# Agent Cluster Architecture
## Skill: core/agent_cluster_architecture

**Prerequisites:** `MASTER_SKILL.md`
**References:** `core/meta_controller`, `core/dynamic_agent_generation`, `core/parallel_execution_engine`

---

## 1. CLUSTER OVERVIEW

AMADIS organizes agents into 6 clusters, each with a distinct role in the pipeline:

| Cluster | Count | Role | Runs When |
|---------|-------|------|-----------|
| KNOWLEDGE | ~60 | Domain expertise | Always — core analysis |
| REASONING | ~30 | Logic, synthesis, debate | Always |
| RISK | ~25 | Failure modes, dangers | Always — never skipped |
| ANALYSIS | ~30 | Patterns, feasibility, data | High-complexity queries |
| SIMULATION | ~20 | Future projection, scenario modeling | When timeline matters |
| IMPROVEMENT | ~15 | Quality check, evolution | After every run |

---

## 2. KNOWLEDGE CLUSTER (60 Agents)

Covers domain expertise across all major fields:

```python
KNOWLEDGE_AGENTS = [
    # Career & Education Domain
    AgentDefinition(agent_id="know-career-001", name="Career Path Analyst", domain="career", specialization="career trajectory planning for students"),
    AgentDefinition(agent_id="know-career-002", name="College Admissions Expert", domain="education", specialization="university selection, entrance requirements, application strategy"),
    AgentDefinition(agent_id="know-career-003", name="Professional Skills Gap Analyst", domain="career", specialization="skills assessment against job market requirements"),
    AgentDefinition(agent_id="know-career-004", name="Salary & Compensation Analyst", domain="career", specialization="compensation benchmarking by role and region"),
    AgentDefinition(agent_id="know-career-005", name="Medical Career Specialist", domain="healthcare_career", specialization="medical education pathways, licensing, specialization"),
    AgentDefinition(agent_id="know-career-006", name="Engineering Career Specialist", domain="engineering_career", specialization="engineering disciplines, certification paths, industry entry"),
    AgentDefinition(agent_id="know-career-007", name="Legal Career Specialist", domain="legal_career", specialization="law school, bar exam, practice areas"),
    AgentDefinition(agent_id="know-career-008", name="Tech Career Specialist", domain="tech_career", specialization="software engineering, data science, AI/ML career paths"),
    
    # Business Domain
    AgentDefinition(agent_id="know-biz-001", name="Business Model Analyst", domain="business", specialization="business model design, revenue streams, cost structure"),
    AgentDefinition(agent_id="know-biz-002", name="Startup Ecosystem Expert", domain="startup", specialization="startup stages, fundraising, product-market fit"),
    AgentDefinition(agent_id="know-biz-003", name="Market Entry Strategist", domain="business_strategy", specialization="market entry tactics, competitive positioning"),
    AgentDefinition(agent_id="know-biz-004", name="Operations Analyst", domain="operations", specialization="operational efficiency, supply chain, scaling processes"),
    AgentDefinition(agent_id="know-biz-005", name="Sales & Growth Strategist", domain="sales", specialization="sales strategy, customer acquisition, growth hacking"),
    AgentDefinition(agent_id="know-biz-006", name="SME Business Expert", domain="small_business", specialization="small and medium enterprise operations"),
    
    # Finance Domain
    AgentDefinition(agent_id="know-fin-001", name="Personal Finance Advisor", domain="personal_finance", specialization="budgeting, savings, debt management"),
    AgentDefinition(agent_id="know-fin-002", name="Investment Analyst", domain="investment", specialization="investment vehicles, portfolio construction, risk/return"),
    AgentDefinition(agent_id="know-fin-003", name="Startup Funding Expert", domain="venture_finance", specialization="seed funding, VC, angel investment, grants"),
    AgentDefinition(agent_id="know-fin-004", name="Financial Modeling Analyst", domain="financial_modeling", specialization="DCF, unit economics, financial projections"),
    
    # Technology Domain
    AgentDefinition(agent_id="know-tech-001", name="Technology Feasibility Analyst", domain="technology", specialization="tech stack assessment, build vs buy, implementation complexity"),
    AgentDefinition(agent_id="know-tech-002", name="AI/ML Applications Expert", domain="ai_ml", specialization="AI application domains, model selection, deployment"),
    AgentDefinition(agent_id="know-tech-003", name="Software Architecture Expert", domain="software_architecture", specialization="system design, scalability patterns, microservices"),
    AgentDefinition(agent_id="know-tech-004", name="Cloud Infrastructure Expert", domain="cloud", specialization="AWS, GCP, Azure, Vercel, Railway, Render deployment"),
    
    # Healthcare Domain
    AgentDefinition(agent_id="know-health-001", name="Medical Education Expert", domain="medical_education", specialization="MBBS, MD, specialization, licensing, residency"),
    AgentDefinition(agent_id="know-health-002", name="Healthcare Industry Analyst", domain="healthcare_industry", specialization="healthcare market, hospital systems, private practice"),
    AgentDefinition(agent_id="know-health-003", name="Medical Research Expert", domain="medical_research", specialization="clinical research, publication, academic medicine"),
    
    # Legal & Regulatory Domain
    AgentDefinition(agent_id="know-legal-001", name="Business Law Expert", domain="business_law", specialization="company formation, contracts, IP, compliance"),
    AgentDefinition(agent_id="know-legal-002", name="Employment Law Expert", domain="employment_law", specialization="hiring, contracts, labor regulations"),
    AgentDefinition(agent_id="know-legal-003", name="Regulatory Compliance Expert", domain="compliance", specialization="industry-specific regulations, licensing requirements"),
    
    # Education Domain
    AgentDefinition(agent_id="know-edu-001", name="Exam Strategy Expert", domain="competitive_exams", specialization="entrance exam strategy, preparation, scoring"),
    AgentDefinition(agent_id="know-edu-002", name="Study Skills Expert", domain="study_methodology", specialization="learning techniques, time management, academic performance"),
    AgentDefinition(agent_id="know-edu-003", name="Scholarship Advisor", domain="scholarships", specialization="scholarship identification, application, eligibility"),
    
    # Psychology & Behavioral Domain
    AgentDefinition(agent_id="know-psych-001", name="Behavioral Psychology Analyst", domain="psychology", specialization="decision-making biases, motivation, behavior change"),
    AgentDefinition(agent_id="know-psych-002", name="Goal-Setting Expert", domain="achievement_psychology", specialization="goal frameworks, habit formation, accountability systems"),
    
    # Economics Domain
    AgentDefinition(agent_id="know-econ-001", name="Macroeconomics Analyst", domain="macroeconomics", specialization="economic cycles, inflation, employment trends"),
    AgentDefinition(agent_id="know-econ-002", name="Industry Economics Analyst", domain="industry_economics", specialization="sector-specific economic dynamics"),
]
```

---

## 3. REASONING CLUSTER (30 Agents)

Handles logic, synthesis, debate, and critical thinking:

```python
REASONING_AGENTS = [
    # Core Logic
    AgentDefinition(agent_id="reason-logic-001", name="Logical Consistency Checker", domain="logic", specialization="detecting logical fallacies and inconsistencies"),
    AgentDefinition(agent_id="reason-logic-002", name="Assumption Identifier", domain="epistemology", specialization="identifying unstated assumptions in reasoning"),
    AgentDefinition(agent_id="reason-logic-003", name="Causal Chain Analyst", domain="causality", specialization="cause-effect chains, confounding factors"),
    
    # Debate & Challenge
    AgentDefinition(agent_id="reason-debate-001", name="Devil's Advocate", domain="critical_thinking", specialization="aggressively challenging ideas, finding weak points"),
    AgentDefinition(agent_id="reason-debate-002", name="Steelman Builder", domain="argumentation", specialization="building the strongest version of an argument"),
    AgentDefinition(agent_id="reason-debate-003", name="Counter-Argument Generator", domain="debate", specialization="generating strongest opposing arguments"),
    
    # Synthesis
    AgentDefinition(agent_id="reason-synth-001", name="Master Synthesizer", domain="synthesis", specialization="combining multi-agent outputs into unified, non-contradictory analysis"),
    AgentDefinition(agent_id="reason-synth-002", name="Insight Extractor", domain="pattern_synthesis", specialization="extracting non-obvious insights from data"),
    AgentDefinition(agent_id="reason-synth-003", name="Priority Ranker", domain="prioritization", specialization="ranking recommendations by impact and feasibility"),
    
    # Perspective Agents (for Multi-Perspective Engine)
    AgentDefinition(agent_id="reason-persp-001", name="Optimist Perspective", domain="optimism_bias", specialization="best-case scenario analysis"),
    AgentDefinition(agent_id="reason-persp-002", name="Pessimist Perspective", domain="pessimism_analysis", specialization="worst-case scenario analysis"),
    AgentDefinition(agent_id="reason-persp-003", name="Realist Perspective", domain="realism", specialization="most probable scenario analysis"),
    AgentDefinition(agent_id="reason-persp-004", name="Expert Perspective", domain="domain_expertise_meta", specialization="what a true domain expert would say"),
    AgentDefinition(agent_id="reason-persp-005", name="Contrarian Perspective", domain="contrarianism", specialization="why conventional wisdom might be wrong here"),
]
```

---

## 4. RISK CLUSTER (25 Agents)

The Risk Cluster is NEVER skipped, regardless of query type:

```python
RISK_AGENTS = [
    # Financial Risks
    AgentDefinition(agent_id="risk-fin-001", name="Financial Risk Analyzer", domain="financial_risk", specialization="capital requirements, cash flow risks, solvency threats"),
    AgentDefinition(agent_id="risk-fin-002", name="Investment Risk Analyst", domain="investment_risk", specialization="market risk, liquidity risk, concentration risk"),
    
    # Execution Risks
    AgentDefinition(agent_id="risk-exec-001", name="Execution Risk Analyst", domain="execution_risk", specialization="implementation failures, timeline risks, resource constraints"),
    AgentDefinition(agent_id="risk-exec-002", name="Team & Human Risk Analyst", domain="human_risk", specialization="personnel failures, skill gaps, leadership risks"),
    AgentDefinition(agent_id="risk-exec-003", name="Technology Risk Analyst", domain="tech_risk", specialization="technical failures, obsolescence, security risks"),
    
    # Market & Competitive Risks
    AgentDefinition(agent_id="risk-mkt-001", name="Market Risk Analyst", domain="market_risk", specialization="demand risk, competitor response, market timing"),
    AgentDefinition(agent_id="risk-mkt-002", name="Competitive Risk Analyst", domain="competitive_risk", specialization="competitive threats, market disruption, pricing wars"),
    
    # Legal & Regulatory Risks
    AgentDefinition(agent_id="risk-legal-001", name="Legal Risk Analyst", domain="legal_risk", specialization="litigation risk, contract risk, liability exposure"),
    AgentDefinition(agent_id="risk-legal-002", name="Regulatory Risk Analyst", domain="regulatory_risk", specialization="regulatory change risk, compliance failures, licensing risks"),
    
    # Psychological & Behavioral Risks
    AgentDefinition(agent_id="risk-psych-001", name="Cognitive Bias Detector", domain="cognitive_risk", specialization="identifying user biases affecting their plan"),
    AgentDefinition(agent_id="risk-psych-002", name="Motivation & Commitment Risk", domain="behavioral_risk", specialization="dropout risk, motivation collapse, unrealistic expectations"),
    
    # Domain-Specific Risk Agents
    AgentDefinition(agent_id="risk-career-001", name="Career Risk Analyzer", domain="career_risk", specialization="career dead-ends, skill obsolescence, industry decline"),
    AgentDefinition(agent_id="risk-health-001", name="Healthcare Risk Analyzer", domain="health_career_risk", specialization="medical career burnout, specialty saturation, policy risks"),
    AgentDefinition(agent_id="risk-startup-001", name="Startup Failure Analyst", domain="startup_risk", specialization="why startups fail — market, product, team, timing, capital"),
]
```

---

## 5. ANALYSIS CLUSTER (30 Agents)

```python
ANALYSIS_AGENTS = [
    AgentDefinition(agent_id="analysis-feasibility-001", name="Technical Feasibility Analyst", domain="feasibility", specialization="can this actually be built/done with available resources"),
    AgentDefinition(agent_id="analysis-feasibility-002", name="Financial Feasibility Analyst", domain="financial_feasibility", specialization="can this be funded and sustained financially"),
    AgentDefinition(agent_id="analysis-timeline-001", name="Timeline Analyst", domain="timeline", specialization="realistic timelines with milestones and dependencies"),
    AgentDefinition(agent_id="analysis-resource-001", name="Resource Requirements Analyst", domain="resources", specialization="human, capital, tech resources needed"),
    AgentDefinition(agent_id="analysis-market-001", name="Market Size Analyst", domain="market_sizing", specialization="TAM, SAM, SOM analysis"),
    AgentDefinition(agent_id="analysis-competitive-001", name="Competitive Analysis Agent", domain="competition", specialization="competitor mapping, differentiation analysis"),
    AgentDefinition(agent_id="analysis-pattern-001", name="Success Pattern Analyst", domain="success_patterns", specialization="what successful outcomes in this domain look like"),
    AgentDefinition(agent_id="analysis-gap-001", name="Knowledge Gap Detector", domain="knowledge_gaps", specialization="identifying what information is missing to give good advice"),
]
```

---

## 6. SIMULATION CLUSTER (20 Agents)

```python
SIMULATION_AGENTS = [
    AgentDefinition(agent_id="sim-time-001", name="1-Year Projection Agent", domain="temporal_simulation", specialization="12-month scenario projection"),
    AgentDefinition(agent_id="sim-time-002", name="3-Year Projection Agent", domain="temporal_simulation", specialization="3-year scenario projection"),
    AgentDefinition(agent_id="sim-time-003", name="5-Year Projection Agent", domain="temporal_simulation", specialization="5-year scenario projection"),
    AgentDefinition(agent_id="sim-fail-001", name="Failure Scenario 1 Agent", domain="failure_simulation", specialization="most likely failure mode simulation"),
    AgentDefinition(agent_id="sim-fail-002", name="Catastrophic Failure Agent", domain="failure_simulation", specialization="worst-case failure scenario"),
    AgentDefinition(agent_id="sim-scenario-001", name="Best Case Scenario Agent", domain="scenario", specialization="everything goes right scenario"),
    AgentDefinition(agent_id="sim-scenario-002", name="Most Likely Scenario Agent", domain="scenario", specialization="most probable outcome"),
    AgentDefinition(agent_id="sim-scenario-003", name="Market Disruption Scenario", domain="disruption_scenario", specialization="how external disruption affects the plan"),
]
```

---

## 7. IMPROVEMENT CLUSTER (15 Agents)

```python
IMPROVEMENT_AGENTS = [
    AgentDefinition(agent_id="improve-eval-001", name="Output Quality Evaluator", domain="quality", specialization="scoring output completeness, accuracy, actionability"),
    AgentDefinition(agent_id="improve-eval-002", name="Logic Gap Evaluator", domain="logic_quality", specialization="finding logical gaps in synthesized output"),
    AgentDefinition(agent_id="improve-critic-001", name="First Critic Agent", domain="critique", specialization="first-round critique of output"),
    AgentDefinition(agent_id="improve-critic-002", name="Second Critic Agent", domain="critique", specialization="second-round critique after first revision"),
    AgentDefinition(agent_id="improve-prompt-001", name="Prompt Evolution Agent", domain="prompt_engineering", specialization="improving agent prompts based on output quality"),
]
```

---

## 8. CLUSTER ACTIVATION RULES

```python
CLUSTER_ACTIVATION_RULES = {
    AgentCluster.KNOWLEDGE: {
        "minimum_agents": 5,
        "always_activate": True,
        "max_agents": 20
    },
    AgentCluster.REASONING: {
        "minimum_agents": 3,
        "always_activate": True,  # Reasoning NEVER skipped
        "max_agents": 10,
        "required_agents": ["reason-synth-001", "reason-debate-001"]  # Always include
    },
    AgentCluster.RISK: {
        "minimum_agents": 3,
        "always_activate": True,  # Risk NEVER skipped (CONSTRAINT-005)
        "max_agents": 8,
        "required_agents": ["risk-exec-001", "risk-psych-001"]  # Always include
    },
    AgentCluster.ANALYSIS: {
        "minimum_agents": 2,
        "always_activate": True,
        "max_agents": 8
    },
    AgentCluster.SIMULATION: {
        "minimum_agents": 2,
        "always_activate": False,  # Only when timeline/future relevant
        "activation_condition": "temporal_keywords_in_query",
        "max_agents": 6
    },
    AgentCluster.IMPROVEMENT: {
        "minimum_agents": 2,
        "always_activate": True,  # Always evaluate and improve
        "phase": "post_synthesis",  # Runs AFTER all other agents
        "max_agents": 4
    }
}
```

---

## 9. CROSS-REFERENCES

- For executing these clusters → `core/parallel_execution_engine`
- For Meta Controller coordination → `core/meta_controller`
- For adding new agents dynamically → `core/dynamic_agent_generation`
- For Gemini prompts per cluster → `integration/gemini_api`
- For storing agent performance → `memory/agent_evolution_system`

---

<!-- ============================================================ -->
<!-- SUB-SKILL: dynamic_agent_generation -->
<!-- ============================================================ -->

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

---

<!-- ============================================================ -->
<!-- SUB-SKILL: intent_context_extraction -->
<!-- ============================================================ -->

---
name: intent-context-extraction
description: >
  Extracts, analyzes, and expands user intent from raw input. Read this skill
  when implementing the first processing step that transforms vague user queries
  into structured, richly contextualized intent objects used by all downstream
  agents. Always read MASTER_SKILL.md first.
---

# Intent & Context Extraction
## Skill: core/intent_context_extraction

**Prerequisites:** `MASTER_SKILL.md`
**Used by:** `core/meta_controller` (first step of every pipeline run)
**References:** `integration/gemini_api`, `reasoning/context_expansion_engine`

---

## 1. PURPOSE

Users rarely articulate their true need clearly. The Intent Extractor transforms:
- "I want to be a doctor" → Structured intent with hidden goals, constraints, gaps
- "My startup idea is X" → Full business context with implicit assumptions flagged
- "Help me plan my career" → Decomposed intent with multiple sub-goals

---

## 2. EXTRACTED INTENT SCHEMA

```python
@dataclass
class ExtractedIntent:
    # Core
    raw_input: str
    core_goal: str                    # Primary objective
    hidden_intent: str                # What they really want (may differ)
    
    # Classification
    domain: str                       # Primary domain (career, business, health...)
    detected_domains: list[str]       # All relevant domains
    query_type: str                   # advice, analysis, planning, validation
    urgency: str                      # immediate, near_term, long_term
    
    # User Profile (from form data or extracted from text)
    user_profile: UserProfile
    
    # Context
    constraints: list[str]            # Real-world constraints mentioned
    implicit_constraints: list[str]   # Constraints they didn't mention but exist
    ambiguities: list[str]            # Unclear parts needing flagging
    
    # Expanded
    expanded_context: str             # Full context tree (from ContextExpansionEngine)
    keywords: list[str]               # Key terms for agent routing
    domain_hints: list[str]           # Domain-specific routing hints
    
    # Metadata
    requires_temporal_analysis: bool  # Whether time simulation needed
    requires_financial_analysis: bool
    requires_legal_analysis: bool
    complexity_score: float           # 0.0-1.0, determines agent count


@dataclass
class UserProfile:
    # Filled from form data or extracted from natural language
    current_situation: str           # Where they are now
    goal: str                        # Where they want to be
    resources: dict                  # Money, time, skills, network
    constraints: list[str]          # Things they cannot change
    timeline: str                   # When they need to achieve goal
    prior_attempts: list[str]       # What they've tried before (if mentioned)
    risk_tolerance: str             # high, medium, low (inferred)
    domain_experience: str          # none, beginner, intermediate, expert
```

---

## 3. INTENT EXTRACTION ENGINE

```python
class IntentExtractor:
    """
    Transforms raw user input into a structured ExtractedIntent object.
    Uses a 3-stage pipeline: parse → analyze → expand.
    """
    
    async def extract(
        self, 
        raw_input: str, 
        form_data: dict | None = None
    ) -> ExtractedIntent:
        """
        Main extraction pipeline.
        """
        
        # Stage 1: Parse raw input + form data
        parsed = await self._parse_stage(raw_input, form_data)
        
        # Stage 2: Deep analysis
        analyzed = await self._analyze_stage(parsed)
        
        # Stage 3: Context expansion
        expanded = await self._expand_stage(analyzed)
        
        return expanded
    
    async def _parse_stage(self, raw_input: str, form_data: dict | None) -> dict:
        """
        Stage 1: Basic parsing — extract what's explicitly stated.
        """
        
        prompt = f"""You are an intent parsing system.

USER INPUT: {raw_input}
FORM DATA: {json.dumps(form_data or {}, indent=2)}

Extract what is explicitly stated:

Return JSON:
{{
  "raw_input": "{raw_input}",
  "stated_goal": "what the user explicitly says they want",
  "stated_domain": "primary domain",
  "stated_constraints": ["constraint1", "constraint2"],
  "stated_timeline": "if mentioned, else null",
  "user_background": {{
    "current_situation": "extracted from input",
    "resources_mentioned": {{}},
    "experience_level": "none|beginner|intermediate|expert"
  }},
  "query_category": "career_planning|business_analysis|education|finance|general",
  "information_completeness": 0.0-1.0
}}"""
        
        return await self.gemini.call("intent_parse", prompt)
    
    async def _analyze_stage(self, parsed: dict) -> dict:
        """
        Stage 2: Deep analysis — find hidden intent, implicit constraints, gaps.
        """
        
        prompt = f"""You are a deep intent analysis system.

PARSED DATA: {json.dumps(parsed, indent=2)}

Perform deep analysis:

1. HIDDEN INTENT: What do they REALLY want? (often different from stated goal)
2. IMPLICIT CONSTRAINTS: What constraints exist that they didn't mention?
   (e.g., financial constraints implied by student status, geographic constraints)
3. AMBIGUITIES: What's unclear? What assumptions are dangerous?
4. COGNITIVE BIASES: What biases might be affecting their thinking?
   (e.g., optimism bias, sunk cost fallacy, availability heuristic)
5. INFORMATION GAPS: What critical information is missing?
6. COMPLEXITY: How complex is this decision? (0.0-1.0)
7. RISK INDICATORS: Any red flags in their thinking?

Return JSON:
{{
  "hidden_intent": "the real underlying need",
  "core_goal": "cleaned-up precise version of their goal",
  "implicit_constraints": ["constraint1", "constraint2"],
  "ambiguities": ["unclear point 1", "unclear point 2"],
  "cognitive_biases_detected": ["bias1", "bias2"],
  "information_gaps": ["missing info 1", "missing info 2"],
  "complexity_score": 0.0-1.0,
  "risk_indicators": ["red flag 1", "red flag 2"],
  "requires_temporal_analysis": true|false,
  "requires_financial_analysis": true|false,
  "requires_legal_analysis": true|false,
  "domains_involved": ["domain1", "domain2", "domain3"]
}}

CRITICAL: Do NOT fill gaps with assumptions. Mark them explicitly."""
        
        return await self.gemini.call("intent_analyze", prompt)
    
    async def _expand_stage(self, analyzed: dict) -> ExtractedIntent:
        """
        Stage 3: Context expansion — enrich the intent with domain context.
        """
        
        # Use ContextExpansionEngine for full expansion
        # See: reasoning/context_expansion_engine
        expanded_context = await self.context_expander.expand(analyzed)
        
        keywords = self._extract_routing_keywords(analyzed)
        domain_hints = self._extract_domain_hints(analyzed)
        
        return ExtractedIntent(
            raw_input=analyzed["raw_input"],
            core_goal=analyzed["core_goal"],
            hidden_intent=analyzed["hidden_intent"],
            domain=analyzed["domains_involved"][0] if analyzed["domains_involved"] else "general",
            detected_domains=analyzed["domains_involved"],
            query_type=analyzed.get("query_category", "advice"),
            urgency=self._infer_urgency(analyzed),
            user_profile=self._build_user_profile(analyzed),
            constraints=analyzed.get("implicit_constraints", []),
            implicit_constraints=analyzed.get("implicit_constraints", []),
            ambiguities=analyzed.get("ambiguities", []),
            expanded_context=expanded_context,
            keywords=keywords,
            domain_hints=domain_hints,
            requires_temporal_analysis=analyzed.get("requires_temporal_analysis", False),
            requires_financial_analysis=analyzed.get("requires_financial_analysis", False),
            requires_legal_analysis=analyzed.get("requires_legal_analysis", False),
            complexity_score=float(analyzed.get("complexity_score", 0.5))
        )
    
    def _infer_urgency(self, analyzed: dict) -> str:
        """Infer urgency from analyzed intent"""
        timeline = analyzed.get("user_background", {}).get("stated_timeline", "")
        if timeline:
            if any(word in timeline.lower() for word in ["now", "immediately", "asap", "urgent"]):
                return "immediate"
            elif any(word in timeline.lower() for word in ["month", "year"]):
                return "near_term"
        return "long_term"
    
    def _extract_routing_keywords(self, analyzed: dict) -> list[str]:
        """Extract keywords for agent relevance scoring"""
        keywords = []
        keywords.extend(analyzed.get("domains_involved", []))
        
        core_goal = analyzed.get("core_goal", "").lower()
        keywords.extend(core_goal.split()[:10])
        
        return list(set(keywords))
```

---

## 4. CROSS-REFERENCES

- For context expansion → `reasoning/context_expansion_engine`
- For Gemini API calls → `integration/gemini_api`
- How intent is used → `core/meta_controller`
- How agents receive intent → `core/agent_cluster_architecture`

---

<!-- ============================================================ -->
<!-- SUB-SKILL: ledger_system -->
<!-- ============================================================ -->

---
name: ledger-system
description: >
  The AMADIS Ledger System — immutable run-by-run audit trail. Every build session,
  agent execution, code change, and error is recorded. Read this skill when 
  implementing the ledger, writing ledger entries, or querying run history.
  The ledger is the first thing new AI agents read. Always read MASTER_SKILL.md first.
---

# Ledger System
## Skill: core/ledger_system

**Prerequisites:** `MASTER_SKILL.md`
**Used by:** Every skill — ledger entries are MANDATORY
**References:** `integration/database_schema`

---

## 1. PURPOSE

The Ledger is an append-only, immutable audit trail that tracks:
- Every pipeline run (what happened, what agents ran, what changed)
- Every code change (which AI agent made it, what file, what diff)
- Every error (what failed, why, how it was fixed)
- Agent performance over time
- Prompt evolution history

When a new AI session starts building AMADIS, the **FIRST thing it reads is the ledger**.
This gives it full context on the current system state without needing to re-analyze the codebase.

---

## 2. LEDGER ENTRY SCHEMA

```python
@dataclass
class LedgerEntry:
    # Identity
    entry_id: str              # UUID
    run_id: str                # Parent run this entry belongs to
    entry_type: LedgerEntryType  # See enum below
    
    # Timing
    timestamp: str             # ISO 8601 UTC
    duration_ms: int | None    # How long this step took
    
    # Content
    description: str           # Human-readable description of what happened
    details: dict              # Structured details (type-specific)
    
    # Agent context
    ai_agent_id: str | None    # Which AI agent (Anthropic/Gemini) made this entry
    amadis_agent_ids: list[str]  # Which AMADIS agents were involved
    
    # Code changes (for code modification entries)
    files_modified: list[FileChange] | None
    
    # Error tracking
    error_type: str | None
    error_message: str | None
    error_resolved: bool = False
    resolution: str | None = None
    
    # Quality
    output_quality_score: float | None  # 0.0-1.0
    

class LedgerEntryType(Enum):
    RUN_OPEN = "run_open"           # New pipeline run started
    RUN_CLOSE = "run_close"         # Pipeline run completed
    AGENT_EXECUTED = "agent_executed"  # Single agent ran
    CODE_MODIFIED = "code_modified"    # Code file was changed
    ERROR_OCCURRED = "error_occurred"  # Something failed
    ERROR_RESOLVED = "error_resolved"  # Error was fixed
    PROMPT_EVOLVED = "prompt_evolved"  # Agent prompt was updated
    AGENT_CREATED = "agent_created"    # New dynamic agent was created
    AGENT_DELETED = "agent_deleted"    # Agent was removed (too many failures)
    DB_MIGRATION = "db_migration"      # Database schema change
    DEPLOYMENT_EVENT = "deployment_event"  # Deployment action


@dataclass
class FileChange:
    file_path: str
    change_type: str  # created, modified, deleted
    lines_added: int
    lines_removed: int
    diff_summary: str  # Brief description of what changed
```

---

## 3. LEDGER SYSTEM CLASS

```python
class LedgerSystem:
    """
    Manages all ledger entries. Thread-safe, async-compatible.
    Writes are non-blocking (fire-and-forget with queue).
    Reads are synchronous (always fresh).
    """
    
    def __init__(self, db: DatabaseConnection):
        self.db = db
        self._write_queue: asyncio.Queue = asyncio.Queue()
        self._write_task: asyncio.Task | None = None
    
    async def start(self):
        """Start background write worker"""
        self._write_task = asyncio.create_task(self._write_worker())
    
    async def _write_worker(self):
        """Drain the write queue continuously"""
        while True:
            entry = await self._write_queue.get()
            try:
                await self._persist(entry)
            except Exception as e:
                # Never let ledger failures crash the main pipeline
                print(f"LEDGER WRITE FAILED: {e}")
            self._write_queue.task_done()
    
    async def open_run(self, user_input: UserInput) -> str:
        """
        Create a new run in the ledger.
        Called at the START of every pipeline execution.
        Returns run_id.
        """
        run_id = str(uuid.uuid4())
        
        entry = LedgerEntry(
            entry_id=str(uuid.uuid4()),
            run_id=run_id,
            entry_type=LedgerEntryType.RUN_OPEN,
            timestamp=datetime.utcnow().isoformat(),
            description=f"Pipeline run started for query: {user_input.text[:100]}",
            details={
                "raw_input": user_input.text,
                "user_id": user_input.user_id,
                "session_id": user_input.session_id,
                "input_length": len(user_input.text),
                "form_data_provided": user_input.form_data is not None
            },
            ai_agent_id=None,
            amadis_agent_ids=[]
        )
        
        await self._write_queue.put(entry)
        return run_id
    
    async def close_run(
        self, 
        run_id: str, 
        output: SystemOutput
    ) -> None:
        """
        Close a run entry with final results.
        Called at the END of every pipeline execution.
        """
        
        entry = LedgerEntry(
            entry_id=str(uuid.uuid4()),
            run_id=run_id,
            entry_type=LedgerEntryType.RUN_CLOSE,
            timestamp=datetime.utcnow().isoformat(),
            description=f"Pipeline run completed. Score: {output.confidence_score:.2f}",
            details={
                "agents_executed": output.agents_executed,
                "agents_successful": output.agents_successful,
                "total_duration_ms": output.total_duration_ms,
                "gemini_calls_total": output.gemini_calls_total,
                "tokens_used_total": output.tokens_used_total,
                "confidence_score": output.confidence_score,
                "risk_score": output.risk_score,
                "debate_rounds": output.debate_rounds_completed,
                "critic_loops": output.critic_loop_iterations,
                "output_word_count": len(output.final_text.split())
            },
            output_quality_score=output.confidence_score,
            amadis_agent_ids=output.agents_executed
        )
        
        await self._write_queue.put(entry)
    
    async def record_agent_execution(
        self,
        run_id: str,
        agent: AgentDefinition,
        output: AgentOutput,
        duration_ms: int
    ) -> None:
        """Record individual agent execution"""
        
        entry = LedgerEntry(
            entry_id=str(uuid.uuid4()),
            run_id=run_id,
            entry_type=LedgerEntryType.AGENT_EXECUTED,
            timestamp=datetime.utcnow().isoformat(),
            duration_ms=duration_ms,
            description=f"Agent {agent.name} executed",
            details={
                "agent_id": agent.agent_id,
                "agent_cluster": agent.cluster.value,
                "confidence_score": output.confidence_score,
                "key_findings_count": len(output.key_findings),
                "risks_identified_count": len(output.risks_identified),
                "data_gaps_count": len(output.data_gaps),
                "gemini_calls": output.gemini_calls_made,
                "tokens": output.tokens_used
            },
            amadis_agent_ids=[agent.agent_id],
            output_quality_score=output.confidence_score
        )
        
        await self._write_queue.put(entry)
    
    async def record_error(
        self, 
        run_id: str,
        error: Exception,
        context: str = ""
    ) -> str:
        """Record an error. Returns error_entry_id for later resolution."""
        
        error_id = str(uuid.uuid4())
        
        entry = LedgerEntry(
            entry_id=error_id,
            run_id=run_id,
            entry_type=LedgerEntryType.ERROR_OCCURRED,
            timestamp=datetime.utcnow().isoformat(),
            description=f"Error in {context}: {type(error).__name__}",
            details={"context": context, "traceback": traceback.format_exc()},
            error_type=type(error).__name__,
            error_message=str(error),
            error_resolved=False
        )
        
        await self._write_queue.put(entry)
        return error_id
    
    async def record_error_resolution(
        self,
        error_entry_id: str,
        resolution: str,
        ai_agent_id: str
    ) -> None:
        """Mark an error as resolved with explanation"""
        
        await self.db.execute("""
            UPDATE ledger_entries
            SET error_resolved = true, resolution = $1, 
                resolved_by = $2, resolved_at = $3
            WHERE entry_id = $4
        """, resolution, ai_agent_id, datetime.utcnow().isoformat(), error_entry_id)
    
    async def record_code_change(
        self,
        run_id: str,
        files: list[FileChange],
        ai_agent_id: str,
        reason: str
    ) -> None:
        """Record code modifications made during a build session"""
        
        entry = LedgerEntry(
            entry_id=str(uuid.uuid4()),
            run_id=run_id,
            entry_type=LedgerEntryType.CODE_MODIFIED,
            timestamp=datetime.utcnow().isoformat(),
            description=f"{ai_agent_id} modified {len(files)} files: {reason}",
            details={
                "reason": reason,
                "files_changed": len(files),
                "total_lines_added": sum(f.lines_added for f in files),
                "total_lines_removed": sum(f.lines_removed for f in files)
            },
            ai_agent_id=ai_agent_id,
            files_modified=files
        )
        
        await self._write_queue.put(entry)
    
    async def get_recent_runs(self, limit: int = 10) -> list[dict]:
        """Retrieve recent run summaries for new AI session context"""
        
        rows = await self.db.fetch("""
            SELECT 
                le_open.run_id,
                le_open.timestamp as started_at,
                le_open.details->'raw_input' as query,
                le_close.details->'confidence_score' as confidence,
                le_close.details->'agents_executed' as agents_count,
                le_close.details->'total_duration_ms' as duration_ms,
                COUNT(le_err.entry_id) as error_count
            FROM ledger_entries le_open
            LEFT JOIN ledger_entries le_close ON le_close.run_id = le_open.run_id 
                AND le_close.entry_type = 'run_close'
            LEFT JOIN ledger_entries le_err ON le_err.run_id = le_open.run_id
                AND le_err.entry_type = 'error_occurred'
            WHERE le_open.entry_type = 'run_open'
            GROUP BY le_open.run_id, le_open.timestamp, le_open.details, 
                     le_close.details
            ORDER BY le_open.timestamp DESC
            LIMIT $1
        """, limit)
        
        return [dict(row) for row in rows]
    
    async def get_unresolved_errors(self) -> list[dict]:
        """Get all unresolved errors — first thing new AI session should check"""
        
        rows = await self.db.fetch("""
            SELECT entry_id, run_id, timestamp, error_type, 
                   error_message, details
            FROM ledger_entries
            WHERE entry_type = 'error_occurred'
              AND error_resolved = false
            ORDER BY timestamp DESC
        """)
        
        return [dict(row) for row in rows]
    
    async def generate_session_summary(self) -> str:
        """
        Generate a human-readable summary for new AI sessions.
        This is what the next AI agent reads first.
        """
        
        recent = await self.get_recent_runs(5)
        errors = await self.get_unresolved_errors()
        
        summary = f"""=== AMADIS LEDGER SUMMARY ===
Generated: {datetime.utcnow().isoformat()}

RECENT RUNS ({len(recent)}):
"""
        for run in recent:
            summary += f"""
  Run {run['run_id'][:8]}...
    Query: {str(run.get('query', ''))[:80]}
    Confidence: {run.get('confidence', 'N/A')}
    Agents: {run.get('agents_count', 'N/A')}
    Duration: {run.get('duration_ms', 0)}ms
    Errors: {run.get('error_count', 0)}
"""
        
        if errors:
            summary += f"\nUNRESOLVED ERRORS ({len(errors)}):\n"
            for err in errors:
                summary += f"  [{err['error_type']}] {err['error_message']}\n"
        else:
            summary += "\nNO UNRESOLVED ERRORS ✓\n"
        
        return summary
```

---

## 4. LEDGER DATABASE SCHEMA

```sql
-- See: integration/database_schema for full schema
CREATE TABLE ledger_entries (
    entry_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id          UUID NOT NULL REFERENCES pipeline_runs(run_id),
    entry_type      VARCHAR(50) NOT NULL,
    timestamp       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    duration_ms     INTEGER,
    description     TEXT NOT NULL,
    details         JSONB,
    ai_agent_id     VARCHAR(100),
    amadis_agent_ids TEXT[] DEFAULT ARRAY[]::TEXT[],
    files_modified  JSONB,
    error_type      VARCHAR(200),
    error_message   TEXT,
    error_resolved  BOOLEAN DEFAULT FALSE,
    resolution      TEXT,
    resolved_by     VARCHAR(100),
    resolved_at     TIMESTAMPTZ,
    output_quality_score FLOAT
);

CREATE INDEX idx_ledger_run_id ON ledger_entries(run_id);
CREATE INDEX idx_ledger_entry_type ON ledger_entries(entry_type);
CREATE INDEX idx_ledger_timestamp ON ledger_entries(timestamp DESC);
CREATE INDEX idx_ledger_unresolved_errors ON ledger_entries(error_resolved) 
    WHERE entry_type = 'error_occurred' AND error_resolved = FALSE;
```

---

## 5. CROSS-REFERENCES

- For DB schema → `integration/database_schema`
- Used by → Every single skill (ledger entries are mandatory per CONSTRAINT-004)
- For agent performance data → `memory/agent_evolution_system`
- For run coordination → `core/meta_controller`

---

<!-- ============================================================ -->
<!-- SUB-SKILL: meta_controller -->
<!-- ============================================================ -->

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

---

<!-- ============================================================ -->
<!-- SUB-SKILL: parallel_execution_engine -->
<!-- ============================================================ -->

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

