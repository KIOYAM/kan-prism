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
