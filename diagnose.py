import traceback
import sys

try:
    print("Importing clusters...")
    from kan_prism.agents import cluster_knowledge, cluster_reasoning, cluster_simulation, cluster_memory, cluster_analysis, cluster_integration
    
    print("Initializing registry...")
    from kan_prism.agents.registry import get_registry
    reg = get_registry()
    print(f"Total agents registered: {reg.count()}")
    
except Exception:
    print("ERROR CAUGHT:")
    traceback.print_exc()
    sys.exit(1)
