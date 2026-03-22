
def to_camel_case(s):
    return ''.join(word.capitalize() for word in s.split('_'))

template = """
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "analysis"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return \"\"\"You are a specialized analytical agent. Your job: perform deep, evidence-based analysis.\"\"\"
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {{input}}
Context: {{context}}

1. Key insights according to {domain} analysis
2. Supporting evidence and data points
3. Main risks and opportunities revealed
4. Actionable recommendations based on this analysis
5. Overall assessment
Respond in JSON: {{\"key_insights\": [str], \"supporting_evidence\": [str], \"risks_and_opportunities\": [str], \"recommendations\": [str], \"overall_assessment\": str}}\"\"\"
"""

# A06-A30
agents_list = [
    ('trend_analysis', ['trend', 'extrapolate', 'future', 'shift', 'direction']),
    ('benchmark_analysis', ['benchmark', 'compare', 'industry', 'best-in-class']),
    ('stakeholder_analysis', ['stakeholder', 'interest', 'influence', 'position', 'power']),
    ('scenario_analysis', ['scenario', 'modeling', 'alternative', 'future']),
    ('decision_matrix', ['decision matrix', 'criteria', 'weights', 'multi-criteria']),
    ('impact_analysis', ['impact', 'downstream', 'consequence', 'ripple effect']),
    ('dependency_mapping', ['dependency', 'mapping', 'single point', 'failure', 'path']),
    ('resource_analysis', ['resource', 'audit', 'available', 'required', 'gap']),
    ('timeline_analysis', ['timeline', 'milestone', 'buffer', 'realistic', 'schedule']),
    ('competitive_analysis', ['competition', 'positioning', 'deep dive', 'advantage']),
    ('value_chain_analysis', ['value chain', 'Porter', 'activity', 'link', 'margin']),
    ('network_analysis', ['network', 'influence', 'relationship', 'connection']),
    ('sensitivity_analysis', ['sensitivity', 'variable', 'change', 'model', 'input']),
    ('portfolio_analysis', ['portfolio', 'balanced', 'diversified', 'mix']),
    ('cohort_analysis', ['cohort', 'segment', 'group', 'comparison', 'behavior']),
    ('funnel_analysis', ['funnel', 'conversion', 'leak', 'stage', 'drop-off']),
    ('leverage_analysis', ['leverage', 'maximum', 'minimum effort', '80/20']),
    ('return_on_effort', ['ROE', 'effort', 'return', 'efficiency']),
    ('complexity_analysis', ['complexity', 'manage', 'source', 'hidden']),
    ('technical_analysis', ['technical', 'pattern', 'quantitative', 'chart']),
    ('qualitative_analysis', ['qualitative', 'insight', 'depth', 'beyond numbers']),
    ('narrative_analysis', ['narrative', 'story', 'truth', 'messaging']),
    ('meta_analysis', ['meta', 'quality', 'audit', 'review']),
    ('synthesis_analysis', ['synthesis', 'integrate', 'unify', 'combine']),
    ('anomaly_detection', ['anomaly', 'pattern', 'outlier', 'deviation'])
]

output_file = 'D:/KAN-PRISM/kan_prism/agents/cluster_analysis.py'

with open(output_file, 'a', encoding='utf-8') as f:
    for name, keywords in agents_list:
        domain = name.replace('_', ' ').title()
        class_name = to_camel_case(name)
        f.write(template.format(class_name=class_name, name=name, keywords=keywords, domain=domain))

print(f"Successfully appended {len(agents_list)} agents to {output_file}")
