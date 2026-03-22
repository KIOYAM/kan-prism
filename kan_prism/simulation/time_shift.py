from typing import List, Dict, Any
from kan_prism.agents.base_agent import AgentOutput
from kan_prism.utils.logger import logger

class TimeShiftSimulation:
    """
    KAN-PRISM Time-Shift Simulator:
    Processes outputs from time-horizon agents (S01-S03) to create a unified future projection.
    """
    
    def simulate(self, agent_outputs: List[AgentOutput]) -> Dict[str, Any]:
        """
        Aggregate time-shift simulations across 1, 3, and 5 year horizons.
        """
        time_outputs = [o for o in agent_outputs if o.cluster == "simulation" and "time_shift" in o.agent_name]
        
        horizons = {
            "1yr": {"desc": "Short-term horizon", "data": None},
            "3yr": {"desc": "Medium-term horizon", "data": None},
            "5yr": {"desc": "Long-term horizon", "data": None}
        }
        
        for o in time_outputs:
            name = o.agent_name
            if "1yr" in name:
                horizons["1yr"]["data"] = o.structured_output
            elif "3yr" in name:
                horizons["3yr"]["data"] = o.structured_output
            elif "5yr" in name:
                horizons["5yr"]["data"] = o.structured_output
                
        # Create narrative summary
        summary_lines = []
        for h, info in horizons.items():
            if info["data"]:
                state = info["data"].get("state_description", info["data"].get("transformed_state", "No data"))
                prob = info["data"].get("success_probability", 0.0)
                summary_lines.append(f"[{h}]: {state} (Confidence: {prob})")
            else:
                summary_lines.append(f"[{h}]: Projection unavailable.")
                
        return {
            "horizons": horizons,
            "narrative_summary": "\n".join(summary_lines)
        }

# Singleton time shift engine
time_shift_sim = TimeShiftSimulation()
