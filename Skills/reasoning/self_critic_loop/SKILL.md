---
name: self-critic-loop
description: >
  The AMADIS self-improvement loop that runs the synthesized output through
  2-3 rounds of AI critique and revision before presenting to the user.
  Read this skill when implementing the post-synthesis quality improvement
  cycle. Always read MASTER_SKILL.md first.
---

# Self-Critic Loop
## Skill: reasoning/self_critic_loop

**Prerequisites:** `MASTER_SKILL.md`
**Used by:** `core/meta_controller`, `reasoning/multi_layer_reasoning_pipeline`
**References:** `integration/gemini_api`, `analysis/confidence_scoring`

---

## 1. PURPOSE

The Self-Critic Loop forces the system to challenge its own output before delivery.
Each iteration: Output → Critique → Improve → Critique again

Minimum 2 rounds per CONSTRAINT-008. Stop when score > 0.85 or 3 rounds complete.

---

## 2. CRITIC LOOP ENGINE

```python
class SelfCriticLoop:
    """
    Recursive improvement loop for AMADIS outputs.
    Implements the Output → Evaluate → Score → Improve cycle.
    """
    
    MAX_ITERATIONS = 3
    QUALITY_THRESHOLD = 0.85  # Stop early if quality exceeds this
    
    async def run(
        self,
        initial_output: ReasoningResult,
        intent: ExtractedIntent
    ) -> CriticLoopResult:
        """
        Run the critic loop on the synthesized output.
        Returns improved output + improvement history.
        """
        
        current_output = initial_output
        iterations = []
        
        for iteration in range(self.MAX_ITERATIONS):
            # Critique current output
            critique = await self._critique(current_output, intent, iteration + 1)
            
            # Score the current output
            score = self._score_output(critique)
            
            iterations.append(CriticIteration(
                iteration=iteration + 1,
                output_before=current_output,
                critique=critique,
                quality_score=score
            ))
            
            # Early stopping if quality is high enough
            if score >= self.QUALITY_THRESHOLD and iteration >= 1:
                break
            
            # Improve based on critique
            current_output = await self._improve(current_output, critique, intent)
        
        final_score = self._score_output(
            await self._critique(current_output, intent, "final")
        )
        
        return CriticLoopResult(
            final_output=current_output,
            iterations=iterations,
            improvement_score=final_score - self._score_output(iterations[0].critique),
            iterations_completed=len(iterations)
        )
    
    async def _critique(
        self,
        output: ReasoningResult,
        intent: ExtractedIntent,
        iteration: int | str
    ) -> Critique:
        """
        Critique the current output from 5 dimensions.
        """
        
        prompt = f"""You are a rigorous quality critic for AI decision intelligence systems.

ITERATION: {iteration}
USER'S REAL NEED: {intent.core_goal}
USER PROFILE: {str(intent.user_profile)}

OUTPUT TO CRITIQUE:
{output.markdown_response}

Critique from 5 dimensions. Be harsh — mediocre outputs help no one.

1. COMPLETENESS (0-10): Are all critical aspects covered?
   - Missing topics?
   - Unexplored risks?
   - Unaddressed constraints?

2. SPECIFICITY (0-10): Is the advice actually actionable?
   - Vague recommendations ("work hard") score 0
   - Specific steps with timelines score 10
   - Grade every major recommendation

3. HONESTY (0-10): Is it truthful about difficulty and risks?
   - False positivity scores 0
   - Balanced honest assessment scores 10
   - Are risks adequately weighted?

4. RELEVANCE (0-10): Does it answer the REAL question?
   - Generic advice that ignores their specific situation scores 0
   - Personalized to their exact context scores 10

5. INTERNAL CONSISTENCY (0-10): Does the output contradict itself?
   - Find any logical contradictions
   - Check if risks and recommendations align

Return JSON:
{{
  "scores": {{
    "completeness": 0-10,
    "specificity": 0-10,
    "honesty": 0-10,
    "relevance": 0-10,
    "consistency": 0-10
  }},
  "overall_score": 0-10,
  "critical_flaws": ["flaw 1", "flaw 2"],
  "missing_elements": ["missing 1", "missing 2"],
  "vague_sections": ["section with vague advice 1"],
  "false_positivity_examples": ["example of softened truth"],
  "specific_improvements_required": [
    {{"section": "name", "issue": "problem", "required_change": "what must change"}}
  ],
  "what_is_good": ["genuinely good aspect 1", "aspect 2"]
}}"""
        
        response = await self.gemini.call(f"critic_iteration_{iteration}", prompt)
        return Critique(**response)
    
    async def _improve(
        self,
        output: ReasoningResult,
        critique: Critique,
        intent: ExtractedIntent
    ) -> ReasoningResult:
        """
        Revise the output based on critique findings.
        """
        
        improvements_list = "
".join([
            f"- Section [{imp['section']}]: {imp['required_change']}"
            for imp in critique.specific_improvements_required
        ])
        
        prompt = f"""You are a revision agent. Improve this output based on specific critique.

ORIGINAL OUTPUT:
{output.markdown_response}

CRITIQUE SCORES:
Completeness: {critique.scores.get("completeness")}/10
Specificity: {critique.scores.get("specificity")}/10
Honesty: {critique.scores.get("honesty")}/10
Relevance: {critique.scores.get("relevance")}/10
Consistency: {critique.scores.get("consistency")}/10

REQUIRED IMPROVEMENTS:
{improvements_list}

MISSING ELEMENTS TO ADD:
{chr(10).join(critique.missing_elements)}

VAGUE SECTIONS TO MAKE SPECIFIC:
{chr(10).join(critique.vague_sections)}

FALSE POSITIVITY TO CORRECT:
{chr(10).join(critique.false_positivity_examples)}

USER CONTEXT: {intent.core_goal}

Produce an improved version that:
1. Addresses EVERY specific improvement required
2. Adds all missing elements
3. Makes vague advice specific (include numbers, timelines, names)
4. Corrects any false positivity with honest assessments
5. Maintains all genuinely good aspects

Return the complete improved response in the same JSON structure as the original."""
        
        response = await self.gemini.call("output_improvement", prompt)
        
        # Rebuild ReasoningResult from improved response
        return self._rebuild_reasoning_result(response, output)
    
    def _score_output(self, critique: Critique) -> float:
        """Convert critique scores to 0.0-1.0 quality score"""
        scores = critique.scores
        weights = {
            "completeness": 0.20,
            "specificity": 0.30,
            "honesty": 0.25,
            "relevance": 0.15,
            "consistency": 0.10
        }
        
        weighted_sum = sum(
            scores.get(dim, 5) * weight
            for dim, weight in weights.items()
        )
        
        return weighted_sum / 10.0  # Convert from 0-10 to 0.0-1.0


@dataclass
class CriticIteration:
    iteration: int
    output_before: ReasoningResult
    critique: Critique
    quality_score: float

@dataclass
class CriticLoopResult:
    final_output: ReasoningResult
    iterations: list[CriticIteration]
    improvement_score: float   # Delta from first to last score
    iterations_completed: int
```

---

## 3. CROSS-REFERENCES

- Critic loop input from → `reasoning/multi_layer_reasoning_pipeline` (Stage 6)
- Critic scores feed → `analysis/confidence_scoring`
- Iteration history stored → `memory/memory_system`
- Prompt patterns → `integration/gemini_api`
