import asyncio
from typing import List
from kan_prism.agents.base_agent import BaseAgent, AgentOutput
from kan_prism.utils.logger import logger

class ParallelOrchestrator:
    \"\"\"
    CORE RULE: ALL agents run in PARALLEL via asyncio.gather().
    \"\"\"
    
    async def run_parallel(
        self,
        agents: List[BaseAgent],
        input_text: str,
        context: dict = None,
    ) -> List[AgentOutput]:
        \"\"\"
        Execute ALL agents in true parallel.
        \"\"\"
        context = context or {}
        logger.info("parallel_execution_start", agent_count=len(agents))
        
        coroutines = [
            agent.run(input_text=input_text, context=context)
            for agent in agents
        ]
        
        results: List[AgentOutput] = await asyncio.gather(*coroutines)
        
        logger.info("parallel_execution_complete", total=len(results))
        return results
