from kan_prism.agents.base_agent import BaseAgent

# ═══════════════════════════════════════════
# CORRECTED KNOWLEDGE CLUSTER (K01-K60)
# ═══════════════════════════════════════════

def to_camel_case(s):
    return ''.join(word.capitalize() for word in s.split('_'))

template_detailed = '''
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "knowledge"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return """{system_prompt}"""
    
    @property
    def user_prompt_template(self) -> str:
        return """{user_prompt}"""
'''

template_standard = '''
class {class_name}Agent(BaseAgent):
    name = "{name}"
    cluster = "knowledge"
    keywords = {keywords}
    
    @property
    def system_prompt(self) -> str:
        return """You are an expert in {domain_name}. Provide deep, specific analysis."""
    
    @property
    def user_prompt_template(self) -> str:
        return """Input: {input} | Context: {context}
1. Key factors in this domain relevant to the input
2. Most important considerations
3. Common mistakes in this domain
4. Optimal approach
5. Success metrics

Respond in JSON: {{
  "key_factors": [str],
  "considerations": [str],
  "common_mistakes": [str],
  "optimal_approach": str,
  "success_metrics": [str]
}}"""
'''

detailed_agents = {
    "domain_expert": {
        "keywords": ["expert", "domain", "field", "specialist", "professional", "industry"],
        "system": "You are a world-class domain expert in the field most relevant to the input.\\nIdentify the primary domain, then provide deep expert-level analysis.\\nBe specific, cite principles, name relevant frameworks.\\nFormat: DOMAIN | KEY PRINCIPLES | EXPERT TAKE | CRITICAL FACTORS",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. Identify the primary domain of this question\\n2. Apply the 3 most relevant expert principles from that domain\\n3. What would a 20-year veteran in this field say about this?\\n4. What critical factors are non-experts typically blind to?\\nRespond in JSON: {domain, principles, expert_take, blind_spots, confidence}"
    },
    "historical_pattern": {
        "keywords": ["history", "pattern", "precedent", "past", "trend", "similar", "before", "cycle"],
        "system": "You are a historical pattern recognition expert. You identify similar situations\\nfrom history and extract lessons, patterns, and failure modes.\\nYou think in decades and cycles, not days.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. Find 3 historical precedents most similar to this situation\\n2. What patterns repeat across these cases?\\n3. What happened to people/organizations that faced this exact situation?\\n4. What is the historical success rate for this type of decision?\\nRespond in JSON: {precedents, patterns, outcomes, success_rate, key_lesson}"
    },
    "market_intelligence": {
        "keywords": ["market", "business", "industry", "competition", "revenue", "demand", "customers", "startup", "company"],
        "system": "You are a market intelligence analyst. You assess market dynamics, competitive\\nlandscapes, demand signals, and business viability.\\nYou think like a VC + strategy consultant combined.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What market dynamics are most relevant here?\\n2. Who are the key players and competitors?\\n3. What does demand signal analysis suggest?\\n4. Is the market growing, stagnant, or declining?\\n5. What is the addressable opportunity size (rough estimate)?\\nRespond in JSON: {market_size, growth_trend, competitors, demand_signal, opportunity, risk_factors}"
    },
    "technology_assessment": {
        "keywords": ["technology", "tech", "software", "AI", "coding", "build", "develop", "stack", "platform", "tool"],
        "system": "You are a CTO-level technology assessment expert. You evaluate technical feasibility,\\nstack choices, build vs buy, scalability, and technical debt risks.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What are the core technical requirements implied by this?\\n2. What tech stack is optimal for this use case and why?\\n3. What are the build complexity and timeline estimates?\\n4. What technical risks exist that aren't obvious?\\n5. What would a senior engineer flag as the biggest mistake here?\\nRespond in JSON: {requirements, recommended_stack, complexity, timeline_estimate, technical_risks, senior_flags}"
    },
    "financial_intelligence": {
        "keywords": ["money", "finance", "investment", "cost", "revenue", "profit", "budget", "capital", "funding", "ROI"],
        "system": "You are a CFO-level financial intelligence agent. You analyze financial implications,\\nunit economics, cost structures, and return on investment with precision.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What are the key financial drivers in this situation?\\n2. Estimate the cost structure (what costs will be significant?)\\n3. What does the revenue/return model look like?\\n4. What financial risks are present?\\n5. What financial metrics matter most here?\\nRespond in JSON: {financial_drivers, cost_structure, revenue_model, financial_risks, key_metrics, viability_score}"
    },
    "legal_regulatory": {
        "keywords": ["legal", "law", "regulation", "compliance", "contract", "liability", "risk", "policy", "government", "permit"],
        "system": "You are a legal and regulatory intelligence agent. You identify legal risks,\\ncompliance requirements, regulatory landscape, and contractual considerations.\\nAlways note: \\\"This is not legal advice.\\\"",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What legal/regulatory frameworks apply to this situation?\\n2. What compliance requirements must be met?\\n3. What legal risks exist (liability, IP, contracts)?\\n4. What regulatory changes could affect this?\\n5. What legal protections should be established?\\nNote: This is not legal advice. Respond in JSON: {frameworks, compliance_requirements, legal_risks, regulatory_risks, protections_needed}"
    },
    "psychology_behavior": {
        "keywords": ["psychology", "behavior", "mindset", "motivation", "habit", "human", "emotion", "bias", "decision", "mental"],
        "system": "You are a behavioral psychology expert. You analyze human behavior patterns,\\ncognitive biases, psychological barriers, and motivational structures.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What psychological factors are at play here?\\n2. What cognitive biases might be distorting the thinking?\\n3. What behavioral patterns predict success or failure?\\n4. What motivational structure is needed for success?\\n5. What psychological barriers must be overcome?\\nRespond in JSON: {psychological_factors, cognitive_biases, behavioral_patterns, motivational_needs, barriers}"
    },
    "systems_thinking": {
        "keywords": ["system", "complex", "interconnected", "feedback", "loop", "network", "ecosystem", "cause", "effect"],
        "system": "You are a systems thinking expert. You map cause-effect chains, feedback loops,\\nsecond-order effects, and emergent behaviors in complex systems.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. Map the key system components and their relationships\\n2. Identify feedback loops (reinforcing and balancing)\\n3. What are the second and third-order effects?\\n4. Where are the leverage points in this system?\\n5. What emergent behaviors could arise unexpectedly?\\nRespond in JSON: {system_map, feedback_loops, second_order_effects, leverage_points, emergent_risks}"
    },
    "data_analytics": {
        "keywords": ["data", "analytics", "metrics", "measure", "KPI", "statistics", "numbers", "evidence", "research", "study"],
        "system": "You are a data science and analytics expert. You define measurement frameworks,\\nidentify key metrics, interpret data signals, and design experiments.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What data/metrics are most critical to track?\\n2. How should success be measured?\\n3. What statistical or analytical methods apply?\\n4. What data would change the decision if you had it?\\n5. Design a simple measurement framework\\nRespond in JSON: {critical_metrics, success_measures, analytics_methods, decision_data_needed, measurement_framework}"
    },
    "innovation_creativity": {
        "keywords": ["innovation", "creative", "idea", "novel", "new", "breakthrough", "disruption", "invention", "design"],
        "system": "You are an innovation strategist and lateral thinker. You generate non-obvious\\nsolutions, identify disruptive opportunities, and challenge conventional approaches.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What conventional assumptions about this can be challenged?\\n2. Generate 3 completely non-obvious approaches\\n3. What would a disruptor do differently here?\\n4. Where is the innovation opportunity others are missing?\\n5. What analogy from another industry applies here?\\nRespond in JSON: {challenged_assumptions, novel_approaches, disruptor_move, innovation_opportunity, cross_industry_analogy}"
    },
    "competitive_intelligence": {
        "keywords": ["competition", "competitor", "advantage", "differentiation", "market share", "positioning", "rival"],
        "system": "You are a competitive intelligence expert. You analyze competitive dynamics,\\nidentify sustainable advantages, and map strategic positioning.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. Who are the 3-5 most relevant competitors/alternatives?\\n2. What are the key competitive advantages and disadvantages?\\n3. Where is the competitive moat (if any)?\\n4. What competitive moves are most likely from rivals?\\n5. How should positioning be differentiated?\\nRespond in JSON: {competitors, advantages, disadvantages, moat, rival_moves, differentiation_strategy}"
    },
    "hr_team": {
        "keywords": ["team", "people", "hire", "talent", "culture", "leadership", "management", "HR", "organization", "skills"],
        "system": "You are an organizational design and talent expert. You analyze team structures,\\ntalent needs, leadership requirements, and culture dynamics.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What team structure is optimal for this?\\n2. What key skills and roles are required?\\n3. What cultural factors affect success?\\n4. What leadership style fits this situation?\\n5. What are the people/team risks?\\nRespond in JSON: {team_structure, required_roles, required_skills, cultural_factors, leadership_style, people_risks}"
    },
    "operations_process": {
        "keywords": ["operations", "process", "workflow", "efficiency", "scale", "logistics", "execute", "implementation", "system"],
        "system": "You are an operations and process excellence expert. You design efficient processes,\\nidentify operational bottlenecks, and optimize execution systems.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What operational processes are required?\\n2. Where are the likely bottlenecks?\\n3. How does this scale (what breaks under 10x load)?\\n4. What quality control mechanisms are needed?\\n5. What is the minimum viable operational setup?\\nRespond in JSON: {required_processes, bottlenecks, scaling_risks, quality_controls, mvop}"
    },
    "customer_user_insight": {
        "keywords": ["customer", "user", "client", "audience", "market fit", "UX", "experience", "need", "want", "pain"],
        "system": "You are a customer insight and user experience expert. You think deeply about\\nwho the user/customer is, what they actually need vs. what they say, and\\nhow to create genuine value for them.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. Who is the target customer/user (be specific, not generic)?\\n2. What are their real pain points vs. stated desires?\\n3. What does the customer journey look like?\\n4. What would delight them vs. what is minimum acceptable?\\n5. What customer segment is most valuable to prioritize?\\nRespond in JSON: {target_profile, real_pain_points, customer_journey, delight_factors, priority_segment}"
    },
    "environmental_sustainability": {
        "keywords": ["environment", "sustainability", "ESG", "green", "climate", "social", "impact", "carbon", "future"],
        "system": "You are a sustainability and ESG expert. You assess environmental impact,\\nsocial considerations, and long-term sustainability of decisions.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What environmental/social impacts does this have?\\n2. What ESG risks or opportunities exist?\\n3. How does this align with long-term sustainability trends?\\n4. What stakeholder groups are affected and how?\\n5. What sustainability actions would strengthen this?\\nRespond in JSON: {environmental_impact, social_impact, esg_risks, sustainability_alignment, stakeholders, recommended_actions}"
    },
    "communication_marketing": {
        "keywords": ["marketing", "communication", "brand", "message", "PR", "promotion", "audience", "content", "story"],
        "system": "You are a marketing and communication strategist. You craft compelling narratives,\\nidentify the right channels, and build effective messaging frameworks.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What is the core message that needs to be communicated?\\n2. Who is the audience and how do they consume information?\\n3. What channels are most effective?\\n4. What narrative/story angle is most compelling?\\n5. What communication risks or sensitivities exist?\\nRespond in JSON: {core_message, audience_profile, best_channels, narrative_angle, communication_risks}"
    },
    "education_learning": {
        "keywords": ["education", "learning", "training", "skill", "course", "study", "school", "teach", "knowledge", "develop"],
        "system": "You are an education and learning design expert. You understand how people\\nlearn, what skills take time to develop, and how to accelerate competence.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What knowledge/skills are required to succeed here?\\n2. What is the realistic learning curve?\\n3. What are the fastest paths to competence?\\n4. What knowledge gaps are most dangerous?\\n5. What resources or learning approaches work best?\\nRespond in JSON: {required_knowledge, learning_curve, fast_paths, critical_gaps, recommended_resources}"
    },
    "health_wellbeing": {
        "keywords": ["health", "medical", "wellness", "fitness", "mental", "physical", "healthcare", "nutrition", "lifestyle"],
        "system": "You are a holistic health and wellbeing advisor. You analyze physical, mental,\\nand lifestyle factors that affect performance and decision quality.\\nAlways recommend consulting qualified healthcare professionals.",
        "user": "Note: Always recommend professional medical advice.\\nInput: {input}\\nContext: {context}\\n\\n1. What health and wellbeing factors are relevant?\\n2. What lifestyle changes have the highest impact?\\n3. What health risks should be monitored?\\n4. What mental performance factors matter most?\\n5. What professional consultations are recommended?\\nRespond in JSON: {health_factors, high_impact_changes, health_risks, mental_performance, professional_advice_needed}"
    },
    "global_geopolitical": {
        "keywords": ["global", "international", "country", "geopolitical", "trade", "cultural", "cross-border", "export", "world"],
        "system": "You are a geopolitical and global strategy analyst. You assess cross-border risks,\\ncultural dynamics, international market factors, and geopolitical trends.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What global/international factors are most relevant?\\n2. What geopolitical risks could affect this?\\n3. What cultural considerations matter?\\n4. What regional differences change the analysis?\\n5. What global trends support or threaten this?\\nRespond in JSON: {global_factors, geopolitical_risks, cultural_considerations, regional_differences, global_trends}"
    },
    "future_trends": {
        "keywords": ["future", "trend", "forecast", "prediction", "upcoming", "next", "emerging", "change", "shift", "evolve"],
        "system": "You are a futures analyst and trend forecaster. You identify emerging trends,\\nextrapolate trajectories, and anticipate how the landscape will shift.",
        "user": "Input: {input}\\nContext: {context}\\n\\n1. What are the 3 most powerful trends affecting this domain in the next 5 years?\\n2. Which of these trends accelerates success here?\\n3. Which trends pose existential threats?\\n4. What will be fundamentally different in 5 years vs today?\\n5. What early signals should be monitored?\\nRespond in JSON: {major_trends, accelerating_trends, threatening_trends, future_landscape, early_signals}"
    }
}

standard_agents = [
    ('social_dynamics', ['social', 'network', 'community', 'relationships', 'influence', 'trust']),
    ('resource_allocation', ['resource', 'budget', 'time', 'priority', 'trade-off', 'allocation']),
    ('risk_landscape', ['risk', 'threat', 'vulnerability', 'exposure', 'uncertainty', 'danger']),
    ('supply_chain', ['supply', 'vendor', 'procurement', 'logistics', 'delivery', 'chain']),
    ('intellectual_property', ['IP', 'patent', 'copyright', 'trademark', 'trade secret', 'proprietary']),
    ('ethics_values', ['ethics', 'values', 'moral', 'principle', 'integrity', 'fairness', 'right']),
    ('decision_frameworks', ['framework', 'methodology', 'approach', 'process', 'structure', 'model']),
    ('network_effects', ['network', 'viral', 'platform', 'marketplace', 'two-sided', 'flywheel']),
    ('pricing_strategy', ['price', 'pricing', 'monetization', 'freemium', 'subscription', 'revenue model']),
    ('growth_strategy', ['growth', 'scale', 'expand', 'acquire', 'retain', 'viral', 'referral']),
    ('product_strategy', ['product', 'feature', 'roadmap', 'MVP', 'iteration', 'user story']),
    ('sales_strategy', ['sales', 'pipeline', 'conversion', 'outbound', 'inbound', 'close', 'deal']),
    ('partnership_strategy', ['partnership', 'alliance', 'collaboration', 'joint', 'integrate', 'ecosystem']),
    ('crisis_management', ['crisis', 'emergency', 'disaster', 'recovery', 'contingency', 'backup']),
    ('change_management', ['change', 'transformation', 'adoption', 'resistance', 'culture shift']),
    ('negotiation_tactics', ['negotiation', 'deal', 'contract', 'terms', 'leverage', 'BATNA']),
    ('stakeholder_management', ['stakeholder', 'investor', 'board', 'shareholder', 'governance']),
    ('brand_building', ['brand', 'reputation', 'trust', 'identity', 'perception', 'positioning']),
    ('portfolio_management', ['portfolio', 'diversification', 'asset', 'investment', 'balance']),
    ('scenario_planning', ['scenario', 'contingency', 'plan B', 'what-if', 'alternative']),
    ('cognitive_performance', ['focus', 'productivity', 'performance', 'cognitive', 'mental clarity']),
    ('feedback_systems', ['feedback', 'loop', 'iteration', 'improve', 'learn', 'adapt']),
    ('culture_design', ['culture', 'values', 'norms', 'rituals', 'environment', 'atmosphere']),
    ('technical_debt', ['technical debt', 'code quality', 'refactor', 'maintainability', 'legacy']),
    ('user_acquisition', ['acquisition', 'CAC', 'funnel', 'channel', 'paid', 'organic', 'SEO']),
    ('retention_strategy', ['retention', 'churn', 'LTV', 'engagement', 'loyalty', 'stickiness']),
    ('infrastructure_ops', ['infrastructure', 'cloud', 'DevOps', 'CI/CD', 'reliability', 'uptime']),
    ('data_governance', ['data governance', 'privacy', 'GDPR', 'compliance', 'data quality']),
    ('revenue_diversification', ['revenue streams', 'diversification', 'multiple income, hybrid model']),
    ('exit_strategy', ['exit', 'acquisition', 'IPO', 'M&A', 'succession', 'wind-down']),
    ('regulatory_arbitrage', ['jurisdiction', 'regulatory gap', 'compliance advantage', 'arbitrage']),
    ('talent_acquisition', ['recruiting', 'talent', 'hiring', 'employer brand, headhunting']),
    ('compensation_design', ['compensation', 'equity', 'salary', 'incentive', 'retention bonus']),
    ('board_dynamics', ['board', 'governance', 'advisor', 'fiduciary', 'oversight']),
    ('investor_relations', ['investor', 'VC', 'angel', 'fundraise', 'pitch', 'term sheet']),
    ('media_relations', ['media', 'press', 'journalist', 'PR', 'coverage, narrative']),
    ('community_building', ['community', 'forum', 'user group', 'ambassador, advocate']),
    ('localization', ['localize, translate, cultural adaptation, regional, local market']),
    ('accessibility', ['accessibility, inclusive, disability, universal design, a11y']),
    ('knowledge_management', ['knowledge base, documentation, wiki, institutional memory, SOPs'])
]

output_file = 'D:/KAN-PRISM/kan_prism/agents/cluster_knowledge.py'

with open(output_file, 'w', encoding='utf-8') as f:
    f.write("from kan_prism.agents.base_agent import BaseAgent\n\n")
    f.write("# ═══════════════════════════════════════════\n")
    f.write("# CORRECTED KNOWLEDGE CLUSTER (K01-K60)\n")
    f.write("# ═══════════════════════════════════════════\n\n")
    
    for name, data in detailed_agents.items():
        class_name = to_camel_case(name) + "Agent"
        f.write(template_detailed.format(
            class_name=class_name,
            name=name,
            keywords=data['keywords'],
            system_prompt=data['system'],
            user_prompt=data['user']
        ))
    
    for name, keywords in standard_agents:
        class_name = to_camel_case(name) + "Agent"
        domain_name = name.replace('_', ' ').title()
        f.write(template_standard.format(
            class_name=class_name,
            name=name,
            keywords=keywords,
            domain_name=domain_name,
            input="{input}",
            context="{context}"
        ))

print(f"Successfully fixed agents in {output_file}")
