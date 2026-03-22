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
