
def to_camel_case(s):
    return ''.join(word.capitalize() for word in s.split('_'))

template = """
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "knowledge"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return \"\"\"You are an expert in {domain}. Provide deep, specific analysis.\"\"\"
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {{input}}
Context: {{context}}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {{\"key_factors\": [str], \"considerations\": [str], \"common_mistakes\": [str], \"optimal_approach\": str, \"success_metrics\": [str]}}\"\"\"
"""

# K21-K60
agents_list = [
    ('social_dynamics', ['social', 'network', 'community', 'relationships', 'influence', 'trust']),
    ('resource_allocation', ['resource', 'budget', 'time', 'priority', 'trade-off', 'allocation']),
    ('risk_landscape', ['risk', 'threat', 'vulnerability', 'exposure', 'uncertainty', 'danger']),
    ('supply_chain', ['supply', 'vendor', 'procurement', 'logistics', 'delivery', 'chain']),
    ('intellectual_property', ['IP', 'patent', 'copyright', 'trademark', 'trade secret', 'proprietary']),
    ('ethics_values', ['ethics', 'values', 'moral', 'principle', 'integrity', 'fairness', 'right']),
    ('decision_frameworks', ['framework', 'methodology', 'approach', 'process', 'structure', 'model']),
    ('network_effects', ['network', 'viral', 'platform', 'marketplace', 'two-sided', 'flywheel']),
    ('pricing_strategy', ['price', 'pricing', 'monetization', 'freemium', 'subscription', 'revenue model']),
    ('growth_strategy', ['growth', 'scale', 'expand', 'acquire', 'retain', 'viral', 'referral']),
    ('product_strategy', ['product', 'feature', 'roadmap', 'MVP', 'iteration', 'user story']),
    ('sales_strategy', ['sales', 'pipeline', 'conversion', 'outbound', 'inbound', 'close', 'deal']),
    ('partnership_strategy', ['partnership', 'alliance', 'collaboration', 'joint', 'integrate', 'ecosystem']),
    ('crisis_management', ['crisis', 'emergency', 'disaster', 'recovery', 'contingency', 'backup']),
    ('change_management', ['change', 'transformation', 'adoption', 'resistance', 'culture shift']),
    ('negotiation_tactics', ['negotiation', 'deal', 'contract', 'terms', 'leverage', 'BATNA']),
    ('stakeholder_management', ['stakeholder', 'investor', 'board', 'shareholder', 'governance']),
    ('brand_building', ['brand', 'reputation', 'trust', 'identity', 'perception', 'positioning']),
    ('portfolio_management', ['portfolio', 'diversification', 'asset', 'investment', 'balance']),
    ('scenario_planning', ['scenario', 'contingency', 'plan B', 'what-if', 'alternative']),
    ('cognitive_performance', ['focus', 'productivity', 'performance', 'cognitive', 'mental clarity']),
    ('feedback_systems', ['feedback', 'loop', 'iteration', 'improve', 'learn', 'adapt']),
    ('culture_design', ['culture', 'values', 'norms', 'rituals', 'environment', 'atmosphere']),
    ('technical_debt', ['technical debt', 'code quality', 'refactor', 'maintainability', 'legacy']),
    ('user_acquisition', ['acquisition', 'CAC', 'funnel', 'channel', 'paid', 'organic', 'SEO']),
    ('retention_strategy', ['retention', 'churn', 'LTV', 'engagement', 'loyalty', 'stickiness']),
    ('infrastructure_ops', ['infrastructure', 'cloud', 'DevOps', 'CI/CD', 'reliability', 'uptime']),
    ('data_governance', ['data governance', 'privacy', 'GDPR', 'compliance', 'data quality']),
    ('revenue_diversification', ['revenue streams', 'diversification', 'multiple income', 'hybrid model']),
    ('exit_strategy', ['exit', 'acquisition', 'IPO', 'M&A', 'succession', 'wind-down']),
    ('regulatory_arbitrage', ['jurisdiction', 'regulatory gap', 'compliance advantage', 'arbitrage']),
    ('talent_acquisition', ['recruiting', 'talent', 'hiring', 'employer brand', 'headhunting']),
    ('compensation_design', ['compensation', 'equity', 'salary', 'incentive', 'retention bonus']),
    ('board_dynamics', ['board', 'governance', 'advisor', 'fiduciary', 'oversight']),
    ('investor_relations', ['investor', 'VC', 'angel', 'fundraise', 'pitch', 'term sheet']),
    ('media_relations', ['media', 'press', 'journalist', 'PR', 'coverage', 'narrative']),
    ('community_building', ['community', 'forum', 'user group', 'ambassador', 'advocate']),
    ('localization', ['localize', 'translate', 'cultural adaptation', 'regional', 'local market']),
    ('accessibility', ['accessibility', 'inclusive', 'disability', 'universal design', 'a11y']),
    ('knowledge_management', ['knowledge base', 'documentation', 'wiki', 'institutional memory', 'SOPs'])
]

output_file = 'D:/KAN-PRISM/kan_prism/agents/cluster_knowledge.py'

with open(output_file, 'a', encoding='utf-8') as f:
    for name, keywords in agents_list:
        domain = name.replace('_', ' ').title()
        class_name = to_camel_case(name)
        f.write(template.format(class_name=class_name, name=name, keywords=keywords, domain=domain))

print(f"Successfully appended {len(agents_list)} agents to {output_file}")
