import asyncio
from typing import List, Optional
from kan_prism.agents.base_agent import BaseAgent, AgentOutput
from kan_prism.agents.registry import get_registry
from kan_prism.utils.logger import logger
from kan_prism.config import settings

class ParallelOrchestrator:
    """
    CORE RULE: ALL agents run in PARALLEL via asyncio.gather().
    NEVER run agents sequentially. This is the non-negotiable heart of KAN-PRISM.
    """
    
    def __init__(self):
        self.registry = get_registry()
    
    async def run_parallel(
        self,
        agents: List[BaseAgent],
        input_text: str,
        context: Optional[dict] = None,
    ) -> List[AgentOutput]:
        """
        Execute ALL agents in true parallel.
        Returns all outputs including failures and timeouts.
        
        This is the method that makes KAN-PRISM exceptionally fast.
        A run of 40 agents takes the time of the SLOWEST single agent.
        """
        context = context or {}
        
        logger.info(
            "parallel_execution_start",
            agent_count=len(agents),
            agents=[a.name for a in agents]
        )
        
        # Create coroutines for all agents simultaneously
        coroutines = [
            agent.run(input_text=input_text, context=context)
            for agent in agents
        ]
        
        # ── CORE PARALLEL EXECUTION ──
        # Exceptions are handled internally within each agent's .run() method.
        # This returns a list of AgentOutput objects in the same order as the agents list.
        results: List[AgentOutput] = await asyncio.gather(
            *coroutines,
            return_exceptions=False
        )
        
        completed = [r for r in results if r.status == "completed"]
        failed = [r for r in results if r.status == "failed"]
        timeout = [r for r in results if r.status == "timeout"]
        
        logger.info(
            "parallel_execution_complete",
            total=len(results),
            completed=len(completed),
            failed=len(failed),
            timeout=len(timeout),
        )
        
        return results
    
    async def run_cluster_parallel(
        self,
        cluster_name: str,
        input_text: str,
        context: Optional[dict] = None,
    ) -> List[AgentOutput]:
        """Run all agents in a specific cluster in parallel."""
        agents = self.registry.get_cluster(cluster_name)
        return await self.run_parallel(agents, input_text, context)

    async def run_selection_parallel(
        self,
        agent_names: List[str],
        input_text: str,
        context: Optional[dict] = None,
    ) -> List[AgentOutput]:
        """Run a specific list of agents by name in parallel."""
        agents = []
        for name in agent_names:
            agent = self.registry.get(name)
            if agent:
                agents.append(agent)
            else:
                logger.warning("agent_not_found_for_selection", agent_name=name)
        
        return await self.run_parallel(agents, input_text, context)

# Singleton orchestrator for the system
orchestrator = ParallelOrchestrator()
