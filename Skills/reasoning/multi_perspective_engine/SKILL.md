---
name: multi-perspective-engine
description: >
  Analyzes every situation from 5 distinct cognitive perspectives: Optimist,
  Pessimist, Realist, Expert, and Contrarian. Read this skill when implementing
  the perspective simulation that prevents single-viewpoint bias in AMADIS outputs.
  Always read MASTER_SKILL.md first.
---

# Multi-Perspective Engine
## Skill: reasoning/multi_perspective_engine

**Prerequisites:** `MASTER_SKILL.md`
**References:** `integration/gemini_api`, `reasoning/cross_agent_debate`

---

## 1. FIVE PERSPECTIVES

```python
PERSPECTIVE_DEFINITIONS = {
    "optimist": {
        "role": "Best-case scenario analyst",
        "bias": "Looks for ways it CAN work",
        "value": "Identifies genuine opportunities and strengths",
        "warning": "Prone to overlooking obstacles",
        "weight": 0.15  # Lowest weight — optimism is most biased
    },
    "pessimist": {
        "role": "Worst-case scenario analyst",
        "bias": "Looks for ways it WILL fail",
        "value": "Surfaces risks that optimists miss",
        "warning": "May recommend paralysis",
        "weight": 0.20
    },
    "realist": {
        "role": "Most-likely scenario analyst",
        "bias": "Looks for the PROBABLE outcome",
        "value": "Calibrated probability estimates",
        "warning": "May be too conservative about outliers",
        "weight": 0.35  # Highest weight
    },
    "expert": {
        "role": "Domain authority",
        "bias": "Applies deep domain knowledge",
        "value": "What someone who has done this many times would say",
        "warning": "May not apply to unusual contexts",
        "weight": 0.25
    },
    "contrarian": {
        "role": "Conventional wisdom challenger",
        "bias": "Looks for where consensus is WRONG",
        "value": "Finds non-obvious opportunities and overlooked paths",
        "warning": "May be contrarian for its own sake",
        "weight": 0.05  # Lowest weight — contrarianism is exploratory
    }
}
```

---

## 2. PERSPECTIVE ENGINE

```python
class MultiPerspectiveEngine:
    """
    Generates analysis from 5 distinct cognitive perspectives simultaneously.
    Produces a balanced, bias-corrected synthesis.
    """
    
    async def analyze(
        self,
        context: str,
        intent: ExtractedIntent,
        prior_analysis: dict
    ) -> PerspectiveAnalysis:
        """
        Run all 5 perspectives in parallel, then synthesize.
        """
        
        # All perspectives run simultaneously
        perspective_tasks = [
            self._run_perspective(perspective_name, definition, context, intent, prior_analysis)
            for perspective_name, definition in PERSPECTIVE_DEFINITIONS.items()
        ]
        
        perspective_outputs = await asyncio.gather(*perspective_tasks)
        
        # Build perspective map
        perspectives = {
            output.perspective: output
            for output in perspective_outputs
        }
        
        # Synthesize with weighted combination
        synthesis = await self._synthesize(perspectives, intent)
        
        return PerspectiveAnalysis(
            perspectives=perspectives,
            synthesis=synthesis,
            dominant_perspective=self._find_dominant(perspectives),
            consensus_points=self._find_consensus(perspectives),
            divergence_points=self._find_divergence(perspectives)
        )
    
    async def _run_perspective(
        self,
        perspective_name: str,
        definition: dict,
        context: str,
        intent: ExtractedIntent,
        prior_analysis: dict
    ) -> PerspectiveOutput:
        """Run one perspective analysis"""
        
        prompt = f"""You are the {definition["role"]} for AMADIS.

YOUR ANALYTICAL LENS: {definition["bias"]}
YOUR VALUE: {definition["value"]}
YOUR KNOWN WEAKNESS: {definition["warning"]}

USER'S SITUATION: {context}
CORE GOAL: {intent.core_goal}
PRIOR ANALYSIS AVAILABLE:
{json.dumps(prior_analysis, indent=2)[:2000]}

Analyze EXCLUSIVELY from your {perspective_name.upper()} perspective.
Do not try to be balanced — be authentically {perspective_name}.

Provide:
1. YOUR CORE VIEW: What does this situation look like from your perspective?
2. KEY SIGNALS YOU SEE: What patterns/indicators support your view?
3. WHAT OTHERS MISS: What do other perspectives fail to see?
4. SPECIFIC PREDICTION: What outcome do you predict and why?
5. RECOMMENDED ACTION: What would you advise from your perspective?
6. CONFIDENCE: How confident are you in this view? (0.0-1.0)

Return JSON:
{{
  "perspective": "{perspective_name}",
  "core_view": "your main take",
  "key_signals": ["signal 1", "signal 2", "signal 3"],
  "what_others_miss": ["blind spot 1", "blind spot 2"],
  "prediction": "specific prediction with timeframe",
  "recommended_action": "what you would advise",
  "confidence": 0.0-1.0,
  "strongest_point": "the single most important insight from your perspective"
}}"""
        
        response = await self.gemini.call(f"perspective_{perspective_name}", prompt)
        return PerspectiveOutput(**response)
    
    async def _synthesize(
        self,
        perspectives: dict[str, PerspectiveOutput],
        intent: ExtractedIntent
    ) -> str:
        """
        Weighted synthesis of all perspectives.
        Realist gets most weight; Optimist gets least.
        """
        
        perspectives_text = "

".join([
            f"[{name.upper()}] (weight: {PERSPECTIVE_DEFINITIONS[name]['weight']:.0%})
"
            f"View: {output.core_view}
"
            f"Strongest point: {output.strongest_point}
"
            f"Confidence: {output.confidence}"
            for name, output in perspectives.items()
        ])
        
        prompt = f"""You are a perspective synthesis agent.

GOAL: {intent.core_goal}

FIVE PERSPECTIVES (with weights):
{perspectives_text}

Synthesize these into ONE balanced assessment:
1. Give higher weight to REALIST (35%) and EXPERT (25%) perspectives
2. Give lower weight to OPTIMIST (15%) and CONTRARIAN (5%)
3. PESSIMIST (20%) should be balanced — not dismissed
4. Where perspectives AGREE, treat that as strong signal
5. Where perspectives DISAGREE, investigate why and resolve

Return a 3-5 paragraph synthesis that represents the most accurate
picture achievable from all 5 viewpoints combined."""
        
        return await self.gemini.call_text("perspective_synthesis", prompt)
```

---

## 3. CROSS-REFERENCES

- Perspectives input from → `reasoning/multi_layer_reasoning_pipeline` Stage 2
- Perspective conflicts → `reasoning/cross_agent_debate`
- Results scored by → `analysis/confidence_scoring`
