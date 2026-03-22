
def to_camel_case(s):
    return ''.join(word.capitalize() for word in s.split('_'))

template = """
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "improvement"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return \"\"\"You are a specialized improvement and refinement agent. Your job: identify specific improvements needed in the collective analysis.\"\"\"
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {{input}}
Context: {{context}}

1. Identify specific improvements needed in the collective analysis
2. Refine the analysis focusing on your specialty ({domain})
3. What is the most critical piece of missing information?
4. How does this refinement change the final recommendation?
5. Final refined insight
Respond in JSON: {{\"improvements_identified\": [str], \"refined_analysis\": str, \"missing_info\": str, \"recommendation_shift\": str, \"final_refined_insight\": str}}\"\"\"
"""

# I03-I15
agents_list = [
    ('gap_filler', ['gap', 'missing', 'incomplete', 'void', 'knowledge']),
    ('contradiction_resolver', ['contradiction', 'conflict', 'reconcile', 'discrepancy']),
    ('simplifier', ['simplify', 'clarity', 'concise', 'actionable', 'simple']),
    ('prioritizer', ['prioritize', 'urgent', 'important', 'impact', 'rank']),
    ('action_planner', ['action', 'plan', 'steps', 'execution', 'roadmap']),
    ('quick_wins_finder', ['quick wins', 'immediate', 'fast', 'short-term', '30 days']),
    ('long_term_planner', ['long-term', 'strategy', '90 days', '1 year', 'vision']),
    ('metric_definer', ['metrics', 'KPI', 'measure', 'success', 'tracking']),
    ('assumption_challenger', ['assumption', 'challenge', 'test', 'implicit', 'bias']),
    ('devil_in_details', ['details', 'implementation', 'nitty-gritty', 'execution risk']),
    ('communication_packager', ['communication', 'audience', 'packaging', 'narrative', 'story']),
    ('next_steps_generator', ['next steps', 'time-bound', 'specific', 'actionable']),
    ('quality_scorer', ['quality', 'score', 'audit', 'completeness', 'accuracy'])
]

output_file = 'D:/KAN-PRISM/kan_prism/agents/cluster_memory.py'

with open(output_file, 'a', encoding='utf-8') as f:
    for name, keywords in agents_list:
        domain = name.replace('_', ' ').title()
        class_name = to_camel_case(name)
        f.write(template.format(class_name=class_name, name=name, keywords=keywords, domain=domain))

print(f"Successfully appended {len(agents_list)} agents to {output_file}")
