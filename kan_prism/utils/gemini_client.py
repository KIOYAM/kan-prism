import asyncio
import json
import re
from typing import Any, Optional
import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from kan_prism.utils.logger import logger
from kan_prism.config import settings

# Configure Gemini with API Key from settings
genai.configure(api_key=settings.GEMINI_API_KEY)

class GeminiClient:
    """
    Structured multi-stage Gemini API client for KAN-PRISM.
    NEVER sends single mega-prompts. Always uses structured prompting.
    """
    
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
        """
        Single structured generation call.
        """
        async with self._semaphore:
            try:
                full_prompt = f"{system_prompt}\n\n{user_prompt}"
                if expect_json:
                    full_prompt += "\n\nIMPORTANT: Respond ONLY with valid JSON. No markdown, no explanation outside JSON."
                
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
        """
        Multi-stage structured prompting.
        """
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
        """Parse JSON from Gemini response, handling common formatting issues."""
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        text = text.strip()
        
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            
            logger.warning("json_parse_failed", raw_text=text[:200])
            return {"raw_text": text, "parse_error": True}

# Singleton instance for the system
gemini = GeminiClient()
