from kan_prism.agents.base_agent import BaseAgent

# ═══════════════════════════════════════════
# INTEGRATION / RISK CLUSTER (RK01-RK25)
# ═══════════════════════════════════════════


class FinancialRiskAgentAgent(BaseAgent):
    name = "financial_risk"
    cluster = "risk"
    keywords = ['cash flow', 'solvency', 'market', 'credit', 'capital']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Financial Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Financial Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class ExecutionRiskAgentAgent(BaseAgent):
    name = "execution_risk"
    cluster = "risk"
    keywords = ['timeline', 'resources', 'team', 'process', 'delay']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Execution Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Execution Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class MarketRiskAgentAgent(BaseAgent):
    name = "market_risk"
    cluster = "risk"
    keywords = ['demand shift', 'competition', 'pricing pressure', 'customer']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Market Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Market Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class TechnicalRiskAgentAgent(BaseAgent):
    name = "technical_risk"
    cluster = "risk"
    keywords = ['complexity', 'debt', 'failure', 'obsolescence', 'security']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Technical Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Technical Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class RegulatoryRiskAgentAgent(BaseAgent):
    name = "regulatory_risk"
    cluster = "risk"
    keywords = ['compliance', 'legal', 'policy change', 'permit']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Regulatory Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Regulatory Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class ReputationalRiskAgentAgent(BaseAgent):
    name = "reputational_risk"
    cluster = "risk"
    keywords = ['PR', 'brand damage', 'public perception', 'trust']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Reputational Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Reputational Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class PeopleRiskAgentAgent(BaseAgent):
    name = "people_risk"
    cluster = "risk"
    keywords = ['key person', 'turnover', 'culture', 'skill gap', 'hiring']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for People Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL People Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class CompetitiveRiskAgentAgent(BaseAgent):
    name = "competitive_risk"
    cluster = "risk"
    keywords = ['new entrant', 'disruption', 'price war', 'incumbent']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Competitive Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Competitive Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class OperationalRiskAgentAgent(BaseAgent):
    name = "operational_risk"
    cluster = "risk"
    keywords = ['process failure', 'supply chain', 'ops', 'logistics']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Operational Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Operational Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class StrategicRiskAgentAgent(BaseAgent):
    name = "strategic_risk"
    cluster = "risk"
    keywords = ['wrong direction', 'poor positioning', 'strategy failure']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Strategic Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Strategic Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class CybersecurityRiskAgentAgent(BaseAgent):
    name = "cybersecurity_risk"
    cluster = "risk"
    keywords = ['data breach', 'attack', 'vulnerability', 'hacker']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Cybersecurity Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Cybersecurity Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class ConcentrationRiskAgentAgent(BaseAgent):
    name = "concentration_risk"
    cluster = "risk"
    keywords = ['single customer', 'supplier', 'channel', 'dependency']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Concentration Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Concentration Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class TimingRiskAgentAgent(BaseAgent):
    name = "timing_risk"
    cluster = "risk"
    keywords = ['too early', 'too late', 'wrong market window', 'pacing']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Timing Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Timing Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class AssumptionRiskAgentAgent(BaseAgent):
    name = "assumption_risk"
    cluster = "risk"
    keywords = ['false assumption', 'fact-check', 'misconception']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Assumption Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Assumption Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class BlackSwanRiskAgentAgent(BaseAgent):
    name = "black_swan_risk"
    cluster = "risk"
    keywords = ['low probability', 'extreme impact', 'unpredictable']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Black Swan Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Black Swan Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class LiquidityRiskAgentAgent(BaseAgent):
    name = "liquidity_risk"
    cluster = "risk"
    keywords = ['access to capital', 'cash flow', 'funding', 'solvency']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Liquidity Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Liquidity Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class PartnershipRiskAgentAgent(BaseAgent):
    name = "partnership_risk"
    cluster = "risk"
    keywords = ['partner', 'vendor', 'dependency', 'alliance']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Partnership Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Partnership Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class AdoptionRiskAgentAgent(BaseAgent):
    name = "adoption_risk"
    cluster = "risk"
    keywords = ['user adoption', 'customer acceptance', 'market fit']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Adoption Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Adoption Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class ScalabilityRiskAgentAgent(BaseAgent):
    name = "scalability_risk"
    cluster = "risk"
    keywords = ['10x scale', 'bottleneck', 'load', 'growth limit']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Scalability Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Scalability Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class QualityRiskAgentAgent(BaseAgent):
    name = "quality_risk"
    cluster = "risk"
    keywords = ['output quality', 'defect', 'failure rate', 'accuracy']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Quality Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Quality Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class CulturalRiskAgentAgent(BaseAgent):
    name = "cultural_risk"
    cluster = "risk"
    keywords = ['mismatch', 'team dysfunction', 'values conflict']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Cultural Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Cultural Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class InnovationRiskAgentAgent(BaseAgent):
    name = "innovation_risk"
    cluster = "risk"
    keywords = ['out-innovated', 'unable to innovate', 'stagnation']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Innovation Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Innovation Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class DataRiskAgentAgent(BaseAgent):
    name = "data_risk"
    cluster = "risk"
    keywords = ['data loss', 'corruption', 'privacy', 'integrity']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Data Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Data Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class EnvironmentalRiskAgentAgent(BaseAgent):
    name = "environmental_risk"
    cluster = "risk"
    keywords = ['climate', 'force majeure', 'sustainability', 'natural']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Environmental Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Environmental Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""

class SecondOrderRiskAgentAgent(BaseAgent):
    name = "second_order_risk"
    cluster = "risk"
    keywords = ['mitigation trade-off', 'unexpected consequence', 'feedback']
    
    @property
    def system_prompt(self) -> str:
        return """You are a specialized risk analyst for Second Order Risk.
Your job: identify, quantify, and prioritize risks in your domain.
Always output: {name, probability, impact, risk_score, mitigation}
Be brutally honest. Do not downplay risks to be polite."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

Analyze ALL Second Order Risk risks present.
For each risk:
1. Name and describe it precisely
2. Probability (0.0-1.0) with reasoning
3. Impact if it materializes (0.0-1.0)
4. Early warning signals
5. Mitigation strategy

Respond in JSON: {
  "risks": [
    {
      "name": str,
      "description": str,
      "probability": float,
      "impact": float,
      "risk_score": float,
      "warning_signals": [str],
      "mitigation": str
    }
  ],
  "aggregate_risk_score": float,
  "top_risk": str,
  "immediate_action": str
}"""
