import json
from pathlib import Path

def register_snapshot_in_gr(gr_path: Path, system_hash: str):
    """
    Registers the SystemHash in the Governance Registry's SIAP Index.
    Mutates only the Governance Registry artifact.
    """
    if not gr_path.exists():
        raise FileNotFoundError(f"GR missing at {gr_path}")
        
    with open(gr_path, "r", encoding="utf-8") as f:
        gr = json.load(f)
        
    siap_index = gr.get("siap_snapshot_registry", [])
    if system_hash not in siap_index:
        siap_index.append(system_hash)
        gr["siap_snapshot_registry"] = siap_index
        
    # Recompute GR registry_hash is handled by the caller/controller sync
    return gr
