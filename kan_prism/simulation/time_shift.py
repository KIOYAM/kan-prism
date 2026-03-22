from kan_prism.utils.gemini_client import gemini

class TimeShiftSimulation:
    
    async def run(
        self,
        synthesis: str,
        input_text: str,
        horizons: list[str] = ["1yr", "3yr", "5yr"],
    ) -> dict:
        results = {}
        for h in horizons:
            res = await gemini.generate(
                system_prompt=f"Project the state at {h} from now.",
                user_prompt=f"Original: {input_text}\\nSynthesis: {synthesis[:1000]}",
                expect_json=True
            )
            results[h] = res["content"]
        return results
