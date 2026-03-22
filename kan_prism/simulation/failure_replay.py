from kan_prism.utils.gemini_client import gemini

class FailureReplay:
    
    async def run(self, synthesis: str, input_text: str) -> list[dict]:
        result = await gemini.generate(
            system_prompt="Assume the plan failed. Reconstruct why.",
            user_prompt=f"Original: {input_text}\\nSynthesis: {synthesis[:1000]}",
            expect_json=True
        )
        return result["content"].get("failure_scenarios", [])
