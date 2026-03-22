---
name: intent-context-extraction
description: >
  Extracts, analyzes, and expands user intent from raw input. Read this skill
  when implementing the first processing step that transforms vague user queries
  into structured, richly contextualized intent objects used by all downstream
  agents. Always read MASTER_SKILL.md first.
---

# Intent & Context Extraction
## Skill: core/intent_context_extraction

**Prerequisites:** `MASTER_SKILL.md`
**Used by:** `core/meta_controller` (first step of every pipeline run)
**References:** `integration/gemini_api`, `reasoning/context_expansion_engine`

---

## 1. PURPOSE

Users rarely articulate their true need clearly. The Intent Extractor transforms:
- "I want to be a doctor" → Structured intent with hidden goals, constraints, gaps
- "My startup idea is X" → Full business context with implicit assumptions flagged
- "Help me plan my career" → Decomposed intent with multiple sub-goals

---

## 2. EXTRACTED INTENT SCHEMA

```python
@dataclass
class ExtractedIntent:
    # Core
    raw_input: str
    core_goal: str                    # Primary objective
    hidden_intent: str                # What they really want (may differ)
    
    # Classification
    domain: str                       # Primary domain (career, business, health...)
    detected_domains: list[str]       # All relevant domains
    query_type: str                   # advice, analysis, planning, validation
    urgency: str                      # immediate, near_term, long_term
    
    # User Profile (from form data or extracted from text)
    user_profile: UserProfile
    
    # Context
    constraints: list[str]            # Real-world constraints mentioned
    implicit_constraints: list[str]   # Constraints they didn't mention but exist
    ambiguities: list[str]            # Unclear parts needing flagging
    
    # Expanded
    expanded_context: str             # Full context tree (from ContextExpansionEngine)
    keywords: list[str]               # Key terms for agent routing
    domain_hints: list[str]           # Domain-specific routing hints
    
    # Metadata
    requires_temporal_analysis: bool  # Whether time simulation needed
    requires_financial_analysis: bool
    requires_legal_analysis: bool
    complexity_score: float           # 0.0-1.0, determines agent count


@dataclass
class UserProfile:
    # Filled from form data or extracted from natural language
    current_situation: str           # Where they are now
    goal: str                        # Where they want to be
    resources: dict                  # Money, time, skills, network
    constraints: list[str]          # Things they cannot change
    timeline: str                   # When they need to achieve goal
    prior_attempts: list[str]       # What they've tried before (if mentioned)
    risk_tolerance: str             # high, medium, low (inferred)
    domain_experience: str          # none, beginner, intermediate, expert
```

---

## 3. INTENT EXTRACTION ENGINE

```python
class IntentExtractor:
    """
    Transforms raw user input into a structured ExtractedIntent object.
    Uses a 3-stage pipeline: parse → analyze → expand.
    """
    
    async def extract(
        self, 
        raw_input: str, 
        form_data: dict | None = None
    ) -> ExtractedIntent:
        """
        Main extraction pipeline.
        """
        
        # Stage 1: Parse raw input + form data
        parsed = await self._parse_stage(raw_input, form_data)
        
        # Stage 2: Deep analysis
        analyzed = await self._analyze_stage(parsed)
        
        # Stage 3: Context expansion
        expanded = await self._expand_stage(analyzed)
        
        return expanded
    
    async def _parse_stage(self, raw_input: str, form_data: dict | None) -> dict:
        """
        Stage 1: Basic parsing — extract what's explicitly stated.
        """
        
        prompt = f"""You are an intent parsing system.

USER INPUT: {raw_input}
FORM DATA: {json.dumps(form_data or {}, indent=2)}

Extract what is explicitly stated:

Return JSON:
{{
  "raw_input": "{raw_input}",
  "stated_goal": "what the user explicitly says they want",
  "stated_domain": "primary domain",
  "stated_constraints": ["constraint1", "constraint2"],
  "stated_timeline": "if mentioned, else null",
  "user_background": {{
    "current_situation": "extracted from input",
    "resources_mentioned": {{}},
    "experience_level": "none|beginner|intermediate|expert"
  }},
  "query_category": "career_planning|business_analysis|education|finance|general",
  "information_completeness": 0.0-1.0
}}"""
        
        return await self.gemini.call("intent_parse", prompt)
    
    async def _analyze_stage(self, parsed: dict) -> dict:
        """
        Stage 2: Deep analysis — find hidden intent, implicit constraints, gaps.
        """
        
        prompt = f"""You are a deep intent analysis system.

PARSED DATA: {json.dumps(parsed, indent=2)}

Perform deep analysis:

1. HIDDEN INTENT: What do they REALLY want? (often different from stated goal)
2. IMPLICIT CONSTRAINTS: What constraints exist that they didn't mention?
   (e.g., financial constraints implied by student status, geographic constraints)
3. AMBIGUITIES: What's unclear? What assumptions are dangerous?
4. COGNITIVE BIASES: What biases might be affecting their thinking?
   (e.g., optimism bias, sunk cost fallacy, availability heuristic)
5. INFORMATION GAPS: What critical information is missing?
6. COMPLEXITY: How complex is this decision? (0.0-1.0)
7. RISK INDICATORS: Any red flags in their thinking?

Return JSON:
{{
  "hidden_intent": "the real underlying need",
  "core_goal": "cleaned-up precise version of their goal",
  "implicit_constraints": ["constraint1", "constraint2"],
  "ambiguities": ["unclear point 1", "unclear point 2"],
  "cognitive_biases_detected": ["bias1", "bias2"],
  "information_gaps": ["missing info 1", "missing info 2"],
  "complexity_score": 0.0-1.0,
  "risk_indicators": ["red flag 1", "red flag 2"],
  "requires_temporal_analysis": true|false,
  "requires_financial_analysis": true|false,
  "requires_legal_analysis": true|false,
  "domains_involved": ["domain1", "domain2", "domain3"]
}}

CRITICAL: Do NOT fill gaps with assumptions. Mark them explicitly."""
        
        return await self.gemini.call("intent_analyze", prompt)
    
    async def _expand_stage(self, analyzed: dict) -> ExtractedIntent:
        """
        Stage 3: Context expansion — enrich the intent with domain context.
        """
        
        # Use ContextExpansionEngine for full expansion
        # See: reasoning/context_expansion_engine
        expanded_context = await self.context_expander.expand(analyzed)
        
        keywords = self._extract_routing_keywords(analyzed)
        domain_hints = self._extract_domain_hints(analyzed)
        
        return ExtractedIntent(
            raw_input=analyzed["raw_input"],
            core_goal=analyzed["core_goal"],
            hidden_intent=analyzed["hidden_intent"],
            domain=analyzed["domains_involved"][0] if analyzed["domains_involved"] else "general",
            detected_domains=analyzed["domains_involved"],
            query_type=analyzed.get("query_category", "advice"),
            urgency=self._infer_urgency(analyzed),
            user_profile=self._build_user_profile(analyzed),
            constraints=analyzed.get("implicit_constraints", []),
            implicit_constraints=analyzed.get("implicit_constraints", []),
            ambiguities=analyzed.get("ambiguities", []),
            expanded_context=expanded_context,
            keywords=keywords,
            domain_hints=domain_hints,
            requires_temporal_analysis=analyzed.get("requires_temporal_analysis", False),
            requires_financial_analysis=analyzed.get("requires_financial_analysis", False),
            requires_legal_analysis=analyzed.get("requires_legal_analysis", False),
            complexity_score=float(analyzed.get("complexity_score", 0.5))
        )
    
    def _infer_urgency(self, analyzed: dict) -> str:
        """Infer urgency from analyzed intent"""
        timeline = analyzed.get("user_background", {}).get("stated_timeline", "")
        if timeline:
            if any(word in timeline.lower() for word in ["now", "immediately", "asap", "urgent"]):
                return "immediate"
            elif any(word in timeline.lower() for word in ["month", "year"]):
                return "near_term"
        return "long_term"
    
    def _extract_routing_keywords(self, analyzed: dict) -> list[str]:
        """Extract keywords for agent relevance scoring"""
        keywords = []
        keywords.extend(analyzed.get("domains_involved", []))
        
        core_goal = analyzed.get("core_goal", "").lower()
        keywords.extend(core_goal.split()[:10])
        
        return list(set(keywords))
```

---

## 4. CROSS-REFERENCES

- For context expansion → `reasoning/context_expansion_engine`
- For Gemini API calls → `integration/gemini_api`
- How intent is used → `core/meta_controller`
- How agents receive intent → `core/agent_cluster_architecture`
