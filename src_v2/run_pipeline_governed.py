import argparse
from src_v2.layer0_g import orchestrator_guard
from src_v2.layer0_g.orchestrator_guard import validate_governance_state

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Governed Pipeline Orchestrator")
    parser.add_argument("--execution-manifest", type=str, help="Path to the ExecutionManifest JSON")
    args = parser.parse_args()
    
    validate_governance_state()
    orchestrator_guard.execute(execution_manifest=args.execution_manifest)
