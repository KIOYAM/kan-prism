from abc import ABC, abstractmethod
from typing import Any, Optional
from pydantic import BaseModel
from kan_prism.utils.gemini_client import gemini
from kan_prism.utils.logger import logger

class AgentOutput(BaseModel):
    agent_name: str
    cluster: str
    status: str = "pending"
    raw_output: Optional[str] = None
    structured_output: Optional[dict[str, Any]] = None
    confidence: float = 0.0
    risk_score: float = 0.0
    execution_ms: int = 0
    tokens_used: int = 0
    error: Optional[str] = None

class BaseAgent(ABC):
    """
    Abstract Base Class for all KAN-PRISM agents.
    Every agent must implement its own system_prompt and user_prompt_template.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def cluster(self) -> str:
        pass

    @property
    @abstractmethod
    def keywords(self) -> list[str]:
        pass

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        pass

    @property
    @abstractmethod
    def user_prompt_template(self) -> str:
        pass

    def compute_relevance(self, input_keywords: list[str]) -> float:
        """Compute agent relevance score based on keyword overlap."""
        if not input_keywords:
            return 0.5
        overlap = set(self.keywords) & set(input_keywords)
        return len(overlap) / len(input_keywords)

    async def run(self, input_text: str, context: Optional[dict] = None) -> AgentOutput:
        """Execute the agent using Gemini structured prompting."""
        import time
        start_time = time.time()
        
        try:
            user_prompt = self.user_prompt_template.format(
                input=input_text,
                context=json.dumps(context) if context else "{}"
            )
            
            result = await gemini.generate(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt,
                expect_json=True
            )
            
            execution_ms = int((time.time() - start_time) * 1000)
            
            return AgentOutput(
                agent_name=self.name,
                cluster=self.cluster,
                status="completed",
                raw_output=result["raw_text"],
                structured_output=result["content"],
                confidence=result["content"].get("confidence", 0.7),
                risk_score=result["content"].get("risk_score", 0.0),
                execution_ms=execution_ms,
                tokens_used=result["tokens_used"]
            )
            
        except Exception as e:
            execution_ms = int((time.time() - start_time) * 1000)
            logger.error("agent_execution_failed", agent=self.name, error=str(e))
            return AgentOutput(
                agent_name=self.name,
                cluster=self.cluster,
                status="failed",
                error=str(e),
                execution_ms=execution_ms
            )

import json
