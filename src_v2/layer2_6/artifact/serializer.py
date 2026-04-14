"""
LAYER 2.6 SERIALIZER
"""
import json
import hashlib

def compute_l2_6_content_hash(payload: dict) -> tuple[str, str]:
    canonical_json = json.dumps(payload, sort_keys=True, separators=(',', ':'))
    sha256_hex = hashlib.sha256(canonical_json.encode('utf-8')).hexdigest()
    return canonical_json, sha256_hex

def build_l2_6_artifact_payload(
    symbol: str,
    timestamps: list[int],
    structural_states: list[str],
    events: list[str],
    open_rs: list[float],
    high_rs: list[float],
    low_rs: list[float],
    close_rs: list[float],
    sidecar: dict
) -> dict:
    # Map internal states to canonical codes
    STATE_TO_CODE = {
        "HIGHER_HIGH": "HH",
        "HIGHER_LOW": "HL",
        "LOWER_HIGH": "LH",
        "LOWER_LOW": "LL",
        "UNDEFINED": "LL"  # Map undefined/initial states to LL
    }
    
    mapped_states = []
    for s in structural_states:
        code = STATE_TO_CODE.get(s)
        if code:
            mapped_states.append(code)
        else:
            # Fallback or keep as is for validation failure
            mapped_states.append(s)
    
    # Validation assertion
    VALID_CODES = {"HH", "HL", "LH", "LL"}
    if not all(s in VALID_CODES for s in mapped_states):
        invalid_states = set(s for s in mapped_states if s not in VALID_CODES)
        print(f"ERROR: Invalid structural states for {symbol}: {invalid_states}")
        raise ValueError(f"Invalid structural states detected: {invalid_states}")
        
    return {
        "symbol": symbol,
        "timestamps": timestamps,
        "structural_states": mapped_states,
        "events": events,
        "open": open_rs,
        "high": high_rs,
        "low": low_rs,
        "close": close_rs,
        "sidecar": sidecar
    }
