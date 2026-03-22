from kan_prism.utils.gemini_client import gemini

class IntentExtractor:
    
    SYSTEM = \"\"\"
    You are an intent and context extraction specialist.
    Your job: analyze any input and extract structured intent metadata.
    This metadata drives which agents get selected for the analysis.
    \"\"\"
    
    USER_TEMPLATE = \"\"\"
    Input to analyze: {input}
    
    Extract:
    1. Primary domain (career/business/technology/health/education/legal/finance/personal/other)
    2. Complexity level (low/medium/high/extreme)
    3. Key keywords (8-15 keywords)
    4. Question type (decision/analysis/planning/etc.)
    5. Time sensitivity (immediate/short/long/timeless)
    6. Stakes level (low/medium/high/critical)
    7. Required expertise areas
    
    Respond ONLY in JSON: {{
      "domain": str,
      "complexity": str,
      "keywords": [str],
      "question_type": str,
      "time_sensitivity": str,
      "stakes": str,
      "required_expertise": [str]
    }}
    \"\"\"
    
    async def extract(self, input_text: str) -> dict:
        result = await gemini.generate(
            system_prompt=self.SYSTEM,
            user_prompt=self.USER_TEMPLATE.format(input=input_text),
            temperature=0.3,
            expect_json=True,
        )
        return result["content"]
