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
    return {
        "symbol": symbol,
        "timestamps": timestamps,
        "structural_states": structural_states,
        "events": events,
        "open": open_rs,
        "high": high_rs,
        "low": low_rs,
        "close": close_rs,
        "sidecar": sidecar
    }
