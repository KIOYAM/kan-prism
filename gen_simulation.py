
def to_camel_case(s):
    return ''.join(word.capitalize() for word in s.split('_'))

template = """
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "simulation"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return \"\"\"You are a specialized simulation agent. Not just predicting, but simulating the full experience of a specific scenario.\"\"\"
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {{input}}
Context: {{context}}

1. Describe the simulated scenario in detail
2. What are the key dynamics at play?
3. What is the most likely outcome of this specific simulation?
4. What are the main risks revealed?
5. What is the single best preparation for this scenario?
Respond in JSON: {{\"scenario_description\": str, \"key_dynamics\": [str], \"simulation_outcome\": str, \"risks_revealed\": [str], \"preparation_strategy\": str}}\"\"\"
"""

# S06-S20
agents_list = [
    ('market_disruption_sim', ['market', 'disruption', 'change', 'shift', 'new entrant']),
    ('competitive_response_sim', ['competition', 'response', 'retaliation', 'move', 'counter-move']),
    ('adoption_curve_sim', ['adoption', 'curve', 'diffusion', 'users', 'growth']),
    ('resource_constraint_sim', ['resource', 'constraint', 'scarcity', 'lack', 'limit']),
    ('scale_stress_sim', ['scale', 'stress', '10x', '100x', 'load', 'capacity']),
    ('black_swan_sim', ['black swan', 'unexpected', 'outlier', 'impact', 'extreme']),
    ('regulatory_change_sim', ['regulatory', 'law', 'change', 'policy', 'government']),
    ('team_change_sim', ['team', 'change', 'turnover', 'key person', 'leadership']),
    ('pivot_sim', ['pivot', 'strategy change', 'direction', 'adaptation']),
    ('partnership_failure_sim', ['partnership', 'failure', 'breakdown', 'alliance', 'trust']),
    ('economic_downturn_sim', ['economy', 'downturn', 'recession', 'financial', 'crisis']),
    ('technology_shift_sim', ['technology', 'shift', 'obsolete', 'innovation', 'next gen']),
    ('reputational_crisis_sim', ['reputation', 'crisis', 'PR', 'brand', 'trust', 'public']),
    ('acquisition_sim', ['acquisition', 'M&A', 'buy', 'sell', 'exit', 'merge']),
    ('iteration_velocity_sim', ['iteration', 'velocity', 'speed', 'agile', 'learning rate'])
]

output_file = 'D:/KAN-PRISM/kan_prism/agents/cluster_simulation.py'

with open(output_file, 'a', encoding='utf-8') as f:
    for name, keywords in agents_list:
        description = name.replace('_', ' ').title()
        class_name = to_camel_case(name)
        f.write(template.format(class_name=class_name, name=name, keywords=keywords, domain=description))

print(f"Successfully appended {len(agents_list)} agents to {output_file}")
