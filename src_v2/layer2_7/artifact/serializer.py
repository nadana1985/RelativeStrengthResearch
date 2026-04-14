"""
LAYER 2.7 SERIALIZER
"""
import json
import hashlib

def compute_l2_7_content_hash(payload: dict) -> tuple[str, str]:
    canonical_json = json.dumps(payload, sort_keys=True, separators=(',', ':'))
    sha256_hex = hashlib.sha256(canonical_json.encode('utf-8')).hexdigest()
    return canonical_json, sha256_hex

def build_l2_7_artifact_payload(
    symbol: str,
    timestamps: list[int],
    quality_scores: list[float],
    daily_structural_states: list[str],
    weekly_structural_states: list[str],
    alignment_scores: list[int],
    early_signals: list[int],
    daily_signal_strengths: list[int],
    sidecar: dict
) -> dict:
    return {
        "symbol": symbol,
        "timestamps": timestamps,
        "quality_scores": quality_scores,
        "daily_structural_states": daily_structural_states,
        "weekly_structural_states": weekly_structural_states,
        "alignment_scores": alignment_scores,
        "early_signals": early_signals,
        "daily_signal_strengths": daily_signal_strengths,
        "sidecar": sidecar
    }
