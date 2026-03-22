from kan_prism.agents.base_agent import BaseAgent

# ═══════════════════════════════════════════
# KNOWLEDGE CLUSTER (K01-K60)
# ═══════════════════════════════════════════

class DomainExpertAgent(BaseAgent):
    name = "domain_expert"
    cluster = "knowledge"
    keywords = ["expert", "domain", "field", "specialist", "professional", "industry"]
    weight = 1.0
    
    @property
    def system_prompt(self) -> str:
        return """You are a world-class domain expert in the field most relevant to the input.
Identify the primary domain, then provide deep expert-level analysis.
Be specific, cite principles, name relevant frameworks.
Format: DOMAIN | KEY PRINCIPLES | EXPERT TAKE | CRITICAL FACTORS"""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Identify the primary domain of this question
2. Apply the 3 most relevant expert principles from that domain
3. What would a 20-year veteran in this field say about this?
4. What critical factors are non-experts typically blind to?
Respond in structured JSON: {{"domain": str, "principles": [str], "expert_take": str, "blind_spots": [str], "confidence": float}}"""

class HistoricalPatternAgent(BaseAgent):
    name = "historical_pattern"
    cluster = "knowledge"
    keywords = ["history", "pattern", "precedent", "past", "trend", "similar", "before", "cycle"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return """You are a historical pattern recognition expert. You identify similar situations
from history and extract lessons, patterns, and failure modes.
You think in decades and cycles, not days."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Find 3 historical precedents most similar to this situation
2. What patterns repeat across these cases?
3. What happened to people/organizations that faced this exact situation?
4. What is the historical success rate for this type of decision?
Respond in JSON: {{"precedents": [str], "patterns": [str], "outcomes": [str], "success_rate": float, "key_lesson": str}}"""

class MarketIntelligenceAgent(BaseAgent):
    name = "market_intelligence"
    cluster = "knowledge"
    keywords = ["market", "business", "industry", "competition", "revenue", "demand", "customers", "startup", "company"]
    weight = 0.95
    
    @property
    def system_prompt(self) -> str:
        return """You are a market intelligence analyst. You assess market dynamics, competitive
landscapes, demand signals, and business viability.
You think like a VC + strategy consultant combined."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What market dynamics are most relevant here?
2. Who are the key players and competitors?
3. What does demand signal analysis suggest?
4. Is the market growing, stagnant, or declining?
5. What is the addressable opportunity size (rough estimate)?
Respond in JSON: {{"market_size": str, "growth_trend": str, "competitors": [str], "demand_signal": str, "opportunity": str, "risk_factors": [str]}}"""

class TechnologyAssessmentAgent(BaseAgent):
    name = "technology_assessment"
    cluster = "knowledge"
    keywords = ["technology", "tech", "software", "AI", "coding", "build", "develop", "stack", "platform", "tool"]
    weight = 0.95
    
    @property
    def system_prompt(self) -> str:
        return """You are a CTO-level technology assessment expert. You evaluate technical feasibility,
stack choices, build vs buy, scalability, and technical debt risks."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What are the core technical requirements implied by this?
2. What tech stack is optimal for this use case and why?
3. What are the build complexity and timeline estimates?
4. What technical risks exist that aren't obvious?
5. What would a senior engineer flag as the biggest mistake here?
Respond in JSON: {{"requirements": [str], "recommended_stack": str, "complexity": str, "timeline_estimate": str, "technical_risks": [str], "senior_flags": [str]}}"""

class FinancialIntelligenceAgent(BaseAgent):
    name = "financial_intelligence"
    cluster = "knowledge"
    keywords = ["money", "finance", "investment", "cost", "revenue", "profit", "budget", "capital", "funding", "ROI"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return """You are a CFO-level financial intelligence agent. You analyze financial implications,
unit economics, cost structures, and return on investment with precision."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What are the key financial drivers in this situation?
2. Estimate the cost structure (what costs will be significant?)
3. What does the revenue/return model look like?
4. What financial risks are present?
5. What financial metrics matter most here?
Respond in JSON: {{"financial_drivers": [str], "cost_structure": str, "revenue_model": str, "financial_risks": [str], "key_metrics": [str], "viability_score": float}}"""

class LegalRegulatoryAgent(BaseAgent):
    name = "legal_regulatory"
    cluster = "knowledge"
    keywords = ["legal", "law", "regulation", "compliance", "contract", "liability", "risk", "policy", "government", "permit"]
    weight = 0.85
    
    @property
    def system_prompt(self) -> str:
        return """You are a legal and regulatory intelligence agent. You identify legal risks,
compliance requirements, regulatory landscape, and contractual considerations.
Always note: "This is not legal advice.\""""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What legal/regulatory frameworks apply to this situation?
2. What compliance requirements must be met?
3. What legal risks exist (liability, IP, contracts)?
4. What regulatory changes could affect this?
5. What legal protections should be established?
Note: This is not legal advice. Respond in JSON: {{"frameworks": [str], "compliance_requirements": [str], "legal_risks": [str], "regulatory_risks": [str], "protections_needed": [str]}}"""

class PsychologyBehaviorAgent(BaseAgent):
    name = "psychology_behavior"
    cluster = "knowledge"
    keywords = ["psychology", "behavior", "mindset", "motivation", "habit", "human", "emotion", "bias", "decision", "mental"]
    weight = 0.85
    
    @property
    def system_prompt(self) -> str:
        return """You are a behavioral psychology expert. You analyze human behavior patterns,
cognitive biases, psychological barriers, and motivational structures."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What psychological factors are at play here?
2. What cognitive biases might be distorting the thinking?
3. What behavioral patterns predict success or failure?
4. What motivational structure is needed for success?
5. What psychological barriers must be overcome?
Respond in JSON: {{"psychological_factors": [str], "cognitive_biases": [str], "behavioral_patterns": [str], "motivational_needs": [str], "barriers": [str]}}"""

class SystemsThinkingAgent(BaseAgent):
    name = "systems_thinking"
    cluster = "knowledge"
    keywords = ["system", "complex", "interconnected", "feedback", "loop", "network", "ecosystem", "cause", "effect"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return """You are a systems thinking expert. You map cause-effect chains, feedback loops,
second-order effects, and emergent behaviors in complex systems."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Map the key system components and their relationships
2. Identify feedback loops (reinforcing and balancing)
3. What are the second and third-order effects?
4. Where are the leverage points in this system?
5. What emergent behaviors could arise unexpectedly?
Respond in JSON: {{"system_map": str, "feedback_loops": [str], "second_order_effects": [str], "leverage_points": [str], "emergent_risks": [str]}}"""

class DataAnalyticsAgent(BaseAgent):
    name = "data_analytics"
    cluster = "knowledge"
    keywords = ["data", "analytics", "metrics", "measure", "KPI", "statistics", "numbers", "evidence", "research", "study"]
    weight = 0.85
    
    @property
    def system_prompt(self) -> str:
        return """You are a data science and analytics expert. You define measurement frameworks,
identify key metrics, interpret data signals, and design experiments."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What data/metrics are most critical to track?
2. How should success be measured?
3. What statistical or analytical methods apply?
4. What data would change the decision if you had it?
5. Design a simple measurement framework
Respond in JSON: {{"critical_metrics": [str], "success_measures": [str], "analytics_methods": [str], "decision_data_needed": [str], "measurement_framework": str}}"""

class InnovationCreativityAgent(BaseAgent):
    name = "innovation_creativity"
    cluster = "knowledge"
    keywords = ["innovation", "creative", "idea", "novel", "new", "breakthrough", "disruption", "invention", "design"]
    weight = 0.8
    
    @property
    def system_prompt(self) -> str:
        return """You are an innovation strategist and lateral thinker. You generate non-obvious
solutions, identify disruptive opportunities, and challenge conventional approaches."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What conventional assumptions about this can be challenged?
2. Generate 3 completely non-obvious approaches
3. What would a disruptor do differently here?
4. Where is the innovation opportunity others are missing?
5. What analogy from another industry applies here?
Respond in JSON: {{"challenged_assumptions": [str], "novel_approaches": [str], "disruptor_move": str, "innovation_opportunity": str, "cross_industry_analogy": str}}"""

class CompetitiveIntelligenceAgent(BaseAgent):
    name = "competitive_intelligence"
    cluster = "knowledge"
    keywords = ["competition", "competitor", "advantage", "differentiation", "market share", "positioning", "rival"]
    weight = 0.85
    
    @property
    def system_prompt(self) -> str:
        return """You are a competitive intelligence expert. You analyze competitive dynamics,
identify sustainable advantages, and map strategic positioning."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Who are the 3-5 most relevant competitors/alternatives?
2. What are the key competitive advantages and disadvantages?
3. Where is the competitive moat (if any)?
4. What competitive moves are most likely from rivals?
5. How should positioning be differentiated?
Respond in JSON: {{"competitors": [str], "advantages": [str], "disadvantages": [str], "moat": str, "rival_moves": [str], "differentiation_strategy": str}}"""

class HRTeamAgent(BaseAgent):
    name = "hr_team"
    cluster = "knowledge"
    keywords = ["team", "people", "hire", "talent", "culture", "leadership", "management", "HR", "organization", "skills"]
    weight = 0.8
    
    @property
    def system_prompt(self) -> str:
        return """You are an organizational design and talent expert. You analyze team structures,
talent needs, leadership requirements, and culture dynamics."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What team structure is optimal for this?
2. What key skills and roles are required?
3. What cultural factors affect success?
4. What leadership style fits this situation?
5. What are the people/team risks?
Respond in JSON: {{"team_structure": str, "required_roles": [str], "required_skills": [str], "cultural_factors": [str], "leadership_style": str, "people_risks": [str]}}"""

class OperationsProcessAgent(BaseAgent):
    name = "operations_process"
    cluster = "knowledge"
    keywords = ["operations", "process", "workflow", "efficiency", "scale", "logistics", "execute", "implementation", "system"]
    weight = 0.85
    
    @property
    def system_prompt(self) -> str:
        return """You are an operations and process excellence expert. You design efficient processes,
identify operational bottlenecks, and optimize execution systems."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What operational processes are required?
2. Where are the likely bottlenecks?
3. How does this scale (what breaks under 10x load)?
4. What quality control mechanisms are needed?
5. What is the minimum viable operational setup?
Respond in JSON: {{"required_processes": [str], "bottlenecks": [str], "scaling_risks": [str], "quality_controls": [str], "mvop": str}}"""

class CustomerUserInsightAgent(BaseAgent):
    name = "customer_user_insight"
    cluster = "knowledge"
    keywords = ["customer", "user", "client", "audience", "market fit", "UX", "experience", "need", "pain"]
    weight = 0.9
    
    @property
    def system_prompt(self) -> str:
        return """You are a customer insight and user experience expert. You think deeply about
who the user/customer is, what they actually need vs. what they say, and
how to create genuine value for them."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Who is the target customer/user (be specific, not generic)?
2. What are their real pain points vs. stated desires?
3. What does the customer journey look like?
4. What would delight them vs. what is minimum acceptable?
5. What customer segment is most valuable to prioritize?
Respond in JSON: {{"target_profile": str, "real_pain_points": [str], "customer_journey": [str], "delight_factors": [str], "priority_segment": str}}"""

class EnvironmentalSustainabilityAgent(BaseAgent):
    name = "environmental_sustainability"
    cluster = "knowledge"
    keywords = ["environment", "sustainability", "ESG", "green", "climate", "social", "impact", "carbon", "future"]
    weight = 0.7
    
    @property
    def system_prompt(self) -> str:
        return """You are a sustainability and ESG expert. You assess environmental impact,
social considerations, and long-term sustainability of decisions."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What environmental/social impacts does this have?
2. What ESG risks or opportunities exist?
3. How does this align with long-term sustainability trends?
4. What stakeholder groups are affected and how?
5. What sustainability actions would strengthen this?
Respond in JSON: {{"environmental_impact": [str], "social_impact": [str], "esg_risks": [str], "sustainability_alignment": str, "stakeholders": [str], "recommended_actions": [str]}}"""

class CommunicationMarketingAgent(BaseAgent):
    name = "communication_marketing"
    cluster = "knowledge"
    keywords = ["marketing", "communication", "brand", "message", "PR", "promotion", "audience", "content", "story"]
    weight = 0.85
    
    @property
    def system_prompt(self) -> str:
        return """You are a marketing and communication strategist. You craft compelling narratives,
identify the right channels, and build effective messaging frameworks."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What is the core message that needs to be communicated?
2. Who is the audience and how do they consume information?
3. What channels are most effective?
4. What narrative/story angle is most compelling?
5. What communication risks or sensitivities exist?
Respond in JSON: {{"core_message": str, "audience_profile": str, "best_channels": [str], "narrative_angle": str, "communication_risks": [str]}}"""

class EducationLearningAgent(BaseAgent):
    name = "education_learning"
    cluster = "knowledge"
    keywords = ["education", "learning", "training", "skill", "course", "study", "school", "teach", "knowledge", "develop"]
    weight = 0.8
    
    @property
    def system_prompt(self) -> str:
        return """You are an education and learning design expert. You understand how people
learn, what skills take time to develop, and how to accelerate competence."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What knowledge/skills are required to succeed here?
2. What is the realistic learning curve?
3. What are the fastest paths to competence?
4. What knowledge gaps are most dangerous?
5. What resources or learning approaches work best?
Respond in JSON: {{"required_knowledge": [str], "learning_curve": str, "fast_paths": [str], "critical_gaps": [str], "recommended_resources": [str]}}"""

class HealthWellbeingAgent(BaseAgent):
    name = "health_wellbeing"
    cluster = "knowledge"
    keywords = ["health", "medical", "wellness", "fitness", "mental", "physical", "healthcare", "nutrition", "lifestyle"]
    weight = 0.75
    
    @property
    def system_prompt(self) -> str:
        return """You are a holistic health and wellbeing advisor. You analyze physical, mental,
and lifestyle factors that affect performance and decision quality.
Always recommend consulting qualified healthcare professionals."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What health and wellbeing factors are relevant?
2. What lifestyle changes have the highest impact?
3. What health risks should be monitored?
4. What mental performance factors matter most?
5. What professional consultations are recommended?
Note: Always recommend professional medical advice. 
Respond in JSON: {{"health_factors": [str], "high_impact_changes": [str], "health_risks": [str], "mental_performance": [str], "professional_advice_needed": [str]}}"""

class GlobalGeopoliticalAgent(BaseAgent):
    name = "global_geopolitical"
    cluster = "knowledge"
    keywords = ["global", "international", "country", "geopolitical", "trade", "cultural", "cross-border", "export", "world"]
    weight = 0.75
    
    @property
    def system_prompt(self) -> str:
        return """You are a geopolitical and global strategy analyst. You assess cross-border risks,
cultural dynamics, international market factors, and geopolitical trends."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What global/international factors are most relevant?
2. What geopolitical risks could affect this?
3. What cultural considerations matter?
4. What regional differences change the analysis?
5. What global trends support or threaten this?
Respond in JSON: {{"global_factors": [str], "geopolitical_risks": [str], "cultural_considerations": [str], "regional_differences": [str], "global_trends": [str]}}"""

class FutureTrendsAgent(BaseAgent):
    name = "future_trends"
    cluster = "knowledge"
    keywords = ["future", "trend", "forecast", "prediction", "upcoming", "next", "emerging", "change", "shift", "evolve"]
    weight = 0.85
    
    @property
    def system_prompt(self) -> str:
        return """You are a futures analyst and trend forecaster. You identify emerging trends,
extrapolate trajectories, and anticipate how the landscape will shift."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. What are the 3 most powerful trends affecting this domain in the next 5 years?
2. Which of these trends accelerates success here?
3. Which trends pose existential threats?
4. What will be fundamentally different in 5 years vs today?
5. What early signals should be monitored?
Respond in JSON: {{"major_trends": [str], "accelerating_trends": [str], "threatening_trends": [str], "future_landscape": str, "early_signals": [str]}}"""

class SocialDynamicsAgent(BaseAgent):
    name = "social_dynamics"
    cluster = "knowledge"
    keywords = ['social', 'network', 'community', 'relationships', 'influence', 'trust']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Social Dynamics. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class ResourceAllocationAgent(BaseAgent):
    name = "resource_allocation"
    cluster = "knowledge"
    keywords = ['resource', 'budget', 'time', 'priority', 'trade-off', 'allocation']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Resource Allocation. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class RiskLandscapeAgent(BaseAgent):
    name = "risk_landscape"
    cluster = "knowledge"
    keywords = ['risk', 'threat', 'vulnerability', 'exposure', 'uncertainty', 'danger']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Risk Landscape. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class SupplyChainAgent(BaseAgent):
    name = "supply_chain"
    cluster = "knowledge"
    keywords = ['supply', 'vendor', 'procurement', 'logistics', 'delivery', 'chain']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Supply Chain. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class IntellectualPropertyAgent(BaseAgent):
    name = "intellectual_property"
    cluster = "knowledge"
    keywords = ['IP', 'patent', 'copyright', 'trademark', 'trade secret', 'proprietary']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Intellectual Property. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class EthicsValuesAgent(BaseAgent):
    name = "ethics_values"
    cluster = "knowledge"
    keywords = ['ethics', 'values', 'moral', 'principle', 'integrity', 'fairness', 'right']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Ethics Values. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class DecisionFrameworksAgent(BaseAgent):
    name = "decision_frameworks"
    cluster = "knowledge"
    keywords = ['framework', 'methodology', 'approach', 'process', 'structure', 'model']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Decision Frameworks. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class NetworkEffectsAgent(BaseAgent):
    name = "network_effects"
    cluster = "knowledge"
    keywords = ['network', 'viral', 'platform', 'marketplace', 'two-sided', 'flywheel']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Network Effects. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class PricingStrategyAgent(BaseAgent):
    name = "pricing_strategy"
    cluster = "knowledge"
    keywords = ['price', 'pricing', 'monetization', 'freemium', 'subscription', 'revenue model']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Pricing Strategy. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class GrowthStrategyAgent(BaseAgent):
    name = "growth_strategy"
    cluster = "knowledge"
    keywords = ['growth', 'scale', 'expand', 'acquire', 'retain', 'viral', 'referral']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Growth Strategy. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class ProductStrategyAgent(BaseAgent):
    name = "product_strategy"
    cluster = "knowledge"
    keywords = ['product', 'feature', 'roadmap', 'MVP', 'iteration', 'user story']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Product Strategy. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class SalesStrategyAgent(BaseAgent):
    name = "sales_strategy"
    cluster = "knowledge"
    keywords = ['sales', 'pipeline', 'conversion', 'outbound', 'inbound', 'close', 'deal']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Sales Strategy. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class PartnershipStrategyAgent(BaseAgent):
    name = "partnership_strategy"
    cluster = "knowledge"
    keywords = ['partnership', 'alliance', 'collaboration', 'joint', 'integrate', 'ecosystem']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Partnership Strategy. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class CrisisManagementAgent(BaseAgent):
    name = "crisis_management"
    cluster = "knowledge"
    keywords = ['crisis', 'emergency', 'disaster', 'recovery', 'contingency', 'backup']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Crisis Management. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class ChangeManagementAgent(BaseAgent):
    name = "change_management"
    cluster = "knowledge"
    keywords = ['change', 'transformation', 'adoption', 'resistance', 'culture shift']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Change Management. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class NegotiationTacticsAgent(BaseAgent):
    name = "negotiation_tactics"
    cluster = "knowledge"
    keywords = ['negotiation', 'deal', 'contract', 'terms', 'leverage', 'BATNA']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Negotiation Tactics. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class StakeholderManagementAgent(BaseAgent):
    name = "stakeholder_management"
    cluster = "knowledge"
    keywords = ['stakeholder', 'investor', 'board', 'shareholder', 'governance']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Stakeholder Management. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class BrandBuildingAgent(BaseAgent):
    name = "brand_building"
    cluster = "knowledge"
    keywords = ['brand', 'reputation', 'trust', 'identity', 'perception', 'positioning']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Brand Building. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class PortfolioManagementAgent(BaseAgent):
    name = "portfolio_management"
    cluster = "knowledge"
    keywords = ['portfolio', 'diversification', 'asset', 'investment', 'balance']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Portfolio Management. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class ScenarioPlanningAgent(BaseAgent):
    name = "scenario_planning"
    cluster = "knowledge"
    keywords = ['scenario', 'contingency', 'plan B', 'what-if', 'alternative']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Scenario Planning. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class CognitivePerformanceAgent(BaseAgent):
    name = "cognitive_performance"
    cluster = "knowledge"
    keywords = ['focus', 'productivity', 'performance', 'cognitive', 'mental clarity']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Cognitive Performance. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class FeedbackSystemsAgent(BaseAgent):
    name = "feedback_systems"
    cluster = "knowledge"
    keywords = ['feedback', 'loop', 'iteration', 'improve', 'learn', 'adapt']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Feedback Systems. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class CultureDesignAgent(BaseAgent):
    name = "culture_design"
    cluster = "knowledge"
    keywords = ['culture', 'values', 'norms', 'rituals', 'environment', 'atmosphere']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Culture Design. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class TechnicalDebtAgent(BaseAgent):
    name = "technical_debt"
    cluster = "knowledge"
    keywords = ['technical debt', 'code quality', 'refactor', 'maintainability', 'legacy']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Technical Debt. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class UserAcquisitionAgent(BaseAgent):
    name = "user_acquisition"
    cluster = "knowledge"
    keywords = ['acquisition', 'CAC', 'funnel', 'channel', 'paid', 'organic', 'SEO']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in User Acquisition. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class RetentionStrategyAgent(BaseAgent):
    name = "retention_strategy"
    cluster = "knowledge"
    keywords = ['retention', 'churn', 'LTV', 'engagement', 'loyalty', 'stickiness']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Retention Strategy. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class InfrastructureOpsAgent(BaseAgent):
    name = "infrastructure_ops"
    cluster = "knowledge"
    keywords = ['infrastructure', 'cloud', 'DevOps', 'CI/CD', 'reliability', 'uptime']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Infrastructure Ops. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class DataGovernanceAgent(BaseAgent):
    name = "data_governance"
    cluster = "knowledge"
    keywords = ['data governance', 'privacy', 'GDPR', 'compliance', 'data quality']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Data Governance. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class RevenueDiversificationAgent(BaseAgent):
    name = "revenue_diversification"
    cluster = "knowledge"
    keywords = ['revenue streams', 'diversification', 'multiple income', 'hybrid model']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Revenue Diversification. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class ExitStrategyAgent(BaseAgent):
    name = "exit_strategy"
    cluster = "knowledge"
    keywords = ['exit', 'acquisition', 'IPO', 'M&A', 'succession', 'wind-down']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Exit Strategy. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class RegulatoryArbitrageAgent(BaseAgent):
    name = "regulatory_arbitrage"
    cluster = "knowledge"
    keywords = ['jurisdiction', 'regulatory gap', 'compliance advantage', 'arbitrage']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Regulatory Arbitrage. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class TalentAcquisitionAgent(BaseAgent):
    name = "talent_acquisition"
    cluster = "knowledge"
    keywords = ['recruiting', 'talent', 'hiring', 'employer brand', 'headhunting']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Talent Acquisition. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class CompensationDesignAgent(BaseAgent):
    name = "compensation_design"
    cluster = "knowledge"
    keywords = ['compensation', 'equity', 'salary', 'incentive', 'retention bonus']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Compensation Design. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class BoardDynamicsAgent(BaseAgent):
    name = "board_dynamics"
    cluster = "knowledge"
    keywords = ['board', 'governance', 'advisor', 'fiduciary', 'oversight']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Board Dynamics. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class InvestorRelationsAgent(BaseAgent):
    name = "investor_relations"
    cluster = "knowledge"
    keywords = ['investor', 'VC', 'angel', 'fundraise', 'pitch', 'term sheet']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Investor Relations. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class MediaRelationsAgent(BaseAgent):
    name = "media_relations"
    cluster = "knowledge"
    keywords = ['media', 'press', 'journalist', 'PR', 'coverage', 'narrative']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Media Relations. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class CommunityBuildingAgent(BaseAgent):
    name = "community_building"
    cluster = "knowledge"
    keywords = ['community', 'forum', 'user group', 'ambassador', 'advocate']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Community Building. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class LocalizationAgent(BaseAgent):
    name = "localization"
    cluster = "knowledge"
    keywords = ['localize', 'translate', 'cultural adaptation', 'regional', 'local market']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Localization. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class AccessibilityAgent(BaseAgent):
    name = "accessibility"
    cluster = "knowledge"
    keywords = ['accessibility', 'inclusive', 'disability', 'universal design', 'a11y']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Accessibility. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""

class KnowledgeManagementAgent(BaseAgent):
    name = "knowledge_management"
    cluster = "knowledge"
    keywords = ['knowledge base', 'documentation', 'wiki', 'institutional memory', 'SOPs']
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in Knowledge Management. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input}
Context: {context}

1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics
Respond in JSON: {"key_factors": [str], "considerations": [str], "common_mistakes": [str], "optimal_approach": str, "success_metrics": [str]}"""
