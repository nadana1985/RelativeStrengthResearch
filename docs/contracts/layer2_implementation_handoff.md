# Layer 2 — Implementation Handoff (Authoritative)

Status: APPROVED FOR IMPLEMENTATION  
Scope: Layer 2 ONLY (ALT vs BTC Relative Strength)  
Coding Owner: Antigravity  
Design Authority: ChatGPT

---

## 1. Objective (Do Not Reinterpret)

Implement Layer 2 exactly as specified in Layer 2 contracts.

Layer 2 answers ONE question only:

“How does ALT perform relative to BTC over the same historical window?”

No other meaning is allowed.

---

## 2. Allowed Inputs (Hard Boundary)

You MAY read from:
- data/raw/*.json (ALT/USDT candles)
- data/raw/BTCUSDT.json (BTC candles)
- universe.json (asset list)

You MAY NOT read from:
- experiments/*
- data/derived/*
- any Layer 3 outputs
- any future or real-time source

---

## 3. Required Outputs (Hard Boundary)

You MUST write outputs to:

data/derived/layer2/

For each asset:
- One derived relative strength series
- Same timestamps as input candles
- Deterministic output (bit-for-bit reproducible)

Output files MUST NOT:
- Contain signals
- Contain labels like bullish/bearish
- Contain timing metadata
- Rank assets

---

## 4. Computation Rules (Strict)

You MUST:
- Use identical windows for ALT and BTC
- Drop any window with missing data
- Treat BTC as immutable reference
- Document the exact formula used

You MUST NOT:
- Smooth unless explicitly approved
- Normalize dynamically across assets
- Leak future information
- Combine Layer 2.5 logic

Formula choice is free ONLY within these constraints.

---

## 5. Schema Requirements

Each output series MUST include:
- asset
- timestamps
- relative_value (numeric)
- metadata:
  - source_assets
  - window_definition
  - formula_version

Schema drift is NOT allowed.

---

## 6. Forbidden Behaviors (Auto-Reject)

If implementation includes ANY of the following, it will be rejected:

- Buy/sell signals
- Threshold-based flags
- Trend detection
- Lead/lag logic
- Cross-asset comparisons
- Strategy-oriented naming

Layer 2 is descriptive only.

---

## 7. Validation Checklist (Mandatory)

Before submitting for acceptance, you MUST verify:

- Same input → same output (repeat run)
- BTC-only change alters all relative outputs
- ALT-only change alters only that asset’s output
- Missing BTC data invalidates window
- No Layer 2.5 concepts appear anywhere

Attach validation notes with submission.

---

## 8. Review & Acceptance Flow

1. Antigravity submits:
   - Code
   - Output samples
   - Formula documentation
2. ChatGPT reviews against contracts
3. Acceptance decision recorded in:
   contracts/layer2_acceptance.md

Until acceptance:
- Layer 2.5 remains BLOCKED
- Layer 3 MUST NOT consume outputs

---

## 9. Final Warning (Read Carefully)

If Layer 2 implies “what to do”,  
it is NOT Layer 2.

If Layer 2 implies “when to act”,  
it is NOT Layer 2.

If Layer 2 implies “which asset is better”,  
it is NOT Layer 2.

Layer 2 only describes relative behavior.
