
# Removed cluster imports to avoid circular issues during generation


# ═══════════════════════════════════════════
# CORRECTED INTEGRATION / RISK CLUSTER (RK01-RK25)
# ═══════════════════════════════════════════

def to_camel_case(s):
    return ''.join(word.capitalize() for word in s.split('_'))

template = '''
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "risk"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for {domain}.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {{name, probability, impact, risk_score, mitigation}}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL {domain} risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {{
  "risks": [
    {{
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }}
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}}"""
'''

# RK01-RK25
agents_list = [
    ('financial_risk', ['cash flow', 'solvency', 'market', 'credit', 'capital']),
    ('execution_risk', ['timeline', 'resources', 'team', 'process', 'delay']),
    ('market_risk', ['demand shift', 'competition', 'pricing pressure', 'customer']),
    ('technical_risk', ['complexity', 'debt', 'failure', 'obsolescence', 'security']),
    ('regulatory_risk', ['compliance', 'legal', 'policy change', 'permit']),
    ('reputational_risk', ['PR', 'brand damage', 'public perception', 'trust']),
    ('people_risk', ['key person', 'turnover', 'culture', 'skill gap', 'hiring']),
    ('competitive_risk', ['new entrant', 'disruption', 'price war', 'incumbent']),
    ('operational_risk', ['process failure', 'supply chain', 'ops', 'logistics']),
    ('strategic_risk', ['wrong direction', 'poor positioning', 'strategy failure']),
    ('cybersecurity_risk', ['data breach', 'attack', 'vulnerability', 'hacker']),
    ('concentration_risk', ['single customer', 'supplier', 'channel', 'dependency']),
    ('timing_risk', ['too early', 'too late', 'wrong market window', 'pacing']),
    ('assumption_risk', ['false assumption', 'fact-check', 'misconception']),
    ('black_swan_risk', ['low probability', 'extreme impact', 'unpredictable']),
    ('liquidity_risk', ['access to capital', 'cash flow', 'funding', 'solvency']),
    ('partnership_risk', ['partner', 'vendor', 'dependency', 'alliance']),
    ('adoption_risk', ['user adoption', 'customer acceptance', 'market fit']),
    ('scalability_risk', ['10x scale', 'bottleneck', 'load', 'growth limit']),
    ('quality_risk', ['output quality', 'defect', 'failure rate', 'accuracy']),
    ('cultural_risk', ['mismatch', 'team dysfunction', 'values conflict']),
    ('innovation_risk', ['out-innovated', 'unable to innovate', 'stagnation']),
    ('data_risk', ['data loss', 'corruption', 'privacy', 'integrity']),
    ('environmental_risk', ['climate', 'force majeure', 'sustainability', 'natural']),
    ('second_order_risk', ['mitigation trade-off', 'unexpected consequence', 'feedback'])
]

output_file = 'D:/KAN-PRISM/kan_prism/agents/cluster_integration.py'

with open(output_file, 'w', encoding='utf-8') as f:
    f.write("from kan_prism.agents.base_agent import BaseAgent\n\n")
    f.write("# ═══════════════════════════════════════════\n")
    f.write("# INTEGRATION / RISK CLUSTER (RK01-RK25)\n")
    f.write("# ═══════════════════════════════════════════\n\n")
    for name, keywords in agents_list:
        domain = name.replace('_', ' ').title()
        class_name = to_camel_case(name) + "Agent"
        f.write(template.format(
            class_name=class_name, 
            name=name, 
            keywords=keywords, 
            domain=domain,
            input="{input}",
            context="{context}"
        ))

print(f"Successfully created {len(agents_list)} agents in {output_file}")
