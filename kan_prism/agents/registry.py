from kan_prism.agents.base_agent import BaseAgent
from kan_prism.agents.cluster_knowledge import DomainExpertAgent, HistoricalPatternAgent, MarketIntelligenceAgent
from kan_prism.agents.cluster_reasoning import LogicalDeductionAgent, FirstPrinciplesAgent
from kan_prism.agents.cluster_risk import FinancialRiskAgent, ExecutionRiskAgent
from kan_prism.agents.cluster_analysis import SWOTAnalysisAgent, CostBenefitAgent
from kan_prism.agents.cluster_simulation import TimeShift1YrAgent, FailureModeSimulationAgent
from kan_prism.agents.cluster_improvement import SelfCriticAgent, SynthesizerAgent

class AgentRegistry:
    \"\"\"
    Registry of all KAN-PRISM agents.
    \"\"\"
    
    def __init__(self):
        self._agents: dict[str, BaseAgent] = {}
        self._register_all()
    
    def _register_all(self):
        agents = [
            # Knowledge
            DomainExpertAgent(),
            HistoricalPatternAgent(),
            MarketIntelligenceAgent(),
            
            # Reasoning
            LogicalDeductionAgent(),
            FirstPrinciplesAgent(),
            
            # Risk
            FinancialRiskAgent(),
            ExecutionRiskAgent(),
            
            # Analysis
            SWOTAnalysisAgent(),
            CostBenefitAgent(),
            
            # Simulation
            TimeShift1YrAgent(),
            FailureModeSimulationAgent(),
            
            # Improvement
            SelfCriticAgent(),
            SynthesizerAgent(),
        ]
        for agent in agents:
            self._agents[agent.name] = agent
    
    def get(self, name: str) -> BaseAgent | None:
        return self._agents.get(name)
    
    def get_all(self) -> list[BaseAgent]:
        return list(self._agents.values())
    
    def get_cluster(self, cluster: str) -> list[BaseAgent]:
        return [a for a in self._agents.values() if a.cluster == cluster]

_registry = None

def get_registry() -> AgentRegistry:
    global _registry
    if _registry is None:
        _registry = AgentRegistry()
    return _registry
