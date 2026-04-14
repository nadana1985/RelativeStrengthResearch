# Layer 2.7 – Output Schema

Output per bar:

{
  "regime": "<Layer 2.6 state>",
  "strength_score": <int 0-100>,
  "exhaustion_score": <int 0-100>,
  "breakout_efficiency": <int 0-100>,
  "continuation_score": <int 0-100>,
  "counter_leg_pressure": <int 0-100>,
  "compression_score": <int 0-100>
}

Constraints:
- regime must match Layer 2.6 exactly
- All scores must exist (no nulls)
- Scores must be integers
- Deterministic across reruns
