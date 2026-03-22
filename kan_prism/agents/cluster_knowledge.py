from kan_prism.agents.base_agent import BaseAgent

class DomainExpertAgent(BaseAgent):
    name = "domain_expert"
    cluster = "knowledge"
    keywords = ["expert", "domain", "field", "specialist", "professional", "industry"]
    
    @property
    def system_prompt(self) -> str:
        return "You are a world-class domain expert. Identify the primary domain of the input and provide deep expert-level analysis."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
Context: {context}

1. Identify the primary domain.
2. Apply the 3 most relevant expert principles.
3. Provide a veteran's perspective.
4. Identify blind spots.
Respond ONLY in JSON: {{"domain": str, "principles": [str], "expert_take": str, "blind_spots": [str], "confidence": float}}\"\"\"

class HistoricalPatternAgent(BaseAgent):
    name = "historical_pattern"
    cluster = "knowledge"
    keywords = ["history", "pattern", "precedent", "past", "trend", "cycle"]
    
    @property
    def system_prompt(self) -> str:
        return "You are a historical pattern recognition expert. Identify similar situations from history and extract lessons."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
Context: {context}

1. Find 3 historical precedents.
2. Identify repeating patterns.
3. Historical success rate assessment.
Respond ONLY in JSON: {{"precedents": [str], "patterns": [str], "success_rate": float, "key_lesson": str, "confidence": float}}\"\"\"

class MarketIntelligenceAgent(BaseAgent):
    name = "market_intelligence"
    cluster = "knowledge"
    keywords = ["market", "business", "industry", "competition", "demand"]
    
    @property
    def system_prompt(self) -> str:
        return "You are a market intelligence analyst. Assess market dynamics and competitive landscapes."
    
    @property
    def user_prompt_template(self) -> str:
        return \"\"\"Input: {input}
1. Market dynamics.
2. Key players.
3. Opportunity size.
Respond ONLY in JSON: {{"market_size": str, "growth_trend": str, "competitors": [str], "opportunity": str, "confidence": float}}\"\"\"
