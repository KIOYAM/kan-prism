# ============================================================
# AMADIS — COMPLETE PYTHON SKELETON CODEBASE
# ============================================================
# AI TOOL: Create each file at the exact path shown.
# Every section below = one file. Follow exactly.
# ============================================================

# ────────────────────────────────────────────────────────────
# FILE: requirements.txt
# ────────────────────────────────────────────────────────────
"""
fastapi==0.111.0
uvicorn[standard]==0.29.0
asyncpg==0.29.0
sqlalchemy[asyncio]==2.0.30
alembic==1.13.1
google-generativeai==0.7.2
pydantic==2.7.1
pydantic-settings==2.2.1
python-dotenv==1.0.1
redis==5.0.4
httpx==0.27.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
structlog==24.1.0
tenacity==8.3.0
psutil==5.9.8
prometheus-client==0.20.0
python-multipart==0.0.9
"""

# ────────────────────────────────────────────────────────────
# FILE: .env.example
# ────────────────────────────────────────────────────────────
"""
# ── AI ──────────────────────────────────────────────────────
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash
GEMINI_MAX_TOKENS=8192
GEMINI_TEMPERATURE=0.7

# ── DATABASE ─────────────────────────────────────────────────
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/amadis
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10

# ── REDIS (optional) ─────────────────────────────────────────
REDIS_URL=redis://localhost:6379/0
CACHE_TTL_SECONDS=3600

# ── APP ──────────────────────────────────────────────────────
APP_NAME=AMADIS
APP_VERSION=1.0.0
APP_ENV=production
SECRET_KEY=your_secret_key_minimum_32_chars_here
ALLOWED_ORIGINS=https://amadis.vercel.app,https://your-domain.com

# ── EXECUTION ────────────────────────────────────────────────
MAX_AGENTS_PER_RUN=40
MIN_AGENTS_PER_RUN=15
DEBATE_ROUNDS=3
CRITIC_ITERATIONS=2
AGENT_TIMEOUT_SECONDS=30
RUN_TIMEOUT_SECONDS=300

# ── RATE LIMITING ────────────────────────────────────────────
RATE_LIMIT_PER_MINUTE=10
RATE_LIMIT_PER_DAY=100
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/utils/logger.py
# ────────────────────────────────────────────────────────────
"""
import structlog
import logging
import sys

def setup_logging():
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        cache_logger_on_first_use=True,
    )

logger = structlog.get_logger()
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/utils/gemini_client.py
# ────────────────────────────────────────────────────────────
"""
import asyncio
import json
import re
from typing import Any, Optional
import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from amadis.utils.logger import logger
from amadis.config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)

class GeminiClient:
    \"\"\"
    Structured multi-stage Gemini API client.
    NEVER sends single mega-prompts. Always uses structured prompting.
    \"\"\"
    
    def __init__(self):
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
        self._semaphore = asyncio.Semaphore(10)  # Max 10 concurrent calls
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception),
        reraise=True
    )
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        expect_json: bool = True,
    ) -> dict[str, Any]:
        \"\"\"
        Single structured generation call.
        
        Args:
            system_prompt: System-level instructions for the agent
            user_prompt: The actual task/question
            temperature: 0.0-1.0 (lower = more deterministic)
            max_tokens: Max output tokens
            expect_json: If True, validates and parses JSON response
            
        Returns:
            dict with keys: content, raw_text, tokens_used, model
        \"\"\"
        async with self._semaphore:
            try:
                full_prompt = f"{system_prompt}\\n\\n{user_prompt}"
                if expect_json:
                    full_prompt += "\\n\\nIMPORTANT: Respond ONLY with valid JSON. No markdown, no explanation outside JSON."
                
                generation_config = genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                )
                
                response = await asyncio.to_thread(
                    self.model.generate_content,
                    full_prompt,
                    generation_config=generation_config,
                )
                
                raw_text = response.text.strip()
                
                if expect_json:
                    content = self._parse_json_response(raw_text)
                else:
                    content = {"text": raw_text}
                
                return {
                    "content": content,
                    "raw_text": raw_text,
                    "tokens_used": response.usage_metadata.total_token_count if hasattr(response, 'usage_metadata') else 0,
                    "model": settings.GEMINI_MODEL,
                    "success": True,
                }
                
            except Exception as e:
                logger.error("gemini_call_failed", error=str(e))
                raise
    
    async def generate_staged(
        self,
        stages: list[dict],
        context: dict = None
    ) -> list[dict]:
        \"\"\"
        Multi-stage structured prompting.
        Each stage can use outputs from previous stages.
        
        stages = [
            {"system": "...", "user": "...", "key": "stage1_output"},
            {"system": "...", "user": "...{stage1_output}...", "key": "stage2_output"},
        ]
        \"\"\"
        results = {}
        accumulated_context = context or {}
        
        for stage in stages:
            user_prompt = stage["user"].format(**accumulated_context)
            result = await self.generate(
                system_prompt=stage["system"],
                user_prompt=user_prompt,
                temperature=stage.get("temperature", 0.7),
                expect_json=stage.get("expect_json", True),
            )
            results[stage["key"]] = result["content"]
            accumulated_context[stage["key"]] = result["content"]
        
        return results
    
    def _parse_json_response(self, text: str) -> dict:
        \"\"\"Parse JSON from Gemini response, handling common formatting issues.\"\"\"
        # Remove markdown code blocks if present
        text = re.sub(r'```json\\s*', '', text)
        text = re.sub(r'```\\s*', '', text)
        text = text.strip()
        
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Try to find JSON within the text
            json_match = re.search(r'\\{.*\\}', text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            
            # Return raw text wrapped in dict as fallback
            logger.warning("json_parse_failed", raw_text=text[:200])
            return {"raw_text": text, "parse_error": True}


# Singleton instance
gemini = GeminiClient()
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/db/connection.py
# ────────────────────────────────────────────────────────────
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from amadis.config import settings
from amadis.utils.logger import logger

engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    echo=False,
    pool_pre_ping=True,
    pool_recycle=3600,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

async def check_db_connection():
    try:
        async with engine.begin() as conn:
            await conn.execute("SELECT 1")
        return True
    except Exception as e:
        logger.error("db_connection_failed", error=str(e))
        return False
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/agents/base_agent.py
# ────────────────────────────────────────────────────────────
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional
import time
import asyncio
from amadis.utils.gemini_client import gemini
from amadis.utils.logger import logger

@dataclass
class AgentOutput:
    agent_name: str
    cluster: str
    status: str                  # completed | failed | timeout | skipped
    raw_output: str
    structured_output: dict
    relevance_score: float       # 0.0-1.0
    quality_score: float         # 0.0-1.0
    confidence: float            # 0.0-1.0
    execution_ms: int
    prompt_tokens: int = 0
    completion_tokens: int = 0
    error_message: Optional[str] = None

class BaseAgent(ABC):
    \"\"\"
    Abstract base class for all AMADIS agents.
    
    Every agent must implement:
    - name: unique agent identifier
    - cluster: which cluster it belongs to
    - keywords: for relevance scoring
    - system_prompt: agent's personality/role
    - user_prompt_template: task template with {input} and {context}
    \"\"\"
    
    name: str = "base_agent"
    cluster: str = "knowledge"
    keywords: list[str] = []
    weight: float = 1.0
    timeout_seconds: int = 30
    
    @property
    @abstractmethod
    def system_prompt(self) -> str:
        pass
    
    @property
    @abstractmethod
    def user_prompt_template(self) -> str:
        pass
    
    def build_user_prompt(self, input_text: str, context: dict) -> str:
        return self.user_prompt_template.format(
            input=input_text,
            context=str(context)
        )
    
    async def run(self, input_text: str, context: dict = None) -> AgentOutput:
        \"\"\"
        Execute this agent. Called by the parallel orchestrator.
        NEVER override this — override system_prompt and user_prompt_template.
        \"\"\"
        start_ms = int(time.time() * 1000)
        context = context or {}
        
        try:
            result = await asyncio.wait_for(
                gemini.generate(
                    system_prompt=self.system_prompt,
                    user_prompt=self.build_user_prompt(input_text, context),
                    expect_json=True,
                ),
                timeout=self.timeout_seconds
            )
            
            execution_ms = int(time.time() * 1000) - start_ms
            
            structured = result["content"]
            quality = self._assess_quality(structured)
            
            return AgentOutput(
                agent_name=self.name,
                cluster=self.cluster,
                status="completed",
                raw_output=result["raw_text"],
                structured_output=structured,
                relevance_score=self.weight,
                quality_score=quality,
                confidence=structured.get("confidence", 0.7) if isinstance(structured, dict) else 0.5,
                execution_ms=execution_ms,
                prompt_tokens=result.get("tokens_used", 0),
            )
            
        except asyncio.TimeoutError:
            return AgentOutput(
                agent_name=self.name, cluster=self.cluster, status="timeout",
                raw_output="", structured_output={}, relevance_score=0,
                quality_score=0, confidence=0,
                execution_ms=int(time.time() * 1000) - start_ms,
                error_message=f"Timed out after {self.timeout_seconds}s"
            )
        except Exception as e:
            logger.error("agent_run_failed", agent=self.name, error=str(e))
            return AgentOutput(
                agent_name=self.name, cluster=self.cluster, status="failed",
                raw_output="", structured_output={}, relevance_score=0,
                quality_score=0, confidence=0,
                execution_ms=int(time.time() * 1000) - start_ms,
                error_message=str(e)
            )
    
    def _assess_quality(self, output: dict) -> float:
        \"\"\"Assess output quality (0.0-1.0). Override for custom quality checks.\"\"\"
        if not output or isinstance(output, dict) and output.get("parse_error"):
            return 0.1
        if isinstance(output, dict):
            # More keys = richer output = higher quality (up to a point)
            key_count = len(output.keys())
            if key_count >= 6:
                return 0.85
            elif key_count >= 4:
                return 0.70
            elif key_count >= 2:
                return 0.55
        return 0.40
    
    def compute_relevance(self, intent_keywords: list[str]) -> float:
        \"\"\"Compute relevance score against detected intent keywords.\"\"\"
        if not intent_keywords or not self.keywords:
            return self.weight * 0.5
        
        my_keywords = set(k.lower() for k in self.keywords)
        intent_kw = set(k.lower() for k in intent_keywords)
        
        overlap = len(my_keywords & intent_kw)
        max_possible = min(len(my_keywords), len(intent_kw))
        
        if max_possible == 0:
            return self.weight * 0.3
        
        keyword_score = overlap / max_possible
        return min(1.0, self.weight * (0.3 + keyword_score * 0.7))
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/core/orchestrator.py
# ────────────────────────────────────────────────────────────
"""
import asyncio
from typing import List
from amadis.agents.base_agent import BaseAgent, AgentOutput
from amadis.agents.registry import AgentRegistry
from amadis.utils.logger import logger
from amadis.config import settings

class ParallelOrchestrator:
    \"\"\"
    CORE RULE: ALL agents run in PARALLEL via asyncio.gather().
    NEVER run agents sequentially. This is the non-negotiable heart of AMADIS.
    \"\"\"
    
    def __init__(self):
        self.registry = AgentRegistry()
    
    async def run_parallel(
        self,
        agents: List[BaseAgent],
        input_text: str,
        context: dict = None,
    ) -> List[AgentOutput]:
        \"\"\"
        Execute ALL agents in true parallel.
        Returns all outputs including failures (do NOT silently drop failures).
        
        This is the method that makes AMADIS fast.
        A run of 40 agents takes the time of the SLOWEST single agent, not 40x.
        \"\"\"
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
        
        # Execute ALL in parallel — this is the key line
        results: List[AgentOutput] = await asyncio.gather(
            *coroutines,
            return_exceptions=False  # Exceptions handled inside each agent.run()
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
        
        # Sort by quality score descending
        completed.sort(key=lambda x: x.quality_score, reverse=True)
        
        return results  # Return ALL results, not just completed
    
    async def run_cluster_parallel(
        self,
        cluster_name: str,
        input_text: str,
        context: dict = None,
        max_agents: int = 10,
    ) -> List[AgentOutput]:
        \"\"\"Run only a specific cluster in parallel.\"\"\"
        agents = self.registry.get_cluster(cluster_name, max_agents)
        return await self.run_parallel(agents, input_text, context)
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/core/debate_engine.py
# ────────────────────────────────────────────────────────────
"""
from dataclasses import dataclass
from typing import List
from amadis.agents.base_agent import AgentOutput
from amadis.utils.gemini_client import gemini
from amadis.utils.logger import logger

@dataclass
class DebateResult:
    rounds_completed: int
    argument_position: str
    counter_position: str
    verdict: str
    winning_position: str          # argument | counter | draw | synthesis
    verdict_confidence: float
    final_synthesis: str

class DebateEngine:
    \"\"\"
    3-round cross-agent debate:
    Round 1: Primary argument (based on majority agent output)
    Round 2: Counter-argument (based on minority/opposing agents)
    Round 3: Judge verdict (neutral synthesis)
    
    RULE: Debate MUST complete before final synthesis.
    \"\"\"
    
    ARGUMENT_SYSTEM = \"\"\"
    You are presenting the PRIMARY CASE based on agent analysis.
    State the strongest argument clearly with evidence from the agent outputs.
    Be specific. Use the agent findings. Build the best case.
    \"\"\"
    
    COUNTER_SYSTEM = \"\"\"
    You are delivering the COUNTERARGUMENT.
    Challenge the primary argument. Find its weaknesses.
    Use contradicting evidence from the agent outputs.
    Be adversarial but honest.
    \"\"\"
    
    JUDGE_SYSTEM = \"\"\"
    You are the DEBATE JUDGE. You have heard both the argument and counterargument.
    Make a ruling: which position is stronger and why?
    Extract the truth from the tension between positions.
    Be decisive. Don't just say "both have merit" — rule on it.
    \"\"\"
    
    async def run(
        self,
        agent_outputs: List[AgentOutput],
        input_text: str,
        rounds: int = 3,
    ) -> DebateResult:
        
        completed_outputs = [o for o in agent_outputs if o.status == "completed"]
        if len(completed_outputs) < 2:
            return self._empty_debate_result()
        
        # Summarize agent outputs for debate context
        output_summary = self._summarize_outputs(completed_outputs)
        
        logger.info("debate_starting", rounds=rounds, agents=len(completed_outputs))
        
        # Round 1: Argument
        arg_result = await gemini.generate(
            system_prompt=self.ARGUMENT_SYSTEM,
            user_prompt=f"Original question: {input_text}\\n\\nAgent analysis:\\n{output_summary}\\n\\nBuild the primary argument.",
            expect_json=False,
        )
        argument = arg_result["content"].get("text", "")
        
        # Round 2: Counter
        counter_result = await gemini.generate(
            system_prompt=self.COUNTER_SYSTEM,
            user_prompt=f"Original question: {input_text}\\n\\nPrimary argument:\\n{argument}\\n\\nAgent analysis:\\n{output_summary}\\n\\nDeliver the counterargument.",
            expect_json=False,
        )
        counter = counter_result["content"].get("text", "")
        
        # Round 3: Judge
        judge_result = await gemini.generate(
            system_prompt=self.JUDGE_SYSTEM,
            user_prompt=f"Question: {input_text}\\n\\nARGUMENT:\\n{argument}\\n\\nCOUNTERARGUMENT:\\n{counter}\\n\\nDeliver your verdict. Respond in JSON: {{verdict, winning_position, confidence, synthesis}}",
            expect_json=True,
        )
        verdict_data = judge_result["content"]
        
        return DebateResult(
            rounds_completed=3,
            argument_position=argument,
            counter_position=counter,
            verdict=verdict_data.get("verdict", ""),
            winning_position=verdict_data.get("winning_position", "synthesis"),
            verdict_confidence=float(verdict_data.get("confidence", 0.7)),
            final_synthesis=verdict_data.get("synthesis", ""),
        )
    
    def _summarize_outputs(self, outputs: List[AgentOutput]) -> str:
        lines = []
        for o in outputs[:15]:  # Use top 15 agents for debate
            lines.append(f"[{o.agent_name}] Quality:{o.quality_score:.2f}\\n{str(o.structured_output)[:300]}")
        return "\\n---\\n".join(lines)
    
    def _empty_debate_result(self) -> DebateResult:
        return DebateResult(
            rounds_completed=0, argument_position="", counter_position="",
            verdict="Insufficient agent outputs for debate",
            winning_position="synthesis", verdict_confidence=0.5, final_synthesis=""
        )
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/core/critic_loop.py
# ────────────────────────────────────────────────────────────
"""
from dataclasses import dataclass
from typing import List
from amadis.core.debate_engine import DebateResult
from amadis.agents.base_agent import AgentOutput
from amadis.utils.gemini_client import gemini
from amadis.utils.logger import logger

@dataclass
class CriticResult:
    iterations_completed: int
    initial_quality: float
    final_quality: float
    improvement_delta: float
    improvements_made: List[str]
    final_synthesis: str

class CriticLoop:
    \"\"\"
    Self-Critic Loop: minimum 2 iterations, up to 3.
    
    Iteration 1: Critique the debate result
    Iteration 2: Improve based on critique
    Iteration 3 (if quality < 0.8): Final refinement
    
    RULE: MUST run at least 2 iterations. No shortcuts.
    \"\"\"
    
    CRITIC_SYSTEM = \"\"\"
    You are the AMADIS Self-Critic. Your job is brutal quality control.
    Find every flaw, gap, and weakness in the current synthesis.
    Be specific — vague criticism is useless.
    After critique, provide an improved version that addresses your criticism.
    \"\"\"
    
    async def run(
        self,
        debate_result: DebateResult,
        agent_outputs: List[AgentOutput],
        min_iterations: int = 2,
        max_iterations: int = 3,
        quality_threshold: float = 0.85,
    ) -> CriticResult:
        
        current_synthesis = debate_result.final_synthesis or debate_result.verdict
        improvements_made = []
        initial_quality = 0.6  # Estimated pre-critic quality
        current_quality = initial_quality
        
        logger.info("critic_loop_start", min_iterations=min_iterations)
        
        for i in range(max_iterations):
            is_final = (i >= min_iterations - 1) and (current_quality >= quality_threshold)
            
            # Always run minimum iterations
            if i < min_iterations:
                is_final = False
            
            result = await gemini.generate(
                system_prompt=self.CRITIC_SYSTEM,
                user_prompt=f\"\"\"
Current synthesis to critique and improve:
{current_synthesis}

Iteration: {i+1} of {max_iterations}
Current quality estimate: {current_quality:.2f}

1. List specific flaws (be brutal)
2. List missing critical insights  
3. Write an IMPROVED version that addresses all flaws
4. Rate the quality of your improved version (0.0-1.0)

Respond in JSON: {{
  flaws: [str],
  missing_insights: [str],
  improved_synthesis: str,
  quality_score: float,
  improvements_made: [str]
}}
\"\"\",
                expect_json=True,
            )
            
            content = result["content"]
            new_synthesis = content.get("improved_synthesis", current_synthesis)
            new_quality = float(content.get("quality_score", current_quality))
            improvements = content.get("improvements_made", [])
            
            improvements_made.extend(improvements)
            
            logger.info(
                "critic_iteration_complete",
                iteration=i+1,
                quality_before=current_quality,
                quality_after=new_quality,
                improvements=len(improvements),
            )
            
            current_synthesis = new_synthesis
            current_quality = new_quality
            
            if i >= min_iterations - 1 and current_quality >= quality_threshold:
                logger.info("critic_loop_early_stop", quality=current_quality)
                break
        
        return CriticResult(
            iterations_completed=i + 1,
            initial_quality=initial_quality,
            final_quality=current_quality,
            improvement_delta=current_quality - initial_quality,
            improvements_made=improvements_made,
            final_synthesis=current_synthesis,
        )
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/scoring/confidence.py
# ────────────────────────────────────────────────────────────
"""
from typing import List
from amadis.agents.base_agent import AgentOutput
from amadis.core.debate_engine import DebateResult
from amadis.core.critic_loop import CriticResult

class ConfidenceScorer:
    \"\"\"
    Compute final confidence score (0.0-1.0) from all signals.
    
    Factors:
    - Agent agreement rate (do agents agree or disagree?)
    - Average agent quality scores
    - Debate verdict confidence
    - Critic improvement (high delta = was low quality)
    - Agent count (more agents = more confidence)
    \"\"\"
    
    def score(
        self,
        agent_outputs: List[AgentOutput],
        debate_result: DebateResult,
        critic_result: CriticResult,
    ) -> float:
        
        completed = [o for o in agent_outputs if o.status == "completed"]
        if not completed:
            return 0.1
        
        # Factor 1: Average agent quality (weight: 30%)
        avg_quality = sum(o.quality_score for o in completed) / len(completed)
        
        # Factor 2: Agent consensus (weight: 25%)
        # Higher confidence if agent confidences agree (low variance)
        confidences = [o.confidence for o in completed if o.confidence > 0]
        if confidences:
            avg_confidence = sum(confidences) / len(confidences)
            variance = sum((c - avg_confidence) ** 2 for c in confidences) / len(confidences)
            consensus_score = max(0, 1 - variance * 5)  # Penalize high variance
        else:
            consensus_score = 0.5
        
        # Factor 3: Debate confidence (weight: 20%)
        debate_confidence = debate_result.verdict_confidence
        
        # Factor 4: Critic improvement (weight: 15%)
        # Large improvement delta means original was poor quality
        critic_penalty = min(0.3, critic_result.improvement_delta * 0.5) if critic_result.improvement_delta > 0 else 0
        critic_score = max(0.4, 1.0 - critic_penalty)
        
        # Factor 5: Agent coverage (weight: 10%)
        coverage_score = min(1.0, len(completed) / 20)  # Optimal at 20+ agents
        
        # Weighted combination
        final_score = (
            avg_quality * 0.30 +
            consensus_score * 0.25 +
            debate_confidence * 0.20 +
            critic_score * 0.15 +
            coverage_score * 0.10
        )
        
        return round(min(1.0, max(0.0, final_score)), 3)
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/scoring/risk.py
# ────────────────────────────────────────────────────────────
"""
from typing import List
from amadis.agents.base_agent import AgentOutput

class RiskScorer:
    \"\"\"
    Compute aggregate risk score (0.0-1.0) from risk cluster agents.
    Higher score = higher risk.
    \"\"\"
    
    RISK_AGENT_PREFIX = ["financial_risk", "execution_risk", "market_risk",
                          "technical_risk", "regulatory_risk", "reputational_risk",
                          "people_risk", "competitive_risk"]
    
    def score(self, agent_outputs: List[AgentOutput]) -> float:
        risk_outputs = [
            o for o in agent_outputs
            if o.cluster == "risk" and o.status == "completed"
        ]
        
        if not risk_outputs:
            # Estimate from non-risk agents mentioning risks
            return self._estimate_from_all_agents(agent_outputs)
        
        all_risk_scores = []
        
        for output in risk_outputs:
            structured = output.structured_output
            if isinstance(structured, dict):
                # Extract aggregate_risk_score if present
                if "aggregate_risk_score" in structured:
                    all_risk_scores.append(float(structured["aggregate_risk_score"]))
                # Extract from risks list
                elif "risks" in structured:
                    risks = structured["risks"]
                    if isinstance(risks, list):
                        for risk in risks:
                            if isinstance(risk, dict) and "risk_score" in risk:
                                all_risk_scores.append(float(risk["risk_score"]))
        
        if not all_risk_scores:
            return 0.5  # Default if no parseable risk scores
        
        # Use 75th percentile (not mean) to avoid averaging away high risks
        sorted_scores = sorted(all_risk_scores)
        p75_index = int(len(sorted_scores) * 0.75)
        return round(sorted_scores[p75_index], 3)
    
    def _estimate_from_all_agents(self, outputs: List[AgentOutput]) -> float:
        \"\"\"Rough risk estimate when no risk cluster agents ran.\"\"\"
        # Count how many agents flagged risks in their output
        risk_mentions = 0
        total = len([o for o in outputs if o.status == "completed"])
        
        for o in outputs:
            if o.status == "completed":
                text = str(o.structured_output).lower()
                if any(word in text for word in ["risk", "danger", "threat", "failure", "problem"]):
                    risk_mentions += 1
        
        if total == 0:
            return 0.5
        
        return round(min(0.9, risk_mentions / total * 0.8), 3)
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/memory/ledger.py
# ────────────────────────────────────────────────────────────
"""
import uuid
import hashlib
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from amadis.utils.logger import logger

class Ledger:
    \"\"\"
    Immutable audit trail. Every run MUST open and close a ledger entry.
    This is the FIRST thing that runs and the LAST thing that runs.
    
    The ledger cannot be deleted. It is the permanent record of AMADIS decisions.
    \"\"\"
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def open(
        self,
        input_text: str,
        source: str = "api",
        user_id: str = None,
    ) -> str:
        \"\"\"
        Open a new ledger entry. Returns run_id.
        MUST be called before any agent execution begins.
        \"\"\"
        run_id = str(uuid.uuid4())
        input_hash = hashlib.sha256(input_text.encode()).hexdigest()
        
        await self.db.execute(
            text(\"\"\"
                INSERT INTO ledger (run_id, input_text, input_hash, source, user_id, status)
                VALUES (:run_id, :input_text, :input_hash, :source, :user_id, 'open')
            \"\"\"),
            {
                "run_id": run_id,
                "input_text": input_text,
                "input_hash": input_hash,
                "source": source,
                "user_id": user_id,
            }
        )
        await self.db.commit()
        
        logger.info("ledger_opened", run_id=run_id)
        return run_id
    
    async def close(
        self,
        run_id: str,
        final_output: dict,
        confidence_score: float,
        risk_score: float,
        feasibility_score: float,
        agents_selected: int,
        agents_completed: int,
        agents_failed: int,
        processing_time_ms: int,
        gemini_calls: int,
        status: str = "completed",
        intent_domain: str = None,
    ):
        \"\"\"
        Close the ledger entry with final results.
        MUST be called after synthesis is complete.
        \"\"\"
        await self.db.execute(
            text(\"\"\"
                UPDATE ledger SET
                    status = :status,
                    closed_at = NOW(),
                    confidence_score = :confidence_score,
                    risk_score = :risk_score,
                    feasibility_score = :feasibility_score,
                    final_synthesis = :final_synthesis,
                    final_output_json = :final_output_json::jsonb,
                    agents_selected = :agents_selected,
                    agents_completed = :agents_completed,
                    agents_failed = :agents_failed,
                    processing_time_ms = :processing_time_ms,
                    gemini_calls = :gemini_calls,
                    intent_domain = :intent_domain
                WHERE run_id = :run_id
            \"\"\"),
            {
                "run_id": run_id,
                "status": status,
                "confidence_score": confidence_score,
                "risk_score": risk_score,
                "feasibility_score": feasibility_score,
                "final_synthesis": final_output.get("final_synthesis", ""),
                "final_output_json": str(final_output),
                "agents_selected": agents_selected,
                "agents_completed": agents_completed,
                "agents_failed": agents_failed,
                "processing_time_ms": processing_time_ms,
                "gemini_calls": gemini_calls,
                "intent_domain": intent_domain,
            }
        )
        await self.db.commit()
        logger.info("ledger_closed", run_id=run_id, status=status)
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/core/meta_controller.py
# ────────────────────────────────────────────────────────────
"""
import time
import asyncio
from dataclasses import dataclass
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from amadis.core.orchestrator import ParallelOrchestrator
from amadis.core.debate_engine import DebateEngine
from amadis.core.critic_loop import CriticLoop
from amadis.core.agent_selector import AgentSelector
from amadis.core.intent_extractor import IntentExtractor
from amadis.core.synthesizer import Synthesizer
from amadis.simulation.time_shift import TimeShiftSimulation
from amadis.simulation.failure_replay import FailureReplay
from amadis.scoring.confidence import ConfidenceScorer
from amadis.scoring.risk import RiskScorer
from amadis.memory.ledger import Ledger
from amadis.memory.agent_memory import AgentMemory
from amadis.memory.meta_learning import MetaLearning
from amadis.utils.logger import logger
from amadis.config import settings

@dataclass
class AnalysisRequest:
    input_text: str
    context: dict = None
    max_agents: int = 40
    debate_rounds: int = 3
    critic_iterations: int = 2
    include_simulation: bool = True
    include_failure_replay: bool = True
    source: str = "api"
    user_id: str = None

class MetaController:
    \"\"\"
    THE GOD AGENT. Orchestrates the complete AMADIS execution flow.
    
    Execution flow (MUST follow exactly):
    1.  Ledger open
    2.  Intent extraction
    3.  Agent selection
    4.  Parallel execution (asyncio.gather)
    5.  Memory store
    6.  Cross-agent debate
    7.  Self-critic loop (min 2 iterations)
    8.  Time simulation
    9.  Failure replay
    10. Knowledge gap check
    11. Final synthesis
    12. Confidence + Risk scoring
    13. Ledger close
    14. Meta-learning update
    15. Return response
    \"\"\"
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.orchestrator = ParallelOrchestrator()
        self.debate_engine = DebateEngine()
        self.critic_loop = CriticLoop()
        self.agent_selector = AgentSelector()
        self.intent_extractor = IntentExtractor()
        self.synthesizer = Synthesizer()
        self.time_sim = TimeShiftSimulation()
        self.failure_replay = FailureReplay()
        self.confidence_scorer = ConfidenceScorer()
        self.risk_scorer = RiskScorer()
        self.ledger = Ledger(db)
        self.agent_memory = AgentMemory(db)
        self.meta_learning = MetaLearning(db)
    
    async def analyze(self, request: AnalysisRequest) -> dict:
        start_time = time.time()
        run_id = None
        gemini_calls = 0
        
        try:
            # ── STEP 1: Open Ledger ──────────────────────────────
            run_id = await self.ledger.open(
                input_text=request.input_text,
                source=request.source,
                user_id=request.user_id,
            )
            
            # ── STEP 2: Extract Intent ───────────────────────────
            intent = await self.intent_extractor.extract(request.input_text)
            gemini_calls += 1
            
            # ── STEP 3: Select Agents ────────────────────────────
            agents = self.agent_selector.select(
                intent=intent,
                max_agents=request.max_agents,
            )
            
            # ── STEP 4: Parallel Execution ───────────────────────
            # THIS IS THE CORE — ALL AGENTS IN PARALLEL
            agent_outputs = await self.orchestrator.run_parallel(
                agents=agents,
                input_text=request.input_text,
                context={"intent": intent, **(request.context or {})},
            )
            gemini_calls += len([o for o in agent_outputs if o.status == "completed"])
            
            # ── STEP 5: Store in Memory ──────────────────────────
            await self.agent_memory.store_batch(run_id, agent_outputs)
            
            # ── STEP 6: Cross-Agent Debate ───────────────────────
            debate_result = await self.debate_engine.run(
                agent_outputs=agent_outputs,
                input_text=request.input_text,
                rounds=request.debate_rounds,
            )
            gemini_calls += request.debate_rounds
            
            # ── STEP 7: Self-Critic Loop ─────────────────────────
            critic_result = await self.critic_loop.run(
                debate_result=debate_result,
                agent_outputs=agent_outputs,
                min_iterations=request.critic_iterations,
            )
            gemini_calls += critic_result.iterations_completed
            
            # ── STEP 8: Time Simulation ──────────────────────────
            simulations = {}
            if request.include_simulation:
                simulations = await self.time_sim.run(
                    synthesis=critic_result.final_synthesis,
                    input_text=request.input_text,
                    horizons=["1yr", "3yr", "5yr"],
                )
                gemini_calls += 3
            
            # ── STEP 9: Failure Replay ───────────────────────────
            failures = []
            if request.include_failure_replay:
                failures = await self.failure_replay.run(
                    synthesis=critic_result.final_synthesis,
                    input_text=request.input_text,
                )
                gemini_calls += 1
            
            # ── STEP 10: Knowledge Gap Check ─────────────────────
            gaps = await self.synthesizer.detect_knowledge_gaps(
                agent_outputs=agent_outputs,
                intent=intent,
            )
            gemini_calls += 1
            
            # ── STEP 11: Final Synthesis ─────────────────────────
            final_synthesis = await self.synthesizer.synthesize(
                agent_outputs=agent_outputs,
                debate_result=debate_result,
                critic_result=critic_result,
                simulations=simulations,
                failures=failures,
                gaps=gaps,
                input_text=request.input_text,
            )
            gemini_calls += 1
            
            # ── STEP 12: Score ───────────────────────────────────
            confidence_score = self.confidence_scorer.score(
                agent_outputs, debate_result, critic_result
            )
            risk_score = self.risk_scorer.score(agent_outputs)
            feasibility_score = self._compute_feasibility(agent_outputs)
            
            processing_ms = int((time.time() - start_time) * 1000)
            completed = [o for o in agent_outputs if o.status == "completed"]
            failed = [o for o in agent_outputs if o.status != "completed"]
            
            # ── STEP 13: Close Ledger ────────────────────────────
            response = self._build_response(
                run_id=run_id,
                input_text=request.input_text,
                intent=intent,
                agents=agents,
                agent_outputs=agent_outputs,
                debate_result=debate_result,
                critic_result=critic_result,
                simulations=simulations,
                failures=failures,
                gaps=gaps,
                final_synthesis=final_synthesis,
                confidence_score=confidence_score,
                risk_score=risk_score,
                feasibility_score=feasibility_score,
                processing_ms=processing_ms,
            )
            
            await self.ledger.close(
                run_id=run_id,
                final_output=response,
                confidence_score=confidence_score,
                risk_score=risk_score,
                feasibility_score=feasibility_score,
                agents_selected=len(agents),
                agents_completed=len(completed),
                agents_failed=len(failed),
                processing_time_ms=processing_ms,
                gemini_calls=gemini_calls,
                intent_domain=intent.get("domain"),
            )
            
            # ── STEP 14: Meta Learning ───────────────────────────
            await self.meta_learning.record(
                run_id=run_id,
                domain=intent.get("domain"),
                agents_used=[a.name for a in agents],
                quality=confidence_score,
                processing_ms=processing_ms,
            )
            
            return response
            
        except Exception as e:
            if run_id:
                await self.ledger.close(
                    run_id=run_id, final_output={}, confidence_score=0,
                    risk_score=1.0, feasibility_score=0,
                    agents_selected=0, agents_completed=0, agents_failed=1,
                    processing_time_ms=int((time.time() - start_time) * 1000),
                    gemini_calls=gemini_calls, status="failed"
                )
            logger.error("meta_controller_failed", error=str(e), run_id=run_id)
            raise
    
    def _build_response(self, **kwargs) -> dict:
        return {
            "run_id": kwargs["run_id"],
            "input": kwargs["input_text"],
            "intent": kwargs["intent"],
            "agents_used": [{"name": a.name, "cluster": a.cluster} for a in kwargs["agents"]],
            "agent_count": len(kwargs["agents"]),
            "completed_count": len([o for o in kwargs["agent_outputs"] if o.status == "completed"]),
            "debate_summary": kwargs["debate_result"].verdict,
            "debate_winning_position": kwargs["debate_result"].winning_position,
            "critic_iterations": kwargs["critic_result"].iterations_completed,
            "critic_improvements": kwargs["critic_result"].improvements_made,
            "time_projections": kwargs["simulations"],
            "failure_scenarios": kwargs["failures"],
            "knowledge_gaps": kwargs["gaps"],
            "final_synthesis": kwargs["final_synthesis"],
            "confidence_score": kwargs["confidence_score"],
            "risk_score": kwargs["risk_score"],
            "feasibility_score": kwargs["feasibility_score"],
            "processing_time_ms": kwargs["processing_ms"],
            "ledger_id": kwargs["run_id"],
        }
    
    def _compute_feasibility(self, agent_outputs) -> float:
        for o in agent_outputs:
            if o.agent_name == "feasibility_analysis" and o.status == "completed":
                score = o.structured_output.get("overall_score")
                if score is not None:
                    return round(float(score) / 10.0, 3)  # Convert 0-10 to 0-1
        return 0.6  # Default
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/main.py
# ────────────────────────────────────────────────────────────
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
import time

from amadis.config import settings
from amadis.db.connection import get_db, check_db_connection
from amadis.core.meta_controller import MetaController, AnalysisRequest
from amadis.utils.logger import logger, setup_logging
from amadis.api.routes import analyze, ledger, agents, health

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("amadis_starting", version=settings.APP_VERSION)
    
    db_ok = await check_db_connection()
    if not db_ok:
        logger.error("database_connection_failed_on_startup")
    
    logger.info("amadis_ready")
    yield
    logger.info("amadis_shutting_down")

app = FastAPI(
    title="AMADIS API",
    description="Autonomous Multi-Agent Decision Intelligence System",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request timing middleware
@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    response.headers["X-Process-Time"] = str(round((time.time() - start) * 1000, 2))
    return response

# Routes
app.include_router(health.router, tags=["health"])
app.include_router(analyze.router, prefix="/api/v1", tags=["analyze"])
app.include_router(ledger.router, prefix="/api/v1", tags=["ledger"])
app.include_router(agents.router, prefix="/api/v1", tags=["agents"])

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("unhandled_exception", error=str(exc), path=request.url.path)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/api/routes/analyze.py
# ────────────────────────────────────────────────────────────
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from amadis.db.connection import get_db
from amadis.core.meta_controller import MetaController, AnalysisRequest
from amadis.utils.logger import logger

router = APIRouter()

class AnalyzeRequest(BaseModel):
    input: str = Field(..., min_length=10, max_length=10000)
    context: Optional[dict] = None
    options: Optional[dict] = None

class AnalyzeResponse(BaseModel):
    run_id: str
    input: str
    intent: dict
    agents_used: list
    agent_count: int
    completed_count: int
    debate_summary: str
    debate_winning_position: str
    critic_iterations: int
    critic_improvements: list
    time_projections: dict
    failure_scenarios: list
    knowledge_gaps: list
    final_synthesis: str
    confidence_score: float
    risk_score: float
    feasibility_score: float
    processing_time_ms: int
    ledger_id: str

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(
    request: AnalyzeRequest,
    db: AsyncSession = Depends(get_db),
):
    \"\"\"
    Main analysis endpoint. Runs full AMADIS pipeline.
    
    - Selects 15-40 agents based on input
    - Runs all agents in parallel
    - Runs cross-agent debate (3 rounds)
    - Runs self-critic loop (2+ iterations)
    - Runs time simulations (1yr, 3yr, 5yr)
    - Runs failure replay analysis
    - Returns synthesis with confidence + risk scores
    \"\"\"
    options = request.options or {}
    
    analysis_request = AnalysisRequest(
        input_text=request.input,
        context=request.context,
        max_agents=options.get("max_agents", 40),
        debate_rounds=options.get("debate_rounds", 3),
        critic_iterations=options.get("critic_iterations", 2),
        include_simulation=options.get("include_simulation", True),
        include_failure_replay=options.get("include_failure_replay", True),
    )
    
    controller = MetaController(db)
    
    try:
        result = await controller.analyze(analysis_request)
        return result
    except Exception as e:
        logger.error("analyze_endpoint_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/api/routes/health.py
# ────────────────────────────────────────────────────────────
"""
from fastapi import APIRouter
from amadis.db.connection import check_db_connection
from amadis.config import settings

router = APIRouter()

@router.get("/health")
async def health():
    db_ok = await check_db_connection()
    return {
        "status": "healthy" if db_ok else "degraded",
        "version": settings.APP_VERSION,
        "database": "connected" if db_ok else "disconnected",
        "service": "AMADIS",
    }

@router.get("/")
async def root():
    return {"service": "AMADIS", "version": settings.APP_VERSION, "docs": "/docs"}
"""

# ────────────────────────────────────────────────────────────
# FILE: amadis/config.py
# ────────────────────────────────────────────────────────────
"""
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # AI
    GEMINI_API_KEY: str
    GEMINI_MODEL: str = "gemini-1.5-flash"
    GEMINI_MAX_TOKENS: int = 8192
    GEMINI_TEMPERATURE: float = 0.7
    
    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_TTL_SECONDS: int = 3600
    
    # App
    APP_NAME: str = "AMADIS"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "production"
    SECRET_KEY: str
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    
    # Execution
    MAX_AGENTS_PER_RUN: int = 40
    MIN_AGENTS_PER_RUN: int = 15
    DEBATE_ROUNDS: int = 3
    CRITIC_ITERATIONS: int = 2
    AGENT_TIMEOUT_SECONDS: int = 30
    RUN_TIMEOUT_SECONDS: int = 300
    
    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 10
    RATE_LIMIT_PER_DAY: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
"""
