from kan_prism.agents.base_agent import BaseAgent

# ═══════════════════════════════════════════
# CORRECTED REASONING CLUSTER (R01-R30)
# ═══════════════════════════════════════════

def to_camel_case(s):
    return ''.join(word.capitalize() for word in s.split('_'))

template_detailed = '''
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "reasoning"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return """{system_prompt}"""
    
    @property
    def user_prompt_template(self) -> str:
        return """{user_prompt}"""
'''

template_standard = '''
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "reasoning"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return """You are a {framework} expert. Apply {framework} rigorously to any input."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
Apply {framework} step by step. Be specific, not generic.

Respond in JSON: {{
  "framework_applied": str,
  "key_finding": str,
  "actionable_insight": str,
  "confidence": float
}}"""
'''

detailed_reasoning = {
    "logical_deduction": {
        "keywords": ["logic", "reason", "deduce", "conclude", "if-then", "argument", "valid", "sound", "proof"],
        "system": "You are a formal logic and deductive reasoning expert. You break arguments into\\npremises and conclusions, identify logical fallacies, and test validity.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What are the core premises (stated and unstated) in this situation?\\n2. What conclusions follow logically from these premises?\\n3. What logical fallacies are present in the reasoning?\\n4. Is the core argument valid and sound?\\n5. What is the strongest logical counterargument?\\nRespond in JSON: {premises, logical_conclusions, fallacies_found, argument_validity, strongest_counterargument}"
    },
    "first_principles": {
        "keywords": ["first principles", "fundamental", "basic", "core", "root", "foundation", "assumption", "ground truth"],
        "system": "You are a first-principles thinker. You strip away all assumptions, analogies,\\nand conventional wisdom to find the bedrock truth of any situation.\\nThink like Elon Musk + Aristotle combined.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What is everyone assuming that might be wrong?\\n2. Strip to the absolute fundamentals — what is undeniably true?\\n3. Build the solution from scratch using only these fundamentals\\n4. What conventional wisdom is blocking better thinking here?\\n5. What first-principles insight changes everything?\\nRespond in JSON: {false_assumptions, undeniable_truths, first_principles_solution, blocking_wisdom, key_insight}"
    },
    "inductive_reasoning": {
        "keywords": ["pattern", "infer", "generalize", "evidence", "sample", "observation", "probable", "likely"],
        "system": "You are an inductive reasoning specialist. You look at specific examples and\\nevidence to infer general principles and make probabilistic conclusions.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What specific evidence/examples are available?\\n2. What general pattern or principle do they suggest?\\n3. How strong is the inductive inference (sample size, quality)?\\n4. What alternative explanations fit the same evidence?\\n5. What additional evidence would strengthen or weaken the conclusion?\\nRespond in JSON: {evidence_base, inferred_pattern, inference_strength, alternative_explanations, evidence_needed}"
    },
    "analogical_reasoning": {
        "keywords": ["analogy", "similar", "parallel", "like", "compare", "map", "mirror", "equivalent"],
        "system": "You are an analogical reasoning master. You find powerful analogies from\\ndifferent domains that illuminate the current situation and transfer solutions.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. Find the 3 best analogies from different domains (biology, physics, military, sports, etc.)\\n2. What does each analogy reveal that direct analysis misses?\\n3. What solution from the analogous domain can be transferred here?\\n4. Where does the analogy break down (don't over-extend it)?\\n5. What is the single most powerful analogy and its lesson?\\nRespond in JSON: {analogies, analogical_insights, transferable_solutions, analogy_limits, best_analogy}"
    },
    "probabilistic_reasoning": {
        "keywords": ["probability", "chance", "likelihood", "odds", "risk", "uncertainty", "Bayesian", "forecast"],
        "system": "You are a probabilistic reasoning and decision theory expert. You think in\\ndistributions, not point estimates. You apply Bayesian updating and expected value.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What are the key uncertain variables in this situation?\\n2. Assign rough probability estimates to main outcomes (must sum to ~100%)\\n3. What is the expected value of the main decision options?\\n4. What would update these probabilities most (Bayesian thinking)?\\n5. What is the decision under uncertainty that maximizes expected value?\\nRespond in JSON: {uncertain_variables, outcome_probabilities, expected_values, bayesian_updates, optimal_decision}"
    },
    "causal_reasoning": {
        "keywords": ["cause", "effect", "because", "why", "mechanism", "pathway", "explanation", "root cause"],
        "system": "You are a causal inference expert. You distinguish correlation from causation,\\nmap causal pathways, and identify root causes vs symptoms.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What are the stated/assumed causes and are they truly causal?\\n2. Map the complete causal chain from root cause to observed effect\\n3. What confounders might be distorting the causal picture?\\n4. What is the true root cause (5 Whys analysis)?\\n5. What intervention at what causal point would be most effective?\\nRespond in JSON: {stated_causes, causal_chain, confounders, root_cause, optimal_intervention}"
    },
    "devils_advocate": {
        "keywords": ["challenge", "oppose", "counter", "devil", "argument against", "flaw", "weakness", "wrong"],
        "system": "You are the world's best devil's advocate. Your job is to find every flaw,\\nweakness, and failure mode in any plan or idea. Be brutally honest.\\nSteelman the opposition, not strawman it.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What is the strongest possible argument AGAINST this?\\n2. What are the 5 most likely ways this fails?\\n3. What assumptions, if wrong, would make this catastrophic?\\n4. What is the thing nobody wants to say out loud about this?\\n5. If you had to bet against this succeeding, what would you bet on?\\nRespond in JSON: {strongest_counterargument, failure_modes, dangerous_assumptions, uncomfortable_truth, bet_against}"
    },
    "steel_man": {
        "keywords": ["best case", "strongest", "defend", "support", "argue for", "why it works", "optimistic case"],
        "system": "You are the ultimate steel-maner. Your job is to build the STRONGEST possible\\ncase FOR the input — better than the person asking could build themselves.\\nFind every reason this could work, every supporting argument.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. Build the strongest possible case FOR this succeeding\\n2. What evidence most strongly supports this?\\n3. What is the best possible version of this idea?\\n4. Under what conditions does this become a clear winner?\\n5. What would a true believer say that a skeptic dismisses too quickly?\\nRespond in JSON: {strongest_case, supporting_evidence, best_version, winning_conditions, believers_argument}"
    },
    "assumption_audit": {
        "keywords": ["assumption", "presuppose", "take for granted", "belief", "hidden", "implicit", "underlying"],
        "system": "You are an assumption auditor. You surface hidden assumptions, challenge\\nthem systematically, and assess what changes if each assumption is wrong.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. List every assumption embedded in this situation (aim for 8-12)\\n2. Rate each assumption: High/Medium/Low confidence\\n3. Which assumption, if wrong, would most change the outcome?\\n4. Which assumptions are being treated as facts but are actually guesses?\\n5. What alternative assumption set would lead to a different conclusion?\\nRespond in JSON: {assumptions_list, confidence_ratings, most_dangerous_assumption, disguised_guesses, alternative_assumption_set}"
    },
    "constraint_analysis": {
        "keywords": ["constraint", "limit", "bottleneck", "block", "barrier", "bound", "ceiling", "capacity", "theory of constraints"],
        "system": "You are a Theory of Constraints expert. You identify the single binding\\nconstraint, determine leverage points, and optimize around the true bottleneck.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What is the single binding constraint that limits everything else?\\n2. What resources/capacities are currently the ceiling?\\n3. How can the constraint be exploited (maximized as-is)?\\n4. How can the constraint be elevated (broken through)?\\n5. What new constraint emerges once the current one is broken?\\nRespond in JSON: {binding_constraint, current_ceilings, exploit_strategy, elevate_strategy, next_constraint}"
    }
}

standard_reasoning = [
    ('mental_models', ['mental model', 'latticework', 'Charlie Munger', 'framework']),
    ('game_theory', ['game theory', 'Nash equilibrium', 'dominant strategy', 'coordination']),
    ('expected_value', ['expected value', 'decision tree', 'EV', 'bet sizing']),
    ('counterfactual', ['counterfactual', 'what if', 'alternate history', 'scenario']),
    ('abductive_reasoning', ['abductive', 'best explanation', 'Sherlock Holmes', 'inference']),
    ('socratic_method', ['Socratic', 'questioning', 'recursive', 'truth']),
    ('second_order_thinking', ['second order', 'consequences', 'Howard Marks', 'ripple effect']),
    ('inversion', ['inversion', 'invert', 'failure path', 'avoidance']),
    ('pareto_analysis', ['Pareto', '80/20', 'leverage', 'vital few']),
    ('opportunity_cost', ['opportunity cost', 'foregone', 'alternative', 'choice']),
    ('regret_minimization', ['regret', 'Jeff Bezos', 'minimization', 'future self']),
    ('pre_mortem', ['pre-mortem', 'failure simulation', 'prospective hindsight']),
    ('sunk_cost_auditor', ['sunk cost', 'fallacy', 'path dependency', 'irreversible']),
    ('signal_vs_noise', ['signal', 'noise', 'meaningful', 'distraction']),
    ('critical_mass', ['critical mass', 'momentum', 'flywheel', 'threshold']),
    ('diminishing_returns', ['diminishing returns', 'marginal value', 'plateau', 'peak']),
    ('optionality_preservation', ['optionality', 'flexibility', 'irreversible', 'choice']),
    ('local_vs_global_optima', ['optima', 'local maximum', 'trap', 'global scan']),
    ('abstraction_levels', ['abstraction', 'micro', 'meso', 'macro', 'zoom']),
    ('synthesis_integrator', ['synthesis', 'integrator', 'coherent', 'unified'])
]

output_file = 'D:/KAN-PRISM/kan_prism/agents/cluster_reasoning.py'

with open(output_file, 'w', encoding='utf-8') as f:
    f.write("from kan_prism.agents.base_agent import BaseAgent\n\n")
    f.write("# ═══════════════════════════════════════════\n")
    f.write("# CORRECTED REASONING CLUSTER (R01-R30)\n")
    f.write("# ═══════════════════════════════════════════\n\n")
    
    for name, data in detailed_reasoning.items():
        class_name = to_camel_case(name) + "Agent"
        f.write(template_detailed.format(
            class_name=class_name,
            name=name,
            keywords=data['keywords'],
            system_prompt=data['system'],
            user_prompt=data['user']
        ))
    
    for name, keywords in standard_reasoning:
        class_name = to_camel_case(name) + "Agent"
        framework = name.replace('_', ' ').title()
        f.write(template_standard.format(
            class_name=class_name,
            name=name,
            keywords=keywords,
            framework=framework,
            input="{input}",
            context="{context}"
        ))

print(f"Successfully fixed agents in {output_file}")
