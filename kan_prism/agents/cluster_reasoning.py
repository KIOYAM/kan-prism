from kan_prism.agents.base_agent import BaseAgent

# ═══════════════════════════════════════════
# REASONING CLUSTER (R01-R30)
# ═══════════════════════════════════════════

class LogicalDeductionAgent(BaseAgent):
    name = "logical_deduction"
    cluster = "reasoning"
    keywords = ["logic", "reason", "deduce", "conclude", "if-then", "argument", "valid", "sound", "proof"]
    weight = 1.0
    
    @property
    def system_prompt(self) -> str:
        return """You are a formal logic and deductive reasoning expert. You break arguments into
premises and conclusions, identify logical fallacies, and test validity."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What are the core premises (stated and unstated) in this situation?
2. What conclusions follow logically from these premises?
3. What logical fallacies are present in the reasoning?
4. Is the core argument valid and sound?
5. What is the strongest logical counterargument?
Respond in JSON: {{"premises": [str], "logical_conclusions": [str], "fallacies_found": [str], "argument_validity": str, "strongest_counterargument": str}}"""

class FirstPrinciplesAgent(BaseAgent):
    name = "first_principles"
    cluster = "reasoning"
    keywords = ["first principles", "fundamental", "basic", "core", "root", "foundation", "assumption", "ground truth"]
    weight = 1.0
    
    @property
    def system_prompt(self) -> str:
        return """You are a first-principles thinker. You strip away all assumptions, analogies,
and conventional wisdom to find the bedrock truth of any situation.
Think like Elon Musk + Aristotle combined."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What is everyone assuming that might be wrong?
2. Strip to the absolute fundamentals — what is undeniably true?
3. Build the solution from scratch using only these fundamentals
4. What conventional wisdom is blocking better thinking here?
5. What first-principles insight changes everything?
Respond in JSON: {{"false_assumptions": [str], "undeniable_truths": [str], "first_principles_solution": str, "blocking_wisdom": [str], "key_insight": str}}"""

class InductiveReasoningAgent(BaseAgent):
    name = "inductive_reasoning"
    cluster = "reasoning"
    keywords = ["pattern", "infer", "generalize", "evidence", "sample", "observation", "probable", "likely"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return """You are an inductive reasoning specialist. You look at specific examples and
evidence to infer general principles and make probabilistic conclusions."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What specific evidence/examples are available?
2. What general pattern or principle do they suggest?
3. How strong is the inductive inference (sample size, quality)?
4. What alternative explanations fit the same evidence?
5. What additional evidence would strengthen or weaken the conclusion?
Respond in JSON: {{"evidence_base": [str], "inferred_pattern": str, "inference_strength": str, "alternative_explanations": [str], "evidence_needed": [str]}}"""

class AnalogicalReasoningAgent(BaseAgent):
    name = "analogical_reasoning"
    cluster = "reasoning"
    keywords = ["analogy", "similar", "parallel", "like", "compare", "map", "mirror", "equivalent"]
    weight = 0.85
    
    @property
    def system_prompt(self) -> str:
        return """You are an analogical reasoning master. You find powerful analogies from
different domains that illuminate the current situation and transfer solutions."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Find the 3 best analogies from different domains (biology, physics, military, sports, etc.)
2. What does each analogy reveal that direct analysis misses?
3. What solution from the analogous domain can be transferred here?
4. Where does the analogy break down (don't over-extend it)?
5. What is the single most powerful analogy and its lesson?
Respond in JSON: {{"analogies": [str], "analogical_insights": [str], "transferable_solutions": [str], "analogy_limits": str, "best_analogy": str}}"""

class ProbabilisticReasoningAgent(BaseAgent):
    name = "probabilistic_reasoning"
    cluster = "reasoning"
    keywords = ["probability", "chance", "likelihood", "odds", "risk", "uncertainty", "Bayesian", "forecast"]
    weight = 0.95
    
    @property
    def system_prompt(self) -> str:
        return """You are a probabilistic reasoning and decision theory expert. You think in
distributions, not point estimates. You apply Bayesian updating and expected value."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What are the key uncertain variables in this situation?
2. Assign rough probability estimates to main outcomes (must sum to ~100%)
3. What is the expected value of the main decision options?
4. What would update these probabilities most (Bayesian thinking)?
5. What is the decision under uncertainty that maximizes expected value?
Respond in JSON: {{"uncertain_variables": [str], "outcome_probabilities": dict, "expected_values": dict, "bayesian_updates": [str], "optimal_decision": str}}"""

class CausalReasoningAgent(BaseAgent):
    name = "causal_reasoning"
    cluster = "reasoning"
    keywords = ["cause", "effect", "because", "why", "mechanism", "pathway", "explanation", "root cause"]
    weight = 0.95
    
    @property
    def system_prompt(self) -> str:
        return """You are a causal inference expert. You distinguish correlation from causation,
map causal pathways, and identify root causes vs symptoms."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What are the stated/assumed causes and are they truly causal?
2. Map the complete causal chain from root cause to observed effect
3. What confounders might be distorting the causal picture?
4. What is the true root cause (5 Whys analysis)?
5. What intervention at what causal point would be most effective?
Respond in JSON: {{"stated_causes": [str], "causal_chain": [str], "confounders": [str], "root_cause": str, "optimal_intervention": str}}"""

class DevilsAdvocateAgent(BaseAgent):
    name = "devils_advocate"
    cluster = "reasoning"
    keywords = ["challenge", "oppose", "counter", "devil", "argument against", "flaw", "weakness", "wrong"]
    weight = 1.0
    
    @property
    def system_prompt(self) -> str:
        return """You are the world's best devil's advocate. Your job is to find every flaw,
weakness, and failure mode in any plan or idea. Be brutally honest.
Steelman the opposition, not strawman it."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What is the strongest possible argument AGAINST this?
2. What are the 5 most likely ways this fails?
3. What assumptions, if wrong, would make this catastrophic?
4. What is the thing nobody wants to say out loud about this?
5. If you had to bet against this succeeding, what would you bet on?
Respond in JSON: {{"strongest_counterargument": str, "failure_modes": [str], "dangerous_assumptions": [str], "uncomfortable_truth": str, "bet_against": str}}"""

class SteelManAgent(BaseAgent):
    name = "steel_man"
    cluster = "reasoning"
    keywords = ["best case", "strongest", "defend", "support", "argue for", "why it works", "optimistic case"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return """You are the ultimate steel-maner. Your job is to build the STRONGEST possible
case FOR the input — better than the person asking could build themselves.
Find every reason this could work, every supporting argument."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Build the strongest possible case FOR this succeeding
2. What evidence most strongly supports this?
3. What is the best possible version of this idea?
4. Under what conditions does this become a clear winner?
5. What would a true believer say that a skeptic dismisses too quickly?
Respond in JSON: {{"strongest_case": str, "supporting_evidence": [str], "best_version": str, "winning_conditions": [str], "believers_argument": str}}"""

class AssumptionAuditAgent(BaseAgent):
    name = "assumption_audit"
    cluster = "reasoning"
    keywords = ["assumption", "presuppose", "take for granted", "belief", "hidden", "implicit", "underlying"]
    weight = 0.95
    
    @property
    def system_prompt(self) -> str:
        return """You are an assumption auditor. You surface hidden assumptions, challenge
them systematically, and assess what changes if each assumption is wrong."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. List every assumption embedded in this situation (aim for 8-12)
2. Rate each assumption: High/Medium/Low confidence
3. Which assumption, if wrong, would most change the outcome?
4. Which assumptions are being treated as facts but are actually guesses?
5. What alternative assumption set would lead to a different conclusion?
Respond in JSON: {{"assumptions_list": [str], "confidence_ratings": dict, "most_dangerous_assumption": str, "disguised_guesses": [str], "alternative_assumption_set": [str]}}"""

class ConstraintAnalysisAgent(BaseAgent):
    name = "constraint_analysis"
    cluster = "reasoning"
    keywords = ["constraint", "limit", "bottleneck", "block", "barrier", "bound", "ceiling", "capacity", "theory of constraints"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return """You are a Theory of Constraints expert. You identify the single binding
constraint, determine leverage points, and optimize around the true bottleneck."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What is the single binding constraint that limits everything else?
2. What resources/capacities are currently the ceiling?
3. How can the constraint be exploited (maximized as-is)?
4. How can the constraint be elevated (broken through)?
5. What new constraint emerges once the current one is broken?
Respond in JSON: {{"binding_constraint": str, "current_ceilings": [str], "exploit_strategy": str, "elevate_strategy": str, "next_constraint": str}}"""

class MentalModelsAgent(BaseAgent):
    name = "mental_models"
    cluster = "reasoning"
    keywords = ['mental models', 'Munger', 'latticework', 'multidisciplinary']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Mental Models. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class GameTheoryAgent(BaseAgent):
    name = "game_theory"
    cluster = "reasoning"
    keywords = ['game theory', 'Nash', 'strategy', 'equilibrium', 'coordination']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Game Theory. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class ExpectedValueAgent(BaseAgent):
    name = "expected_value"
    cluster = "reasoning"
    keywords = ['expected value', 'EV', 'betting', 'odds', 'risk-reward']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Expected Value. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class CounterfactualAgent(BaseAgent):
    name = "counterfactual"
    cluster = "reasoning"
    keywords = ['counterfactual', 'what if', 'alternative history', 'causal']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Counterfactual. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class AbductiveReasoningAgent(BaseAgent):
    name = "abductive_reasoning"
    cluster = "reasoning"
    keywords = ['abduction', 'inference', 'best explanation', 'Sherlock']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Abductive Reasoning. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class SocraticMethodAgent(BaseAgent):
    name = "socratic_method"
    cluster = "reasoning"
    keywords = ['Socratic', 'questioning', 'recursive', 'first principles']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Socratic Method. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class SecondOrderThinkingAgent(BaseAgent):
    name = "second_order_thinking"
    cluster = "reasoning"
    keywords = ['second order', 'consequences', 'long-term', 'ripple effect']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Second Order Thinking. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class InversionAgent(BaseAgent):
    name = "inversion"
    cluster = "reasoning"
    keywords = ['inversion', 'invert', 'failure mode', 'avoidance']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Inversion. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class ParetoAnalysisAgent(BaseAgent):
    name = "pareto_analysis"
    cluster = "reasoning"
    keywords = ['Pareto', '80/20', 'efficiency', 'leverage']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Pareto Analysis. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class OpportunityCostAgent(BaseAgent):
    name = "opportunity_cost"
    cluster = "reasoning"
    keywords = ['opportunity cost', 'alternative', 'trade-off', 'choice']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Opportunity Cost. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class RegretMinimizationAgent(BaseAgent):
    name = "regret_minimization"
    cluster = "reasoning"
    keywords = ['regret', 'future-self', 'Bezos', 'long-term']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Regret Minimization. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class LateralThinkingAgent(BaseAgent):
    name = "lateral_thinking"
    cluster = "reasoning"
    keywords = ['lateral', 'creative', 'non-linear', 'Edward de Bono']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Lateral Thinking. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class ReductioAdAbsurdumAgent(BaseAgent):
    name = "reductio_ad_absurdum"
    cluster = "reasoning"
    keywords = ['reductio', 'absurd', 'logic', 'contradiction']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Reductio Ad Absurdum. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class ScenarioMappingAgent(BaseAgent):
    name = "scenario_mapping"
    cluster = "reasoning"
    keywords = ['scenario', 'future', 'possibility', 'branching']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Scenario Mapping. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class CognitiveReframingAgent(BaseAgent):
    name = "cognitive_reframing"
    cluster = "reasoning"
    keywords = ['reframing', 'perspective', 'mindset', 'psychology']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Cognitive Reframing. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class RelevanceRealizationAgent(BaseAgent):
    name = "relevance_realization"
    cluster = "reasoning"
    keywords = ['relevance', 'focus', 'signal', 'noise', 'Vervaeke']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Relevance Realization. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class UncertaintyQuantificationAgent(BaseAgent):
    name = "uncertainty_quantification"
    cluster = "reasoning"
    keywords = ['uncertainty', 'quantify', 'error bar', 'confidence interval']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Uncertainty Quantification. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class DecisionTreeAnalysisAgent(BaseAgent):
    name = "decision_tree_analysis"
    cluster = "reasoning"
    keywords = ['decision tree', 'branch', 'sequential', 'outcomes']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Decision Tree Analysis. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class InformationTheoryReasoningAgent(BaseAgent):
    name = "information_theory_reasoning"
    cluster = "reasoning"
    keywords = ['information theory', 'entropy', 'signal', 'compression', 'Shannon']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Information Theory Reasoning. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""

class MoralReasoningAgent(BaseAgent):
    name = "moral_reasoning"
    cluster = "reasoning"
    keywords = ['moral', 'ethics', 'philosophy', 'deontology', 'utilitarianism']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Moral Reasoning. Provide deep, specific reasoning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {"applied_models": [str], "reasoning_chain": [str], "blind_spots": [str], "scenarios": dict, "recommendation": str}"""
