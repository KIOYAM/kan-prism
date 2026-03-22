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
