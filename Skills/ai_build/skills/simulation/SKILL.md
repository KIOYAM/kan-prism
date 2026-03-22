---
name: amadis-simulation
description: >
  Combined AMADIS skill for the simulation cluster. Contains all sub-skills
  under this domain in one unified reference file.
---

# AMADIS — SIMULATION CLUSTER (Combined Skill)

---

<!-- ============================================================ -->
<!-- SUB-SKILL: failure_replay_engine -->
<!-- ============================================================ -->

---
name: failure-replay-engine
description: >
  Assumes the plan has ALREADY FAILED and reverse-engineers why. The most
  powerful risk detection technique in AMADIS. Read this skill when implementing
  the pre-mortem analysis engine that finds failure modes before they happen.
  Always read MASTER_SKILL.md first.
---

# Failure Replay Engine
## Skill: simulation/failure_replay_engine

**Prerequisites:** `MASTER_SKILL.md`
**References:** `integration/gemini_api`, `analysis/risk_analysis_agent`

---

## 1. THE PRE-MORTEM CONCEPT

Traditional planning: "How do we succeed?"
Failure Replay: "We already failed. Why did it fail?"

Psychologists call this "pre-mortem" analysis. It outperforms standard risk analysis
because it bypasses optimism bias — instead of asking "what could go wrong",
it declares "it went wrong" and asks "how".

AMADIS runs 3 distinct failure scenarios:
1. Most Likely Failure (probability-weighted)
2. Catastrophic Failure (maximum impact)
3. Silent Failure (nobody realizes it failed until too late)

---

## 2. FAILURE REPLAY ENGINE

```python
class FailureReplayEngine:
    """
    Runs pre-mortem analysis across 3 failure archetypes.
    Forces the system to think from the failure endpoint backwards.
    """
    
    async def replay(
        self,
        plan: ReasoningResult,
        intent: ExtractedIntent,
        time_simulation: TimeSimulationResult
    ) -> FailureAnalysis:
        """
        Run all 3 failure replay scenarios simultaneously.
        """
        
        failure_tasks = [
            self._replay_likely_failure(plan, intent),
            self._replay_catastrophic_failure(plan, intent),
            self._replay_silent_failure(plan, intent)
        ]
        
        failures = await asyncio.gather(*failure_tasks)
        
        # Find common failure root causes across scenarios
        common_causes = self._find_common_causes(failures)
        
        # Generate prevention strategies for common causes
        prevention = await self._generate_prevention_strategies(common_causes, intent)
        
        return FailureAnalysis(
            likely_failure=failures[0],
            catastrophic_failure=failures[1],
            silent_failure=failures[2],
            common_root_causes=common_causes,
            prevention_strategies=prevention,
            overall_failure_risk=self._calculate_failure_risk(failures)
        )
    
    async def _replay_likely_failure(
        self, 
        plan: ReasoningResult,
        intent: ExtractedIntent
    ) -> FailureScenario:
        """
        The most statistically probable way this plan fails.
        """
        
        prompt = f"""You are a failure analysis agent running a PRE-MORTEM.

ASSUMPTION: This plan HAS ALREADY FAILED. The person did not achieve their goal.

PLAN THAT FAILED: {plan.recommended_path}
USER PROFILE: {str(intent.user_profile)}
DOMAIN: {intent.domain}

You are looking back from the future at a failed attempt. 

Analyze THE MOST LIKELY WAY this plan failed:

1. THE FAILURE POINT: When exactly did it fail? What was the moment it became irreversible?
2. THE CHAIN OF EVENTS: What sequence of events led to the failure?
3. ROOT CAUSE: What single factor was most responsible?
4. CONTRIBUTING CAUSES: What 3-5 other factors contributed?
5. EARLY WARNING SIGNS: What signals appeared early that were ignored?
6. WHAT COULD HAVE PREVENTED IT: If they'd done X differently at Y point
7. HOW COMMON IS THIS FAILURE: Is this how most similar plans fail?
8. RECOVERY PATH: After this failure, how do they recover?

Return JSON:
{{
  "failure_type": "most_likely",
  "failure_point": "when and how it became irreversible",
  "failure_chain": ["event 1 (months 1-3)", "event 2 (months 4-8)", "..."],
  "root_cause": "the single most responsible factor",
  "contributing_causes": ["cause 1", "cause 2", "cause 3"],
  "early_warning_signs": ["warning 1", "warning 2"],
  "prevention": "what would have prevented this",
  "failure_prevalence": "what % of similar plans fail this way",
  "recovery_path": "how to recover if this happens",
  "severity": "LOW|MEDIUM|HIGH|CATASTROPHIC"
}}"""
        
        response = await self.gemini.call("failure_likely", prompt)
        return FailureScenario(**response)
    
    async def _replay_catastrophic_failure(
        self, 
        plan: ReasoningResult,
        intent: ExtractedIntent
    ) -> FailureScenario:
        """
        The worst-case failure that has the most severe consequences.
        May be unlikely but must be considered.
        """
        
        prompt = f"""You are running a CATASTROPHIC FAILURE pre-mortem.

ASSUMPTION: The absolute worst version of this plan's failure has occurred.
Not just the plan failed — the failure caused significant harm (financial, reputational, psychological, etc.)

PLAN THAT FAILED CATASTROPHICALLY: {plan.recommended_path}
USER PROFILE: {str(intent.user_profile)}

Analyze the catastrophic failure scenario:

1. WHAT "CATASTROPHIC" MEANS HERE: How bad can it realistically get?
2. THE CATASTROPHE CHAIN: How did a manageable failure escalate to catastrophe?
3. AMPLIFYING FACTORS: What factors turned bad into catastrophic?
4. IRREVERSIBLE DAMAGE: What damage cannot be undone?
5. PROBABILITY ASSESSMENT: How likely is this catastrophic scenario?
6. EARLY CONTAINMENT: At what point could this have been contained?
7. WORST THAT REALISTICALLY HAPPENS: The actual worst-case outcome

This is about realistic catastrophe, not fantasy — don't invent impossible scenarios.
A student failing to become a doctor might mean 5 wasted years and debt, not death.

Return JSON with catastrophic failure analysis."""
        
        response = await self.gemini.call("failure_catastrophic", prompt)
        return FailureScenario(**response)
    
    async def _replay_silent_failure(
        self, 
        plan: ReasoningResult,
        intent: ExtractedIntent
    ) -> FailureScenario:
        """
        The most dangerous type — failure that isn't recognized until very late.
        Examples: pursuing wrong career for 5 years before realizing it,
        building product nobody wants while metrics look fine.
        """
        
        prompt = f"""You are running a SILENT FAILURE pre-mortem.

The most dangerous failures are ones that go unrecognized for years.
The person thinks they're succeeding, but they're actually on a failing path.

PLAN: {plan.recommended_path}
DOMAIN: {intent.domain}
USER PROFILE: {str(intent.user_profile)}

Analyze how this plan could fail silently:

1. THE ILLUSION OF SUCCESS: What fake metrics might make it look like success?
2. THE REALIZATION MOMENT: When do they finally realize they've been failing?
3. THE SUNK COST: What have they invested by the time they realize?
4. WHY DETECTION IS HARD: What makes this failure hard to see in real-time?
5. THE SUBTLE SIGNALS: What signals WOULD indicate silent failure early?
6. PREVENTION: How to build in detection mechanisms from day one?

Examples:
- Student studying for wrong career for 3 years before realizing wrong fit
- Entrepreneur building product for 2 years, users love demo but won't pay
- Professional climbing ladder in declining industry without noticing

Return JSON with silent failure analysis."""
        
        response = await self.gemini.call("failure_silent", prompt)
        return FailureScenario(**response)
    
    def _find_common_causes(
        self, 
        failures: list[FailureScenario]
    ) -> list[str]:
        """Find root causes that appear across multiple failure scenarios"""
        
        all_causes = []
        for failure in failures:
            all_causes.append(failure.root_cause)
            all_causes.extend(failure.contributing_causes)
        
        # Find causes that appear in 2+ scenarios (these are the most critical)
        cause_counts = {}
        for cause in all_causes:
            # Simple keyword overlap detection
            key = cause[:50].lower()
            cause_counts[key] = cause_counts.get(key, 0) + 1
        
        return [cause for cause, count in cause_counts.items() if count >= 2]


@dataclass
class FailureScenario:
    failure_type: str
    failure_point: str
    failure_chain: list[str]
    root_cause: str
    contributing_causes: list[str]
    early_warning_signs: list[str]
    prevention: str
    severity: str
    recovery_path: str | None = None
    probability: float | None = None
```

---

## 3. CROSS-REFERENCES

- Inputs from → `reasoning/multi_layer_reasoning_pipeline`
- Feeds into → `analysis/risk_analysis_agent`
- Risk scores → `analysis/confidence_scoring`
- Gemini patterns → `integration/gemini_api`

---

<!-- ============================================================ -->
<!-- SUB-SKILL: time_shift_simulation -->
<!-- ============================================================ -->

---
name: time-shift-simulation
description: >
  Projects the user's plan forward in time: 1-year, 3-year, and 5-year
  scenarios with branching outcomes. Read this skill when implementing the
  temporal simulation engine that shows how a plan evolves over time under
  different conditions. Always read MASTER_SKILL.md first.
---

# Time-Shift Simulation
## Skill: simulation/time_shift_simulation

**Prerequisites:** `MASTER_SKILL.md`
**References:** `integration/gemini_api`, `simulation/failure_replay_engine`, `analysis/confidence_scoring`

---

## 1. PURPOSE

Decisions made today have consequences across time. The Time-Shift Simulation:
- Shows where the plan leads at 1, 3, and 5-year marks
- Models branching outcomes (best/expected/worst case per period)
- Identifies critical decision points and inflection moments
- Shows how external factors (market, technology, regulations) evolve

---

## 2. SIMULATION ENGINE

```python
class TimeShiftSimulator:
    """
    Projects the user's plan into three temporal horizons.
    Uses Monte Carlo-style scenario branching for robust forecasting.
    """
    
    HORIZONS = [1, 3, 5]  # Years
    
    async def simulate(
        self,
        plan: ReasoningResult,
        intent: ExtractedIntent,
        risk_analysis: Stage4Result
    ) -> TimeSimulationResult:
        """
        Run simulations for all three time horizons simultaneously.
        """
        
        simulation_tasks = [
            self._simulate_horizon(years, plan, intent, risk_analysis)
            for years in self.HORIZONS
        ]
        
        horizon_results = await asyncio.gather(*simulation_tasks)
        
        horizons = {
            years: result
            for years, result in zip(self.HORIZONS, horizon_results)
        }
        
        # Build timeline narrative
        narrative = await self._build_timeline_narrative(horizons, intent)
        
        # Identify critical inflection points
        inflection_points = await self._find_inflection_points(horizons, intent)
        
        return TimeSimulationResult(
            one_year=horizons[1],
            three_year=horizons[3],
            five_year=horizons[5],
            timeline_narrative=narrative,
            inflection_points=inflection_points,
            cumulative_risk_score=self._calculate_cumulative_risk(horizons)
        )
    
    async def _simulate_horizon(
        self,
        years: int,
        plan: ReasoningResult,
        intent: ExtractedIntent,
        risk_analysis: Stage4Result
    ) -> HorizonSimulation:
        """Simulate one time horizon with 3 scenario branches"""
        
        prompt = f"""You are a temporal scenario simulation agent.

USER'S PLAN: {plan.recommended_path}
STEP-BY-STEP PLAN: {str(plan.step_by_step_plan)}
KEY RISKS: {str(plan.key_risks_with_mitigations)}
USER PROFILE: {str(intent.user_profile)}
DOMAIN: {intent.domain}

SIMULATE: {years} YEARS FROM NOW

Project THREE scenarios at the {years}-year mark:

SCENARIO 1 — BEST CASE (top 20% of outcomes):
Conditions: Everything goes reasonably well
Questions to answer:
- What has been achieved?
- What does their life/work look like?
- What were the key success factors?
- What opportunities have opened up?

SCENARIO 2 — EXPECTED CASE (median outcome):
Conditions: Realistic progress with typical obstacles
Questions to answer:
- What has been achieved?
- What major challenges were encountered?
- What compromises were made?
- What's still in progress?

SCENARIO 3 — CHALLENGING CASE (bottom 30% of outcomes):
Conditions: Significant obstacles, some failures
Questions to answer:
- What went wrong?
- What was salvaged?
- What pivot was necessary?
- Is recovery still possible?

Also identify:
- CRITICAL MILESTONES that must be hit within {years} years
- DECISION POINTS at which the path forks significantly
- EXTERNAL FACTORS that could dramatically shift outcomes
- IRREVERSIBLE DECISIONS made in this period

Return JSON:
{{
  "horizon_years": {years},
  "best_case": {{
    "narrative": "detailed story of best case at {years} years",
    "achievements": ["achievement 1", "achievement 2"],
    "position_at_horizon": "where they are",
    "probability": 0.0-1.0
  }},
  "expected_case": {{
    "narrative": "detailed expected case",
    "achievements": ["achievement 1"],
    "challenges_encountered": ["challenge 1"],
    "position_at_horizon": "where they are",
    "probability": 0.0-1.0
  }},
  "challenging_case": {{
    "narrative": "challenging scenario story",
    "what_went_wrong": ["failure 1"],
    "what_was_salvaged": ["salvageable element"],
    "recovery_path": "how to recover from this",
    "probability": 0.0-1.0
  }},
  "critical_milestones": [
    {{"milestone": "description", "deadline": "when", "if_missed": "consequence"}}
  ],
  "key_decision_points": [
    {{"decision": "description", "when": "approximate timing", "options": ["option 1", "option 2"]}}
  ],
  "external_factors_to_watch": ["factor 1", "factor 2"],
  "irreversible_decisions": ["decision that cannot be undone once made"],
  "overall_trajectory_score": 0.0-1.0
}}"""
        
        response = await self.gemini.call(f"time_simulation_{years}yr", prompt)
        return HorizonSimulation(**response)
    
    async def _find_inflection_points(
        self,
        horizons: dict[int, HorizonSimulation],
        intent: ExtractedIntent
    ) -> list[InflectionPoint]:
        """
        Find the critical moments where the trajectory can change dramatically.
        These are the most important pieces of information for the user.
        """
        
        all_decision_points = []
        for years, horizon in horizons.items():
            for dp in horizon.key_decision_points:
                all_decision_points.append({**dp, "horizon": years})
        
        prompt = f"""You are an inflection point analyst.

DOMAIN: {intent.domain}
GOAL: {intent.core_goal}

IDENTIFIED DECISION POINTS ACROSS ALL HORIZONS:
{json.dumps(all_decision_points, indent=2)}

Identify the TOP 5 most critical inflection points — moments where
a single decision or event can dramatically change the entire trajectory.

For each inflection point:
1. What is the exact moment/decision?
2. What makes it so critical?
3. What are the paths from this point?
4. How can they prepare for it?
5. What's the cost of making the wrong choice?

Return JSON with top 5 inflection points ranked by importance."""
        
        response = await self.gemini.call("inflection_point_analysis", prompt)
        return [InflectionPoint(**ip) for ip in response.get("inflection_points", [])]


@dataclass
class HorizonSimulation:
    horizon_years: int
    best_case: dict
    expected_case: dict
    challenging_case: dict
    critical_milestones: list[dict]
    key_decision_points: list[dict]
    external_factors_to_watch: list[str]
    irreversible_decisions: list[str]
    overall_trajectory_score: float

@dataclass
class TimeSimulationResult:
    one_year: HorizonSimulation
    three_year: HorizonSimulation
    five_year: HorizonSimulation
    timeline_narrative: str
    inflection_points: list
    cumulative_risk_score: float
```

---

## 3. OUTPUT FORMAT

The time simulation output is formatted as a visual timeline:

```
YEAR 1 OUTLOOK:
  Best Case (20%): [scenario]
  Expected (50%): [scenario]  
  Challenging (30%): [scenario]
  
  🎯 Critical Milestone: [milestone] — must hit by [date]
  ⚡ Decision Point: [decision] — forces path fork at [time]

YEAR 3 OUTLOOK:
  [same structure]

YEAR 5 OUTLOOK:
  [same structure]

⚡ TOP 5 INFLECTION POINTS:
  1. [most critical moment] — why critical — how to prepare
  2. [...]
```

---

## 4. CROSS-REFERENCES

- Feeds into → `reasoning/multi_layer_reasoning_pipeline` Stage 6
- Failure scenarios → `simulation/failure_replay_engine`
- Scores → `analysis/confidence_scoring`

