from kan_prism.agents.base_agent import BaseAgent
from kan_prism.agents.registry import get_registry
from kan_prism.utils.logger import logger

class AgentSelector:
    \"\"\"
    Dynamically select 15-40 agents based on intent.
    \"\"\"
    
    CLUSTER_MINIMUMS = {
        "knowledge": 5,
        "reasoning": 4,
        "risk": 3,
        "analysis": 3,
        "simulation": 2,
        "improvement": 2,
    }
    
    TOTAL_MIN = 15
    TOTAL_MAX = 40
    
    def select(self, intent: dict, max_agents: int = 40) -> list[BaseAgent]:
        registry = get_registry()
        all_agents = registry.get_all()
        keywords = intent.get("keywords", [])
        
        # Score every agent
        scored = []
        for agent in all_agents:
            score = agent.compute_relevance(keywords)
            scored.append((agent, score))
        
        # Sort by score
        scored.sort(key=lambda x: x[1], reverse=True)
        
        selected = []
        # Ensure improvement agents (synthesizer, critic) are included
        improvement_agents = [a for a in all_agents if a.cluster == "improvement"]
        selected.extend(improvement_agents)
        
        # Fill cluster minimums
        already_selected = {a.name for a in selected}
        for cluster, minimum in self.CLUSTER_MINIMUMS.items():
            if cluster == "improvement": continue
            cluster_agents = [a for a, s in scored if a.cluster == cluster]
            count = len([a for a in selected if a.cluster == cluster])
            needed = minimum - count
            for a in cluster_agents:
                if needed <= 0: break
                if a.name not in already_selected:
                    selected.append(a)
                    already_selected.add(a.name)
                    needed -= 1
        
        # Fill remaining slots with highest-scoring agents
        for agent, score in scored:
            if len(selected) >= max_agents:
                break
            if agent.name not in already_selected:
                selected.append(agent)
                already_selected.add(agent.name)
        
        logger.info("agents_selected", count=len(selected))
        return selected
