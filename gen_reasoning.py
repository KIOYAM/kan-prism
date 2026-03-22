
def to_camel_case(s):
    return ''.join(word.capitalize() for word in s.split('_'))

template = """
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "reasoning"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return \"\"\"You are an expert in {domain}. Provide deep, specific reasoning.\"\"\"
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {{input}}
Context: {{context}}

1. Key mental models/frameworks applicable
2. Core logic and reasoning chain
3. Potential blind spots or fallacies
4. Best case vs Worst case scenarios
5. Final recommendation based on this model
Respond in JSON: {{\"applied_models\": [str], \"reasoning_chain\": [str], \"blind_spots\": [str], \"scenarios\": dict, \"recommendation\": str}}\"\"\"
"""

# R11-R30
agents_list = [
    ('mental_models', ['mental models', 'Munger', 'latticework', 'multidisciplinary']),
    ('game_theory', ['game theory', 'Nash', 'strategy', 'equilibrium', 'coordination']),
    ('expected_value', ['expected value', 'EV', 'betting', 'odds', 'risk-reward']),
    ('counterfactual', ['counterfactual', 'what if', 'alternative history', 'causal']),
    ('abductive_reasoning', ['abduction', 'inference', 'best explanation', 'Sherlock']),
    ('socratic_method', ['Socratic', 'questioning', 'recursive', 'first principles']),
    ('second_order_thinking', ['second order', 'consequences', 'long-term', 'ripple effect']),
    ('inversion', ['inversion', 'invert', 'failure mode', 'avoidance']),
    ('pareto_analysis', ['Pareto', '80/20', 'efficiency', 'leverage']),
    ('opportunity_cost', ['opportunity cost', 'alternative', 'trade-off', 'choice']),
    ('regret_minimization', ['regret', 'future-self', 'Bezos', 'long-term']),
    ('lateral_thinking', ['lateral', 'creative', 'non-linear', 'Edward de Bono']),
    ('reductio_ad_absurdum', ['reductio', 'absurd', 'logic', 'contradiction']),
    ('scenario_mapping', ['scenario', 'future', 'possibility', 'branching']),
    ('cognitive_reframing', ['reframing', 'perspective', 'mindset', 'psychology']),
    ('relevance_realization', ['relevance', 'focus', 'signal', 'noise', 'Vervaeke']),
    ('uncertainty_quantification', ['uncertainty', 'quantify', 'error bar', 'confidence interval']),
    ('decision_tree_analysis', ['decision tree', 'branch', 'sequential', 'outcomes']),
    ('information_theory_reasoning', ['information theory', 'entropy', 'signal', 'compression', 'Shannon']),
    ('moral_reasoning', ['moral', 'ethics', 'philosophy', 'deontology', 'utilitarianism'])
]

output_file = 'D:/KAN-PRISM/kan_prism/agents/cluster_reasoning.py'

with open(output_file, 'a', encoding='utf-8') as f:
    for name, keywords in agents_list:
        domain = name.replace('_', ' ').title()
        class_name = to_camel_case(name)
        f.write(template.format(class_name=class_name, name=name, keywords=keywords, domain=domain))

print(f"Successfully appended {len(agents_list)} agents to {output_file}")
