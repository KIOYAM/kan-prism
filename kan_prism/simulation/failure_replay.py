from typing import List, Dict, Any
from kan_prism.agents.base_agent import AgentOutput
from kan_prism.utils.logger import logger

class FailureReplaySimulation:
    """
    KAN-PRISM Failure Mode Simulator:
    Processes outputs from the failure simulation agent (S04) to create detailed pre-mortem narratives.
    """
    
    def simulate(self, agent_outputs: List[AgentOutput]) -> Dict[str, Any]:
        """
        Aggregate failure mode simulations and extract critical triggers and warnings.
        """
        failure_outputs = [o for o in agent_outputs if o.agent_name == "failure_mode_simulation"]
        
        scenarios = []
        triggers = []
        warnings = []
        prevention_steps = []
        
        for o in failure_outputs:
            data = o.structured_output
            if not isinstance(data, dict):
                continue
                
            scenarios.extend(data.get("failure_scenarios", []))
            triggers.extend(data.get("root_triggers", []))
            warnings.extend(data.get("ignored_warnings", []))
            prevention_steps.append(data.get("prevention_window", "Unknown"))
            
        return {
            "catastrophic_scenarios": scenarios,
            "root_triggers": list(set(triggers)),
            "early_warning_signals": list(set(warnings)),
            "mitigation_priority": prevention_steps[0] if prevention_steps else "None identified"
        }

# Singleton failure replay engine
failure_replay_sim = FailureReplaySimulation()
