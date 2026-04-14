# ARCHITECTURAL FREEZE — DEPRECATED (2026-02-07)

> **IMPORTANT**: This document describes the "Old Layer 3" (Clustering/Grouping) which has been reclassified as "Experimental Pattern Clustering (Non-Core)".
> It is ARCHITECTURALLY INVALID for the core pipeline.

{
  "run_id": "string",
  "timestamp": "ISO-8601",
  "scope": "global | sector | asset",
  "inputs": {
    "layer2": ["file refs"],
    "layer2_5": ["file refs"]
  },
  "interpretation_blocks": [
    {
      "title": "string",
      "description": "string",
      "evidence_refs": ["json paths"]
    }
  ],
  "language_guardrails": {
    "advice_free": true,
    "non_predictive": true
  }
}
