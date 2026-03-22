import inspect
from kan_prism.agents.base_agent import BaseAgent
from kan_prism.agents import (
    cluster_knowledge,
    cluster_reasoning,
    cluster_simulation,
    cluster_memory,
    cluster_analysis,
    cluster_integration
)

class AgentRegistry:
    """
    Registry of all KAN-PRISM agents.
    Total agents: 180 (60K + 30R + 25I/RK + 30A + 20S + 15M/I)
    
    This registry automatically discovers and instantiates all agent classes 
    inheriting from BaseAgent within the cluster modules.
    """
    
    def __init__(self):
        self._agents: dict[str, BaseAgent] = {}
        self._register_all()
    
    def _register_all(self):
        # ── Automated registration for all 6 clusters ──
        clusters = [
            cluster_knowledge,
            cluster_reasoning,
            cluster_simulation,
            cluster_memory,
            cluster_analysis,
            cluster_integration
        ]
        
        for module in clusters:
            for name, obj in inspect.getmembers(module):
                # Filter for classes that inherit from BaseAgent but are not BaseAgent itself
                if inspect.isclass(obj) and issubclass(obj, BaseAgent) and obj is not BaseAgent:
                    agent_instance = obj()
                    if agent_instance.name in self._agents:
                        # Safety check for duplicate agent names
                        continue
                    self._agents[agent_instance.name] = agent_instance
    
    def get(self, name: str) -> BaseAgent | None:
        return self._agents.get(name)
    
    def get_all(self) -> list[BaseAgent]:
        return list(self._agents.values())
    
    def get_cluster(self, cluster: str) -> list[BaseAgent]:
        """
        Returns all agents belonging to a specific cluster.
        Note: The 'cluster' property on the agent is used for filtering.
        """
        return [a for a in self._agents.values() if a.cluster == cluster]
    
    def count(self) -> int:
        return len(self._agents)

# Global registry singleton
_registry = None

def get_registry() -> AgentRegistry:
    global _registry
    if _registry is None:
        _registry = AgentRegistry()
    return _registry
