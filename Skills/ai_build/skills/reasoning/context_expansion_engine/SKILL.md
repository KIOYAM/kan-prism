---
name: context-expansion-engine
description: >
  Expands small or vague user inputs into rich, full-context representations
  that downstream agents can work with. Read this skill when implementing the
  context enrichment layer that prevents agents from working with incomplete
  information. Always read MASTER_SKILL.md first.
---

# Context Expansion Engine
## Skill: reasoning/context_expansion_engine

**Prerequisites:** `MASTER_SKILL.md`
**Used by:** `core/intent_context_extraction`
**References:** `integration/gemini_api`

---

## 1. PURPOSE

Users often provide minimal context: "I want to be a doctor."
This lacks: current educational level, location, financial situation, timeline, motivation, etc.

The Context Expansion Engine:
1. Identifies what information is implicit in the query
2. Makes reasonable inferences (explicitly labeled as inferences)
3. Flags what information is genuinely unknown
4. Builds a comprehensive context object for downstream agents

---

## 2. EXPANSION ENGINE

```python
class ContextExpansionEngine:
    """
    Transforms minimal user input into rich analytical context.
    
    Key principle: Never fabricate — distinguish between:
    - STATED: User explicitly said this
    - INFERRED: Reasonably implied by context
    - ASSUMED: Necessary assumption (explicitly labeled)
    - UNKNOWN: Cannot be determined (must be flagged)
    """
    
    async def expand(self, parsed_intent: dict) -> str:
        """
        Main expansion pipeline.
        Returns rich context string for agent consumption.
        """
        
        # Stage A: Identify what's known
        knowledge_map = await self._map_knowledge(parsed_intent)
        
        # Stage B: Fill gaps with labeled inferences
        enriched = await self._enrich_with_inferences(knowledge_map, parsed_intent)
        
        # Stage C: Domain-specific context injection
        domain_context = await self._inject_domain_context(enriched, parsed_intent)
        
        # Stage D: Build final context string
        return self._build_context_string(domain_context)
    
    async def _map_knowledge(self, intent: dict) -> KnowledgeMap:
        """Classify what we know vs don't know"""
        
        prompt = f"""You are a knowledge state analyzer.

USER INPUT: {intent.get("raw_input")}
EXTRACTED DATA: {json.dumps(intent, indent=2)}

Map the knowledge state for this analysis:

For each important dimension, classify as:
- STATED: User explicitly provided this
- INFERRED: Can be reasonably derived from what was said
- ASSUMED: Must assume something to proceed (label it clearly)
- UNKNOWN: Cannot determine, needs to be asked or flagged

Dimensions to map:
- Current education/experience level
- Financial situation
- Geographic location/constraints
- Timeline/urgency
- Motivation/why they want this
- Prior attempts at this goal
- Support system/network
- Risk tolerance
- Alternative options they've considered
- Specific obstacles they've identified

Return JSON with each dimension classified."""
        
        response = await self.gemini.call("knowledge_mapping", prompt)
        return KnowledgeMap(**response)
    
    async def _enrich_with_inferences(
        self, 
        knowledge_map: KnowledgeMap,
        original_intent: dict
    ) -> EnrichedContext:
        """Fill knowledge gaps with clearly labeled inferences"""
        
        gaps = knowledge_map.get_gaps()  # INFERRED + ASSUMED + UNKNOWN items
        
        if not gaps:
            return EnrichedContext(base=knowledge_map, inferences={})
        
        prompt = f"""You are a contextual inference engine.

KNOWN FACTS: {json.dumps(knowledge_map.stated_facts, indent=2)}
QUERY: {original_intent.get("raw_input")}
DOMAIN: {original_intent.get("domain")}

For each gap, make the most reasonable inference based on:
1. What the user said (stated facts)
2. Statistical norms for this domain/situation
3. Logical necessity

GAPS TO FILL:
{json.dumps(gaps, indent=2)}

For each gap, provide:
- Your inferred value
- Confidence in inference (0.0-1.0)
- Reasoning for inference
- What would change if this inference is wrong

Return JSON. Mark every inference explicitly as INFERRED or ASSUMED.
NEVER present an inference as a stated fact."""
        
        response = await self.gemini.call("gap_inference", prompt)
        return EnrichedContext(base=knowledge_map, inferences=response)
    
    async def _inject_domain_context(
        self,
        enriched: EnrichedContext,
        intent: dict
    ) -> dict:
        """Add domain-specific background knowledge"""
        
        domain = intent.get("domain", "general")
        
        domain_knowledge = DOMAIN_CONTEXT_LIBRARY.get(domain, {})
        
        prompt = f"""You are a domain context injector.

USER SITUATION: {enriched.to_summary()}
DOMAIN: {domain}
DOMAIN BACKGROUND: {json.dumps(domain_knowledge, indent=2)}

Add relevant domain context that will help agents analyze this situation:

1. INDUSTRY NORMS: Standard benchmarks, typical paths, common timelines
2. CURRENT LANDSCAPE: Market conditions, competition, opportunities
3. CRITICAL THRESHOLDS: Key milestones or minimum requirements
4. COMMON PITFALLS: What people in this situation commonly get wrong
5. SUCCESS FACTORS: What distinguishes successful outcomes

Return JSON with enriched context."""
        
        response = await self.gemini.call("domain_context_injection", prompt)
        return response
    
    def _build_context_string(self, full_context: dict) -> str:
        """Format context for agent consumption"""
        
        sections = []
        
        if full_context.get("stated_facts"):
            sections.append("=== STATED FACTS ===")
            for fact in full_context["stated_facts"]:
                sections.append(f"  • {fact}")
        
        if full_context.get("inferences"):
            sections.append("\n=== INFERENCES (labeled) ===")
            for item in full_context["inferences"]:
                sections.append(
                    f"  [INFERRED, confidence={item['confidence']:.0%}] {item['value']}"
                )
        
        if full_context.get("unknowns"):
            sections.append("\n=== INFORMATION GAPS (flag in output) ===")
            for gap in full_context["unknowns"]:
                sections.append(f"  [UNKNOWN] {gap}")
        
        if full_context.get("domain_context"):
            sections.append("\n=== DOMAIN CONTEXT ===")
            for key, val in full_context["domain_context"].items():
                sections.append(f"  {key}: {val}")
        
        return "\n".join(sections)
```

---

## 3. CROSS-REFERENCES

- Called by → `core/intent_context_extraction`
- Output used by → all agent prompts (injected as context)
- Gemini patterns → `integration/gemini_api`
